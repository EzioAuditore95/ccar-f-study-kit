"""Terzo pattern per lo stesso scenario di decision_making/ (smistamento
ticket di supporto): non più "un solo Claude con più tool" (model_driven_
example.py), ma un **coordinator che delega a subagenti specializzati**.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella. I commenti qui
sotto sono numerati (CONCETTO 1, 2, ...) e sono locali a questo task (non
proseguono la numerazione di decision_making/CONCETTI.md, anche se il
task è concettualmente collegato).

Stessi 4 ticket e stesse 8 azioni finali di decision_making/model_driven_
example.py, ma organizzate su due livelli:
1. Un **coordinator** legge il ticket grezzo e decide SOLO a quale
   subagente specializzato delegarlo (billing/technical/account/general) —
   non decide l'azione, non chiama mai un tool applicativo.
2. Il **subagente scelto** (definito con AgentDefinition, invocato dal
   coordinator tramite il tool built-in "Agent") riceve il ticket e
   decide, con il proprio prompt e il proprio sottoinsieme di tool, quale
   azione applicativa intraprendere — lo stesso tipo di scelta vista in
   model_driven_example.py, ma con un contesto e un toolset molto più
   piccoli e mirati.

Richiede che la CLI di Claude Code sia autenticata: riusa le credenziali
già configurate; non serve ANTHROPIC_API_KEY se sei già loggato.
"""

import asyncio
import sys
from pathlib import Path

# necessario per trovare shared/ nella root del repo, indipendentemente
# dalla cwd da cui viene lanciato lo script
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from claude_agent_sdk import (
    AgentDefinition,
    ClaudeAgentOptions,
    PermissionResultAllow,
    PermissionResultDeny,
    ToolPermissionContext,
    create_sdk_mcp_server,
    query,
    tool,
)

from shared.message_logger import configure_logging, log_message

# CONCETTO 0 (CONCETTI.md): due modelli per due ruoli diversi, non lo
# stesso modello ovunque. I subagenti fanno un compito ristretto (una
# scelta tra 2-3 tool, con un prompt dedicato) e restano su haiku, come
# nel resto del repository. Il coordinator invece deve anche saper
# RECUPERARE correttamente quando un tentativo diretto viene negato da
# can_use_tool (CONCETTO 5) — verificato empiricamente, su più run, che
# claude-haiku-4-5 in quel ruolo preciso è inaffidabile: a volte ripete la
# stessa chiamata negata, a volte si arrende scrivendo una spiegazione a
# parole invece di ritentare con Agent, anche con un prompt che mostra la
# chiamata esatta da fare (few-shot, vedi COORDINATOR_SYSTEM_PROMPT). Un
# modello più capace nel ruolo di coordinator/orchestratore, mantenendo
# haiku sui subagenti "foglia", è sia la scelta pratica sia un punto
# didattico reale (Domain 1, Task 1.4/1.5 della guida d'esame): allocare
# capacità dove il compito è più delicato, non ovunque allo stesso modo.
MODEL_COORDINATOR = "claude-sonnet-5"
MODEL = "claude-haiku-4-5"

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


# CONCETTO 1 (CONCETTI.md): le stesse otto azioni applicative di
# model_driven_example.py, definite allo stesso modo (un tool per azione).
# Qui però nessuna verrà mai resa disponibile a UN SOLO agente con tutte e
# otto: ciascun subagente (sotto) ne vedrà solo il proprio sottoinsieme.
def _make_action_tool(name: str, description: str):
    @tool(name, description, REASON_SCHEMA)
    async def _action(args: dict) -> dict:
        reason = args.get("reason", "")
        text = f"Action '{name}' recorded. Reason: {reason}"
        return {"content": [{"type": "text", "text": text}]}

    return _action


ACTION_TOOLS = [
    _make_action_tool(
        "escalate_to_billing_lead",
        "Escalate an urgent billing issue from an unhappy customer to a human billing lead.",
    ),
    _make_action_tool(
        "standard_billing_queue",
        "Route a non-urgent billing issue to the standard billing support queue.",
    ),
    _make_action_tool(
        "escalate_to_engineering",
        "Escalate a high-urgency technical issue to the engineering team.",
    ),
    _make_action_tool(
        "standard_support_queue",
        "Route a technical or account issue with no special signal to the standard support queue.",
    ),
    _make_action_tool(
        "self_service_kb_link",
        "Reply to a low-urgency account request with a link to the self-service knowledge base.",
    ),
    _make_action_tool(
        "flag_for_retention_team",
        "Flag an unhappy customer's account issue for the retention team, to help prevent churn.",
    ),
    _make_action_tool(
        "auto_thank_you_reply",
        "Send an automatic thank-you reply to a positive, general-purpose message.",
    ),
    _make_action_tool(
        "standard_queue",
        "Route a general message with no special signal to the standard queue.",
    ),
]

