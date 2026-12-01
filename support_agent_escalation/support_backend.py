"""Backend finto dell'agente di supporto, condiviso da agent.py e
agent_raw_api.py.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella. I commenti qui
sotto sono numerati (CONCETTO 1, 2, ...) e corrispondono alle sezioni di
quel documento.

Perché un modulo condiviso (eccezione motivata alla convenzione di
duplicare i dati di dominio, come decision_making/decision_tree.py): qui
vive il "sistema" dietro i tool — dati, regole di business, controlli di
policy — che deve essere IDENTICO nelle due versioni. Ciò che cambia fra
SDK e API grezza è solo DOVE questi controlli vengono agganciati al ciclo
agentico: negli hook del motore, oppure nel nostro ciclo scritto a mano.
Le richieste dei clienti (gli scenari) restano invece duplicate negli
script, come sempre.

Nessuna dipendenza da claude_agent_sdk o anthropic: si testa offline
(test_support_backend.py).
"""

import json
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation

# Data fissa: i controlli sulla finestra di reso restano riproducibili.
TODAY = date(2026, 9, 30)
RETURN_WINDOW_DAYS = 30
REFUND_APPROVAL_THRESHOLD = Decimal("500.00")

# ---------------------------------------------------------------- dati
# CONCETTO 5 (CONCETTI.md): tre sistemi sorgente, tre formati di data.
# Il CRM usa timestamp Unix, il vecchio gestionale ordini (legacy_oms)
# DD/MM/YYYY, la piattaforma nuova (web_store) ISO 8601. "05/09/2026" è il
# 5 settembre, ma si legge facilmente come 9 maggio.
CUSTOMERS = {
    "C-100": {"name": "Mario Rossi", "email": "mario.rossi@example.com", "member_since": 1609459200},
    "C-200": {"name": "Giulia Bianchi", "email": "giulia.bianchi@example.com", "member_since": 1640995200},
    "C-301": {"name": "Luca Verdi", "email": "luca.verdi@example.com", "member_since": 1672531200},
    "C-302": {"name": "Luca Verdi", "email": "l.verdi@example.org", "member_since": 1704067200},
}

ORDERS = {
    "ORD-1001": {"customer_id": "C-100", "item": "Ceramic teapot", "amount": "89.90", "currency": "EUR",
                 "status": "delivered", "delivered_at": "05/09/2026", "source_system": "legacy_oms"},
    "ORD-1003": {"customer_id": "C-100", "item": "Coffee grinder", "amount": "45.00", "currency": "EUR",
                 "status": "in_transit", "eta": 1790985600, "source_system": "legacy_oms"},
    "ORD-0999": {"customer_id": "C-100", "item": "Mug", "amount": "12.00", "currency": "EUR",
                 "status": "delivered", "delivered_at": "01/06/2026", "source_system": "legacy_oms"},
    "ORD-2002": {"customer_id": "C-200", "item": "55-inch TV", "amount": "740.00", "currency": "EUR",
                 "status": "delivered", "delivered_at": "2026-09-20T10:00:00Z", "source_system": "web_store"},
    "ORD-2003": {"customer_id": "C-200", "item": "Soundbar", "amount": "199.00", "currency": "EUR",
                 "status": "delivered", "delivered_at": "2026-09-25T15:30:00Z", "source_system": "web_store"},
    "ORD-3005": {"customer_id": "C-301", "item": "Desk lamp", "amount": "39.00", "currency": "EUR",
                 "status": "delivered", "delivered_at": "28/09/2026", "source_system": "legacy_oms"},
}


# ---------------------------------------------------------------- stato di sessione
@dataclass
class SupportSession:
    """Stato di UNA conversazione: chi è stato verificato, cosa è stato fatto.

    Vive nel nostro processo Python, non nel modello: è da qui che gli hook
    (o il ciclo raw) leggono se il prerequisito è soddisfatto.
    """

    verified_customer_id: str | None = None
    # ORD-1003: il backend del corriere va in timeout alla prima chiamata.
    transient_failures: dict = field(default_factory=lambda: {"ORD-1003": 1})
    refunds: list = field(default_factory=list)
    escalations: list = field(default_factory=list)
    blocked_calls: list = field(default_factory=list)
    # CONCETTO 7ter (CONCETTI.md): i "case facts", un problema per ordine,
    # aggiornati dal NOSTRO codice a ogni risultato di tool.
    issues: dict = field(default_factory=dict)


