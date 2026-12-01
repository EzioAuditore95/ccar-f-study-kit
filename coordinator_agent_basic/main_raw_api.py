"""Stessa demo di main.py (pattern coordinator-subagent, smistamento ticket
di supporto), ma con l'API Anthropic "raw" (pacchetto `anthropic`) invece
del Claude Agent SDK.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella, sezione 9 (spiega
perché, contrariamente alla prima versione di questo documento, replicare
il pattern con l'API raw è possibile e persino più diretto su un punto
preciso). I commenti qui sotto sono numerati (CONCETTO 7, ...) e
proseguono la numerazione locale di main.py (CONCETTO 0-6).

Qui NON esiste alcun tool built-in "Agent", nessun `AgentDefinition`,
nessuna esecuzione asincrona con notifica di completamento: la delega è
un ciclo agentico scritto a mano DENTRO un altro ciclo agentico scritto a
mano — il coordinator sceglie un subagente chiamando un tool di delega, e
il NOSTRO codice Python (non il modello) esegue quella delega avviando un
secondo, indipendente ciclo `client.messages.create()` con il system
prompt e il tools= di quel subagente soltanto.

Richiede ANTHROPIC_API_KEY nell'ambiente: a differenza del Claude Agent
SDK (che riusa la sessione della CLI `claude` già autenticata), il
pacchetto `anthropic` grezzo non eredita quella sessione.
"""

import sys
from pathlib import Path

# necessario per trovare shared/ nella root del repo, indipendentemente
# dalla cwd da cui viene lanciato lo script
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import anthropic

from shared import raw_api_logger

# CONCETTO 7 (CONCETTI.md): qui, a differenza di main.py, non c'è un
# motivo empiricamente verificato per usare un modello diverso per il
# coordinator. Nella versione SDK serviva perché il coordinator VEDEVA
# comunque gli otto tool azione (CONCETTO 5/6 di main.py) e doveva saper
# recuperare da un tentativo di bypass negato; qui il coordinator non
# riceve mai quei tool nel proprio `tools=` (vedi CONCETTO 8), quindi quel
# problema specifico non si pone strutturalmente. Resta comunque
# un'ipotesi NON verificata in questo repository (nessun ANTHROPIC_API_KEY
# disponibile nell'ambiente in cui questo file è stato scritto): se in
# pratica risultasse comunque inaffidabile, alzare MODEL_COORDINATOR a un
# modello più capace resta l'intervento naturale, esattamente come in
# main.py.
MODEL_COORDINATOR = "claude-haiku-4-5"
MODEL = "claude-haiku-4-5"

# Un giro basta quasi sempre per il subagente (tool_use -> tool_result ->
# stop): stesso valore di model_driven_example_raw_api.py, stesso ruolo di
# backstop (non di meccanismo primario di terminazione, vedi CONCETTO 9).
MAX_SUBAGENT_TURNS = 4

REASON_SCHEMA = {
    "type": "object",
    "properties": {
        "reason": {
            "type": "string",
            "description": "Brief justification for this action, based on the ticket text.",
        }
    },
    "required": ["reason"],
}

# Stesse otto azioni finali di main.py e di model_driven_example_raw_api.py
# (duplicate, non importate: stessa convenzione dei dati di dominio vista
# negli altri script gemelli di questo repository).
ACTION_DESCRIPTIONS = {
    "escalate_to_billing_lead": "Escalate an urgent billing issue from an unhappy customer to a human billing lead.",
    "standard_billing_queue": "Route a non-urgent billing issue to the standard billing support queue.",
    "escalate_to_engineering": "Escalate a high-urgency technical issue to the engineering team.",
    "standard_support_queue": "Route a technical or account issue with no special signal to the standard support queue.",
    "self_service_kb_link": "Reply to a low-urgency account request with a link to the self-service knowledge base.",
    "flag_for_retention_team": "Flag an unhappy customer's account issue for the retention team, to help prevent churn.",
    "auto_thank_you_reply": "Send an automatic thank-you reply to a positive, general-purpose message.",
    "standard_queue": "Route a general message with no special signal to the standard queue.",
}

# Stessa ripartizione di SUBAGENT_ACTIONS in main.py: quale sottoinsieme di
# azioni appartiene a ciascun subagente.
SUBAGENT_ACTIONS = {
    "billing_agent": ["escalate_to_billing_lead", "standard_billing_queue"],
    "technical_agent": ["escalate_to_engineering", "standard_support_queue"],
    "account_agent": [
        "self_service_kb_link",
        "flag_for_retention_team",
        "standard_support_queue",
    ],
    "general_agent": ["auto_thank_you_reply", "standard_queue"],
}