TRIAGE_SERVER = create_sdk_mcp_server(name="triage", tools=ACTION_TOOLS)

# Stesso namespacing mcp__<server>__<tool> visto in model_driven_example.py
# (CONCETTO 12 di quel CONCETTI.md).
QUALIFIED_ACTION_TOOL_NAMES = {f"mcp__triage__{t.name}" for t in ACTION_TOOLS}

# CONCETTO 2 (CONCETTI.md): quale sottoinsieme di azioni appartiene a
# ciascun subagente. Sono gli stessi rami di decision_tree.py, ma qui ogni
# "specialista" vede SOLO le proprie azioni, non tutte e otto.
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


def _qualified(action_names: list[str]) -> list[str]:
    return [f"mcp__triage__{name}" for name in action_names]


# CONCETTO 3 (CONCETTI.md): AgentDefinition — un subagente programmatico,
# non un file .claude/agents/*.md su disco. `description` è ciò che il
# coordinator legge per scegliere QUALE subagente delegare (stesso ruolo
# giocato dalla `description` di un @tool in model_driven_example.py,
# CONCETTO 12 di quel task — ma qui a scegliere un intero agente, non una
# singola tool call). `prompt` è il system prompt privato del subagente:
# non vede né le regole né i ticket delle altre categorie.
SUBAGENTS = {
    "billing_agent": AgentDefinition(
        description=(
            "Handles billing and payment tickets: escalates urgent, "
            "unhappy-customer cases to a human lead, routes the rest to "
            "the standard billing queue."
        ),
        prompt=(
            "You are a billing support specialist. Read the customer ticket "
            "you are given and call exactly ONE tool:\n"
            "- escalate_to_billing_lead: high urgency AND negative sentiment\n"
            "- standard_billing_queue: otherwise\n"
            "Always pass a short 'reason' explaining your choice."
        ),
        tools=_qualified(SUBAGENT_ACTIONS["billing_agent"]),
        model=MODEL,
    ),
    "technical_agent": AgentDefinition(
        description=(
            "Handles technical/product tickets: escalates high-urgency "
            "issues to engineering, routes the rest to standard support."
        ),
        prompt=(
            "You are a technical support specialist. Read the customer "
            "ticket you are given and call exactly ONE tool:\n"
            "- escalate_to_engineering: high urgency\n"
            "- standard_support_queue: otherwise\n"
            "Always pass a short 'reason' explaining your choice."
        ),
        tools=_qualified(SUBAGENT_ACTIONS["technical_agent"]),
        model=MODEL,
    ),
    "account_agent": AgentDefinition(
        description=(
            "Handles account-management tickets: points low-urgency "
            "requests to self-service, flags unhappy customers for "
            "retention, routes the rest to standard support."
        ),
        prompt=(
            "You are an account support specialist. Read the customer "
            "ticket you are given and call exactly ONE tool:\n"
            "- self_service_kb_link: low urgency\n"
            "- flag_for_retention_team: negative sentiment (and not low urgency)\n"
            "- standard_support_queue: otherwise\n"
            "Always pass a short 'reason' explaining your choice."
        ),
        tools=_qualified(SUBAGENT_ACTIONS["account_agent"]),
        model=MODEL,
    ),
    "general_agent": AgentDefinition(
        description=(
            "Handles general-purpose messages that are not billing, "
            "technical or account issues: thanks positive feedback, "
            "routes the rest to the standard queue."
        ),
        prompt=(
            "You are a general support specialist. Read the customer "
            "message you are given and call exactly ONE tool:\n"
            "- auto_thank_you_reply: positive sentiment\n"
            "- standard_queue: otherwise\n"
            "Always pass a short 'reason' explaining your choice."
        ),
        tools=_qualified(SUBAGENT_ACTIONS["general_agent"]),
        model=MODEL,
    ),
}