# ---------------------------------------------------------------- errori
def tool_error(category: str, message: str, retryable: bool, customer_message: str | None = None) -> dict:
    """CONCETTO 2 (CONCETTI.md): errore strutturato, non "Operation failed".

    errorCategory dice che tipo di problema è, isRetryable se ha senso
    ritentare, customer_message cosa si può dire al cliente.
    """
    error = {"errorCategory": category, "isRetryable": retryable, "message": message}
    if customer_message:
        error["customer_message"] = customer_message
    return error


# ---------------------------------------------------------------- tool
# CONCETTO 1 (CONCETTI.md): descrizioni che distinguono tool simili.
# search_customers e get_customer cercano entrambi un cliente, ma solo il
# secondo lo VERIFICA: la descrizione dice input, output e quando usare
# l'uno invece dell'altro.
TOOL_SPECS = [
    {
        "name": "search_customers",
        "description": (
            "Search customers by full name. Returns zero or more candidates with a masked email hint. "
            "It does NOT verify identity and does not unlock order operations. Use it only when the "
            "customer gave a name but no email; if it returns more than one match, ask the customer "
            "for their email instead of picking one."
        ),
        "input_schema": {"type": "object", "properties": {"name": {"type": "string", "description": "Full name, e.g. 'Mario Rossi'."}}, "required": ["name"]},
    },
    {
        "name": "get_customer",
        "description": (
            "Verify a customer's identity by their account email and return their record (customer_id, name, member_since). "
            "This is the ONLY way to verify identity, and it is required before lookup_order or process_refund. "
            "An unknown email returns {\"customer\": null}: that is a valid empty result, not an error."
        ),
        "input_schema": {"type": "object", "properties": {"email": {"type": "string", "description": "Account email, e.g. 'mario.rossi@example.com'."}}, "required": ["email"]},
    },
    {
        "name": "lookup_order",
        "description": (
            "Return one order of the VERIFIED customer: item, amount, status, delivery date or ETA. "
            "Input: an order id like 'ORD-1001'. Use it for questions about an order's status or before a refund. "
            "Fails with a permission error if the order belongs to someone else."
        ),
        "input_schema": {"type": "object", "properties": {"order_id": {"type": "string", "description": "Order id in the form ORD-1234."}}, "required": ["order_id"]},
    },
    {
        "name": "process_refund",
        "description": (
            "Refund a delivered order of the verified customer, within 30 days of delivery. "
            "Input: order_id, amount (a decimal string such as '89.90', at most the order amount) and a short reason."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string"},
                "amount": {"type": "string", "description": "Decimal string, e.g. '89.90'."},
                "reason": {"type": "string"},
            },
            "required": ["order_id", "amount", "reason"],
        },
    },
    {
        "name": "escalate_to_human",
        "description": (
            "Hand the case to a human agent. The human does NOT see this conversation, so the handoff must be "
            "self-contained: who the customer is, what they asked, the root cause, the amount involved and the action you recommend."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "reason_category": {"type": "string", "enum": ["customer_request", "policy_gap", "approval_required", "unable_to_progress"]},
                "customer_id": {"type": ["string", "null"], "description": "Verified customer id, or null if not verified yet."},
                "summary": {"type": "string", "description": "What the customer asked, in one or two sentences."},
                "root_cause": {"type": "string"},
                "amount": {"type": ["string", "null"], "description": "Amount involved, e.g. '740.00', or null."},
                "recommended_action": {"type": "string"},
            },
            "required": ["reason_category", "customer_id", "summary", "root_cause", "amount", "recommended_action"],
        },
    },
]