# Stessi system prompt "privati" per subagente visti in SUBAGENTS
# (AgentDefinition.prompt) di main.py.
SUBAGENT_SYSTEM_PROMPTS = {
    "billing_agent": (
        "You are a billing support specialist. Read the customer ticket "
        "you are given and call exactly ONE tool:\n"
        "- escalate_to_billing_lead: high urgency AND negative sentiment\n"
        "- standard_billing_queue: otherwise\n"
        "Always pass a short 'reason' explaining your choice."
    ),
    "technical_agent": (
        "You are a technical support specialist. Read the customer "
        "ticket you are given and call exactly ONE tool:\n"
        "- escalate_to_engineering: high urgency\n"
        "- standard_support_queue: otherwise\n"
        "Always pass a short 'reason' explaining your choice."
    ),
    "account_agent": (
        "You are an account support specialist. Read the customer "
        "ticket you are given and call exactly ONE tool:\n"
        "- self_service_kb_link: low urgency\n"
        "- flag_for_retention_team: negative sentiment (and not low urgency)\n"
        "- standard_support_queue: otherwise\n"
        "Always pass a short 'reason' explaining your choice."
    ),
    "general_agent": (
        "You are a general support specialist. Read the customer "
        "message you are given and call exactly ONE tool:\n"
        "- auto_thank_you_reply: positive sentiment\n"
        "- standard_queue: otherwise\n"
        "Always pass a short 'reason' explaining your choice."
    ),
}

# Stesse `description` di AgentDefinition in main.py: qui diventano le
# `description` dei tool di delega (CONCETTO 8), lette dal coordinator per
# scegliere quale subagente merita il ticket.
SUBAGENT_DESCRIPTIONS = {
    "billing_agent": (
        "Handles billing and payment tickets: escalates urgent, "
        "unhappy-customer cases to a human lead, routes the rest to "
        "the standard billing queue."
    ),
    "technical_agent": (
        "Handles technical/product tickets: escalates high-urgency "
        "issues to engineering, routes the rest to standard support."
    ),
    "account_agent": (
        "Handles account-management tickets: points low-urgency "
        "requests to self-service, flags unhappy customers for "
        "retention, routes the rest to standard support."
    ),
    "general_agent": (
        "Handles general-purpose messages that are not billing, "
        "technical or account issues: thanks positive feedback, "
        "routes the rest to the standard queue."
    ),
}

COORDINATOR_SYSTEM_PROMPT = (
    "You are the coordinator of a customer-support triage system. Read "
    "the raw customer ticket and decide which ONE specialized subagent "
    "should handle it, based on its topic, by calling the matching "
    "delegation tool. Do not try to judge urgency or sentiment yourself "
    "— that is the subagent's job."
)


def _action_tools_for(subagent_name: str) -> list[dict]:
    return [
        {
            "name": name,
            "description": ACTION_DESCRIPTIONS[name],
            "input_schema": REASON_SCHEMA,
        }
        for name in SUBAGENT_ACTIONS[subagent_name]
    ]


# CONCETTO 8 (CONCETTI.md): il tool di delega, e perché il suo schema è
# VUOTO. Nella versione SDK, Claude doveva ricopiare il testo del ticket
# nel parametro `prompt` del tool "Agent" (perché il motore avvia un
# subagente come sessione a sé, che non "eredita" automaticamente il
# ticket). Qui invece siamo NOI (il codice Python in decide(), sotto) a
# tenere il testo del ticket e a passarlo esplicitamente al sotto-ciclo
# quando eseguiamo la delega — non serve chiedere al modello di
# ripeterlo, quindi non c'è alcun rischio che lo parafrasi o lo tronchi.
# Il tool di delega serve solo a far scegliere QUALE subagente, non a
# trasportare dati: uno schema con zero properties basta.
#
# Punto ancora più importante: qui non c'è NESSUN modo per il coordinator
# di chiamare un tool azione per sbaglio o di proposito — quei tool non
# fanno parte di `tools=` in questa chiamata, quindi non esistono affatto
# nella sua richiesta. In main.py (SDK) serviva un callback `can_use_tool`
# per impedire un bypass reale, verificato empiricamente (CONCETTO 5/6 di
# main.py): qui quel problema semplicemente non può presentarsi, perché
# il controllo su "quali tool sono visibili in QUESTA chiamata" è
# esplicito e locale ad ogni singola `client.messages.create()` — non una
# proprietà di un'intera sessione condivisa come nell'SDK (dove un server
# MCP registrato a livello di sessione resta visibile ovunque).
DELEGATION_TOOLS = [
    {
        "name": f"delegate_to_{name}",
        "description": description,
        "input_schema": {"type": "object", "properties": {}},
    }
    for name, description in SUBAGENT_DESCRIPTIONS.items()
]