# CONCETTO 4 (CONCETTI.md): il coordinator NON classifica con uno schema di
# output strutturato (come code_driven_example.py) e non decide mai
# un'azione (come model_driven_example.py): la sua unica scelta è QUALE
# subagente merita il ticket. Le regole per categoria->subagente restano
# comunque esplicite qui, in linguaggio naturale, per la stessa ragione
# spiegata in model_driven_example.py (CONCETTI.md, sezione 11): guidare
# Claude come si guiderebbe una persona nuova in un ruolo di smistamento.
#
# Nota pratica, importante (CONCETTI.md, sezione 5): con 4 subagenti e i
# loro 8 tool azione tutti registrati sullo stesso server MCP, quei tool
# restano VISIBILI a Claude anche a livello di coordinator (la visibilità
# di un tool MCP è una proprietà dell'intera sessione, non del singolo
# subagente — vedi CONCETTO 5). Verificato empiricamente su più run: un
# divieto anche esplicito in linguaggio naturale ("non chiamare i tool
# azione") NON basta con un modello piccolo come claude-haiku-4-5 — il
# coordinator prova comunque a chiamare un'azione direttamente, si vede
# negare il permesso da can_use_tool (sotto), e spesso NON si riprende
# nemmeno dopo il deny: o riprova con un'altra azione ancora sbagliata, o
# si "arrende" scrivendo una frase in linguaggio naturale del tipo "Route
# to: billing_agent" SENZA mai delegare davvero — l'anti-pattern
# "checking for assistant text content as a completion indicator" citato
# nella guida d'esame (Domain 1, Task 1.1). Quello che funziona in modo
# affidabile è mostrare la chiamata ESATTA da fare (un mini few-shot),
# non solo descriverla a parole: con l'esempio concreto sotto, il
# coordinator chiama Agent correttamente al primo tentativo. Il
# can_use_tool (CONCETTO 5) resta comunque la garanzia che fa davvero
# fede, non il prompt: se anche il modello sbagliasse, il tool azione
# verrebbe comunque negato.
COORDINATOR_SYSTEM_PROMPT = (
    "You are the coordinator of a customer-support triage system. You "
    "have exactly ONE tool available to you: Agent. You do not have, and "
    "must never attempt to use, any billing/technical/account/general "
    "action tool directly, even if one appears to exist — that is "
    "reserved for specialized subagents, and any such attempt will be "
    "denied by the system.\n\n"
    "Read the raw customer ticket and decide which ONE specialized "
    "subagent should handle it, based on its topic:\n"
    "- billing_agent: billing or payment issues\n"
    "- technical_agent: technical or product issues (e.g. bugs, crashes)\n"
    "- account_agent: account-management issues (e.g. changing settings)\n"
    "- general_agent: anything else (general feedback, questions)\n\n"
    "For EVERY ticket, your first and only tool call must look like this "
    "(example for a billing ticket):\n"
    "Agent(subagent_type='billing_agent', description='<short task "
    "description>', prompt='<the ticket text, verbatim>')\n\n"
    "If a tool call of yours is ever denied, that means you tried to act "
    "directly: immediately retry by calling the Agent tool instead — do "
    "not give up and do not just describe in words what should happen. "
    "Do not try to judge urgency or sentiment yourself — that is the "
    "subagent's job. Once the subagent responds, relay a short one-line "
    "confirmation of what was decided."
)

# CONCETTO 5 (CONCETTI.md): perché "chi può chiamare cosa" richiede un
# can_use_tool, non basta allowed_tools. `AgentDefinition.tools` da solo
# NON basta a dare al subagente il permesso di chiamare i tool azione: è
# stato verificato empiricamente che, senza anche un'autorizzazione a
# livello di sessione (padre), il subagente riceve "Claude requested
# permissions to use mcp__triage__..., but you haven't granted it yet." —
# il permesso è una proprietà dell'intera sessione, non del singolo
# subagente. Ma mettere i tool azione in allowed_tools del coordinator
# (come sembrerebbe naturale) li APRE anche al coordinator stesso, che può
# chiamarli direttamente bypassando la delega (verificato: succede
# davvero, nonostante il system prompt lo vieti esplicitamente — vedi
# CONCETTI.md). La soluzione è un callback `can_use_tool`, che riceve un
# `ToolPermissionContext` con `agent_id`: valorizzato quando la chiamata
# avviene DENTRO un subagente, `None` quando arriva dal coordinator
# stesso. Un tool azione viene quindi concesso solo se `agent_id` non è
# `None` — è un controllo, non solo un'istruzione in linguaggio naturale.
async def _can_use_tool(
    tool_name: str, tool_input: dict, context: ToolPermissionContext
) -> PermissionResultAllow | PermissionResultDeny:
    if tool_name == "Agent":
        return PermissionResultAllow()
    if tool_name in QUALIFIED_ACTION_TOOL_NAMES:
        if context.agent_id is not None:
            return PermissionResultAllow()
        return PermissionResultDeny(
            message="Il coordinator deve delegare tramite il tool Agent, non chiamare un tool azione direttamente."
        )
    return PermissionResultAllow()