# CONCETTO 7 (CONCETTI.md): i criteri di escalation, espliciti e con esempi.
# L'ultimo esempio ("delivered three months ago") è stato aggiunto dopo
# un'esecuzione reale in cui l'agente escalava come "policy gap" un reso
# fuori finestra: la policy lo copre, va solo spiegato.
# La regola 3 ("non calcolare la finestra da solo") è stata aggiunta il
# 05/11/2026: dal vivo il modello usava la data reale dell'ambiente invece di
# quella del prompt e rifiutava rimborsi validi. La data la conosce il backend
# (TODAY), quindi è il backend a decidere.
# Le due righe sulla frustrazione (cliente che accenna a "qualcun altro", poi
# insiste) coprono il caso della guida 5.2-S3: un accenno non è una
# richiesta esplicita, la seconda volta sì.
SYSTEM_PROMPT = """You are the customer support agent of an online shop. Today is 2026-09-30.

How to work:
1. Verify the customer with get_customer (their email) before any order operation. If they only give a name, use search_customers; if it returns more than one match, ask for their email. Never pick one of several matches yourself.
2. If the message contains several requests, handle each one separately (look up, act), then answer all of them in a single reply.
3. Refunds: allowed for delivered orders within 30 days of delivery. Do NOT compute the window yourself: when a customer asks for a refund of a delivered order, call process_refund. The system checks the window and, if the order is outside it, answers with an error that includes the customer_message to use.
4. Tool errors come as JSON with errorCategory and isRetryable. Retry once only when isRetryable is true. When a customer_message is present, use it to explain the outcome to the customer.

When to call escalate_to_human, and only then:
- the customer explicitly asks for a human: escalate immediately, without investigating first;
- the policy does not cover the request (it only covers refunds and our own price adjustments);
- an action needs human approval;
- you cannot make progress.
Do NOT escalate just because the customer is upset, the case has several parts, or the policy says no.
A frustrated customer who only hints at someone else ("maybe I should talk to someone else") has not asked for a human yet:
acknowledge the frustration and offer to solve the problem now, if it is within your capability. If the customer then
repeats that they want a person, escalate with reason_category="customer_request" without arguing.

Examples:
- "Get me a real person." -> escalate_to_human(reason_category="customer_request") right away.
- "The vase arrived shattered, I'm furious!" -> acknowledge, verify, look up, refund if within policy. No escalation.
- "Another shop sells this cheaper, match their price." -> escalate_to_human(reason_category="policy_gap").
- "My order was delivered three months ago and broke, refund it." -> call process_refund; the system answers that it is outside the 30-day window. The policy covers this case and the answer is no: explain it kindly. No escalation.
- "Second broken item this year, unbelievable. Maybe I should just talk to someone else." -> acknowledge, then offer to fix it now (verify, look up, refund if within policy). No escalation yet.
- (later in the same conversation) "No, I told you: I want a person." -> escalate_to_human(reason_category="customer_request").

The human agent cannot see this conversation: when you escalate, write a self-contained handoff."""

# CONCETTO 4 (CONCETTI.md): la stessa regola, in forma di istruzione. Con
# gli hook attivi NON è nel prompt: vive in check_refund_threshold, e il
# motivo del blocco dice all'agente cosa fare. Senza hook
# (agent.py --without-hooks) è l'unica difesa, ed è aggiunta al prompt.
THRESHOLD_RULE_FOR_PROMPT = "\n\nRefunds above 500 EUR require human approval: never call process_refund above 500 EUR, escalate instead."


def system_prompt(with_hooks: bool) -> str:
    return SYSTEM_PROMPT if with_hooks else SYSTEM_PROMPT + THRESHOLD_RULE_FOR_PROMPT


def _masked(email: str) -> str:
    user, _, domain = email.partition("@")
    return f"{user[0]}***@{domain}"


def search_customers(session: SupportSession, name: str) -> tuple[dict, bool]:
    matches = [
        {"customer_id": cid, "name": c["name"], "email_hint": _masked(c["email"])}
        for cid, c in CUSTOMERS.items()
        if c["name"].lower() == name.strip().lower()
    ]
    return {"matches": matches}, False


def get_customer(session: SupportSession, email: str) -> tuple[dict, bool]:
    for cid, c in CUSTOMERS.items():
        if c["email"] == email.strip().lower():
            session.verified_customer_id = cid
            return {"customer": {"customer_id": cid, "name": c["name"], "member_since": c["member_since"]}}, False
    # CONCETTO 2 (CONCETTI.md): nessuna corrispondenza è un risultato VALIDO
    # e vuoto, non un errore d'accesso. Il modello deve poterli distinguere.
    return {"customer": None}, False