SAMPLE_TICKETS = [
    "I was charged twice for my subscription this month and I'm furious, "
    "I need this fixed right now!",
    "The app crashes every time I try to upload a file, and it's blocking "
    "my whole team from working.",
    "How do I change the email address linked to my account?",
    "Just wanted to say the new dashboard update looks great, nice job!",
]


def execute_action(tool_name: str, tool_input: dict) -> str:
    """Esegue davvero l'azione scelta dal subagente (qui: solo una
    conferma testuale, come in model_driven_example_raw_api.py)."""
    reason = tool_input.get("reason", "")
    return f"Action '{tool_name}' recorded. Reason: {reason}"


# CONCETTO 9 (CONCETTI.md): il ciclo agentico del subagente — stessa
# meccanica di model_driven_example_raw_api.py::decide() (tool_use ->
# execute_action -> tool_result, terminato da stop_reason == "tool_use",
# non da MAX_SUBAGENT_TURNS, che resta un backstop di sicurezza) — ma qui
# è una FUNZIONE A SÉ, chiamata dal coordinator invece che dal punto di
# ingresso dello script. Riceve solo il testo del ticket e il proprio
# system prompt/tools: non vede né il ragionamento né la scelta del
# coordinator che l'ha invocata, esattamente come il subagente SDK non
# vede il prompt del coordinator (CONCETTO 3 di main.py).
def run_subagent(client: anthropic.Anthropic, subagent_name: str, ticket_text: str) -> dict:
    system_prompt = SUBAGENT_SYSTEM_PROMPTS[subagent_name]
    tools = _action_tools_for(subagent_name)
    messages = [{"role": "user", "content": ticket_text}]
    action_name = None
    reason = None

    for turn in range(1, MAX_SUBAGENT_TURNS + 1):
        response = client.messages.create(
            model=MODEL,
            max_tokens=512,
            system=system_prompt,
            tools=tools,
            tool_choice={"type": "auto"},
            messages=messages,
        )
        raw_api_logger.log_response(response, turn)

        tool_use_block = next(
            (block for block in response.content if block.type == "tool_use"), None
        )
        if tool_use_block is None:
            break

        action_name = tool_use_block.name
        reason = tool_use_block.input.get("reason", "")

        messages.append({"role": "assistant", "content": response.content})
        result_text = execute_action(action_name, tool_use_block.input)
        tool_results = [
            {"type": "tool_result", "tool_use_id": tool_use_block.id, "content": result_text}
        ]
        messages.append({"role": "user", "content": tool_results})
        raw_api_logger.log_tool_results(tool_results)

        if response.stop_reason == "tool_use":
            break

    if action_name is None:
        raise RuntimeError(f"Il subagente '{subagent_name}' non ha chiamato nessun tool azione.")
    return {"action": action_name, "reason": reason}


def decide(client: anthropic.Anthropic, ticket_text: str) -> dict:
    # CONCETTO 8 (CONCETTI.md): il coordinator fa UNA SOLA chiamata, come
    # code_driven_example_raw_api.py — non c'è bisogno di un loop multi-
    # turno qui: il tool di delega non viene mai "eseguito e rimandato
    # indietro" al coordinator (a differenza del tool azione dentro
    # run_subagent, sopra). Una volta letto QUALE tool di delega Claude ha
    # scelto, il resto del lavoro (CONCETTO 9) parte come una chiamata
    # Python separata — il coordinator non vede mai il suo risultato, e
    # non ne ha bisogno: il suo compito finisce nel momento in cui sceglie
    # il subagente.
    response = client.messages.create(
        model=MODEL_COORDINATOR,
        max_tokens=512,
        system=COORDINATOR_SYSTEM_PROMPT,
        tools=DELEGATION_TOOLS,
        tool_choice={"type": "auto"},
        messages=[{"role": "user", "content": ticket_text}],
    )
    raw_api_logger.log_response(response, turn=1)

    tool_use_block = next(
        (block for block in response.content if block.type == "tool_use"), None
    )
    if tool_use_block is None:
        raise RuntimeError("Il coordinator non ha delegato a nessun subagente.")

    subagent_name = tool_use_block.name.removeprefix("delegate_to_")
    subagent_decision = run_subagent(client, subagent_name, ticket_text)
    return {"subagent": subagent_name, **subagent_decision}


def run() -> None:
    client = anthropic.Anthropic()
    for i, ticket in enumerate(SAMPLE_TICKETS, start=1):
        decision = decide(client, ticket)
        print(f"\n--- Ticket {i} ---")
        print(f"testo: {ticket!r}")
        print(f"subagente (scelto dal coordinator): {decision['subagent']}")
        print(f"azione (scelta dal subagente): {decision['action']} ({decision['reason']})")


if __name__ == "__main__":
    raw_api_logger.configure_logging()
    run()