OPTIONS = ClaudeAgentOptions(
    system_prompt=COORDINATOR_SYSTEM_PROMPT,
    model=MODEL_COORDINATOR,
    tools=[],
    mcp_servers={"triage": TRIAGE_SERVER},
    agents=SUBAGENTS,
    # Nota: "Agent" sì in allowed_tools (garantisce che il coordinator lo
    # veda sempre come disponibile — verificato empiricamente: lasciandolo
    # fuori e delegando anche lui a can_use_tool, con un system prompt più
    # affollato di dettagli il modello a volte "si convince" che il tool
    # Agent non esista nel suo setup, invece di semplicemente provarlo).
    # I nomi dei tool azione invece NON ci sono: essendo "whole tool"
    # entries, autoapproverebbero la chiamata PRIMA che can_use_tool venga
    # anche solo consultato (CanUseToolShadowedWarning dell'SDK), rendendo
    # inutile il controllo sotto.
    allowed_tools=["Agent"],
    can_use_tool=_can_use_tool,
    # Più turni di model_driven_example.py (max_turns=4): qui c'è un
    # round trip in più (il lancio del subagente + la notifica di
    # completamento, CONCETTO 6) prima della chiusura del coordinator.
    max_turns=10,
)

# Stessi 4 ticket di decision_making/, copiati (non importati) per la
# stessa convenzione vista in tutti gli script gemelli di questo repository.
SAMPLE_TICKETS = [
    "I was charged twice for my subscription this month and I'm furious, "
    "I need this fixed right now!",
    "The app crashes every time I try to upload a file, and it's blocking "
    "my whole team from working.",
    "How do I change the email address linked to my account?",
    "Just wanted to say the new dashboard update looks great, nice job!",
]


async def decide(ticket_text: str) -> dict:
    # CONCETTO 6 (CONCETTI.md): un subagente lanciato tramite il tool Agent
    # gira in modo ASINCRONO/in background nel motore dell'Agent SDK — non
    # è una singola chiamata bloccante. Nello stream si vedono, in ordine:
    # 1) il ToolUseBlock "Agent" del coordinator (parent_tool_use_id=None)
    # 2) un UserMessage di conferma "lanciato in background" (non è ancora
    #    il risultato vero)
    # 3) i messaggi del SUBAGENTE stesso (AssistantMessage/UserMessage con
    #    parent_tool_use_id == l'id di quel ToolUseBlock "Agent"), incluso
    #    il suo ToolUseBlock sull'azione scelta
    # 4) un TaskNotificationMessage quando il subagente ha finito
    # 5) il messaggio di chiusura del coordinator (di nuovo
    #    parent_tool_use_id=None)
    # Si lascia che l'async generator si esaurisca da solo, stessa
    # convenzione vista in model_driven_example.py.
    agent_tool_use_id = None
    subagent_name = None
    action_name = None
    reason = None

    async for message in query(prompt=ticket_text, options=OPTIONS):
        log_message(message)
        if type(message).__name__ != "AssistantMessage":
            continue
        parent = getattr(message, "parent_tool_use_id", None)
        for block in message.content:
            if type(block).__name__ != "ToolUseBlock":
                continue
            if block.name == "Agent" and parent is None:
                # Il coordinator sta delegando: `input["subagent_type"]` è
                # la chiave del dict `agents` scelta da Claude.
                agent_tool_use_id = block.id
                subagent_name = block.input.get("subagent_type")
            elif (
                block.name in QUALIFIED_ACTION_TOOL_NAMES
                and agent_tool_use_id is not None
                and parent == agent_tool_use_id
            ):
                # E' il subagente delegato (non il coordinator) a chiamare
                # l'azione: lo identifichiamo dal parent_tool_use_id, non
                # solo dal nome del tool.
                action_name = block.name.removeprefix("mcp__triage__")
                reason = block.input.get("reason", "")

    if subagent_name is None:
        raise RuntimeError("Il coordinator non ha delegato a nessun subagente.")
    if action_name is None:
        raise RuntimeError(f"Il subagente '{subagent_name}' non ha chiamato nessun tool azione.")
    return {"subagent": subagent_name, "action": action_name, "reason": reason}


async def run() -> None:
    for i, ticket in enumerate(SAMPLE_TICKETS, start=1):
        decision = await decide(ticket)
        print(f"\n--- Ticket {i} ---")
        print(f"testo: {ticket!r}")
        print(f"subagente (scelto dal coordinator): {decision['subagent']}")
        print(f"azione (scelta dal subagente): {decision['action']} ({decision['reason']})")


if __name__ == "__main__":
    configure_logging()
    asyncio.run(run())