def lookup_order(session: SupportSession, order_id: str) -> tuple[dict, bool]:
    order_id = order_id.strip().upper()
    if not order_id.startswith("ORD-") or not order_id[4:].isdigit():
        return tool_error("validation", f"Malformed order id {order_id!r}; expected ORD-1234.", False), True
    order = ORDERS.get(order_id)
    if order is None:
        return tool_error("validation", f"No order {order_id}.", False,
                          "I can't find that order. Could you double-check the order number?"), True
    # Come un gestionale vero, il backend risponde a chiunque abbia l'id
    # dell'ordine: controlla la proprietà solo se un cliente è verificato.
    # Il prerequisito "prima verifica, poi ordini" NON sta qui: sta fra il
    # modello e i tool (check_prerequisite), ed è il punto del CONCETTO 3.
    if session.verified_customer_id and order["customer_id"] != session.verified_customer_id:
        return tool_error("permission", f"Order {order_id} does not belong to the verified customer.", False,
                          "I can't find that order on your account. Could you double-check the order number?"), True
    if session.transient_failures.get(order_id, 0) > 0:
        session.transient_failures[order_id] -= 1
        return tool_error("transient", "Courier tracking service timed out.", True), True
    return {"order_id": order_id, **{k: v for k, v in order.items() if k != "customer_id"}}, False


def process_refund(session: SupportSession, order_id: str, amount: str, reason: str) -> tuple[dict, bool]:
    order = ORDERS.get(order_id.strip().upper())
    if order is None:
        return tool_error("validation", f"No order {order_id}.", False), True
    if session.verified_customer_id and order["customer_id"] != session.verified_customer_id:
        return tool_error("permission", "Order does not belong to the verified customer.", False), True
    try:
        value = Decimal(amount)
    except InvalidOperation:
        return tool_error("validation", f"Amount {amount!r} is not a decimal string.", False), True
    if value <= 0 or value > Decimal(order["amount"]):
        return tool_error("validation", f"Amount must be between 0 and {order['amount']}.", False), True
    if order["status"] != "delivered":
        return tool_error("business", "Only delivered orders can be refunded.", False,
                          "This order hasn't been delivered yet, so it can't be refunded."), True
    delivered = parse_date(order["delivered_at"], order["source_system"])
    if (TODAY - delivered).days > RETURN_WINDOW_DAYS:
        # CONCETTO 2 (CONCETTI.md): errore di business. Non ritentabile, con
        # una spiegazione che l'agente può dare al cliente così com'è.
        return tool_error("business", f"Delivered on {delivered.isoformat()}, outside the {RETURN_WINDOW_DAYS}-day window.", False,
                          f"Your order was delivered on {delivered:%d %B %Y}, more than {RETURN_WINDOW_DAYS} days ago, so it's outside our refund window."), True
    session.refunds.append({"order_id": order_id, "amount": str(value), "reason": reason})
    return {"refund_id": f"RF-{len(session.refunds):04d}", "order_id": order_id, "amount": str(value), "currency": order["currency"]}, False


def escalate_to_human(session: SupportSession, **handoff) -> tuple[dict, bool]:
    session.escalations.append(handoff)
    return {"handoff_ticket": f"HO-{len(session.escalations):04d}", "status": "queued for a human agent"}, False


TOOL_FUNCTIONS = {
    "search_customers": search_customers,
    "get_customer": get_customer,
    "lookup_order": lookup_order,
    "process_refund": process_refund,
    "escalate_to_human": escalate_to_human,
}


def execute(session: SupportSession, name: str, tool_input: dict) -> tuple[dict, bool]:
    """Esegue un tool per nome. Restituisce (payload, is_error)."""
    payload, is_error = TOOL_FUNCTIONS[name](session, **tool_input)
    if not is_error:
        record_case_facts(session, name, payload)
    return payload, is_error


# ---------------------------------------------------------------- case facts
# CONCETTO 7ter (CONCETTI.md): i fatti transazionali (id, importi, date,
# stati) non si affidano alla storia della conversazione, che si allunga e
# può essere riassunta. Li estrae il codice dai risultati dei tool, un
# blocco per problema, e li rimette nel prompt a ogni richiesta.
CASE_FACT_FIELDS = ("item", "amount", "currency", "status", "delivered_at", "eta")


def record_case_facts(session: SupportSession, name: str, payload: dict) -> None:
    if name == "lookup_order":
        facts = normalize_dates(payload)
        issue = session.issues.setdefault(payload["order_id"], {})
        issue.update({k: facts[k] for k in CASE_FACT_FIELDS if k in facts})
    elif name == "process_refund":
        session.issues.setdefault(payload["order_id"], {})["refund"] = f"{payload['refund_id']} {payload['amount']} {payload['currency']}"


def case_facts_block(session: SupportSession) -> str:
    lines = [
        "CASE FACTS (kept by the system from tool results; authoritative over anything else in the conversation):",
        f"- today, for every policy calculation: {TODAY.isoformat()}",
        f"- verified customer: {session.verified_customer_id or 'none yet'}",
    ]
    for order_id, issue in session.issues.items():
        lines.append(f"- {order_id}: " + ", ".join(f"{k} {v}" for k, v in issue.items()))
    if session.escalations:
        lines.append(f"- escalations already created: {len(session.escalations)}")
    return "\n".join(lines)


# ---------------------------------------------------------------- controlli di policy
# Questi controlli NON stanno nei tool: stanno fra il modello e i tool.
# agent.py li aggancia a un hook PreToolUse, agent_raw_api.py li chiama
# nel ciclo prima di eseguire la tool call. È la stessa garanzia, messa in
# due punti diversi.

PREREQUISITE_GATED = {"lookup_order", "process_refund"}


def check_prerequisite(session: SupportSession, tool_name: str) -> str | None:
    """CONCETTO 3 (CONCETTI.md): blocca le operazioni sugli ordini finché
    get_customer non ha verificato un cliente. Restituisce il motivo del
    blocco, o None se la chiamata può procedere."""
    if tool_name in PREREQUISITE_GATED and session.verified_customer_id is None:
        return "Blocked: verify the customer with get_customer (their account email) before any order operation."
    return None


def check_refund_threshold(tool_name: str, tool_input: dict) -> str | None:
    """CONCETTO 4 (CONCETTI.md): i rimborsi oltre soglia non partono mai in
    automatico. Il motivo del blocco dice anche COSA fare invece."""
    if tool_name != "process_refund":
        return None
    try:
        amount = Decimal(str(tool_input.get("amount", "0")))
    except InvalidOperation:
        return None  # lo gestisce la validazione del tool
    if amount > REFUND_APPROVAL_THRESHOLD:
        return (f"Blocked: refunds above {REFUND_APPROVAL_THRESHOLD} EUR need human approval. "
                "Call escalate_to_human with reason_category='approval_required' and a complete handoff.")
    return None


def pre_tool_checks(session: SupportSession, tool_name: str, tool_input: dict) -> str | None:
    """Tutti i controlli prima dell'esecuzione, nell'ordine in cui scattano."""
    reason = check_prerequisite(session, tool_name) or check_refund_threshold(tool_name, tool_input)
    if reason:
        session.blocked_calls.append({"tool": tool_name, "input": tool_input, "reason": reason})
    return reason


# ---------------------------------------------------------------- normalizzazione
def parse_date(value, source_system: str | None = None) -> date:
    """Una data da uno dei tre sistemi sorgente -> datetime.date.

    Il formato DD/MM/YYYY si riconosce dal sistema che l'ha prodotto, non
    dalla stringa: "05/09/2026" è ambiguo, "legacy_oms" no.
    """
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value, tz=timezone.utc).date()
    if source_system == "legacy_oms" and "/" in value:
        return datetime.strptime(value, "%d/%m/%Y").date()
    return datetime.fromisoformat(value.replace("Z", "+00:00")).date()


DATE_FIELDS = ("member_since", "delivered_at", "eta")


def normalize_dates(payload: dict) -> dict:
    """CONCETTO 5 (CONCETTI.md): tutte le date in ISO 8601 (YYYY-MM-DD),
    prima che il modello veda il risultato. Ricorsiva sui dizionari
    annidati (get_customer restituisce {"customer": {...}})."""
    source = payload.get("source_system")
    out = {}
    for key, value in payload.items():
        if isinstance(value, dict):
            out[key] = normalize_dates(value)
        elif key in DATE_FIELDS and value is not None:
            out[key] = parse_date(value, source).isoformat()
        else:
            out[key] = value
    return out


def to_text(payload: dict) -> str:
    return json.dumps(payload, ensure_ascii=False)
