"""Dimostra il pattern opposto a code_driven_example.py: qui è CLAUDE a
decidere anche l'azione, non solo a classificare. Nessun decision_tree.py
coinvolto.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella, sezioni 11-12 (e
14 per il confronto diretto con code_driven_example.py). I commenti qui
sotto sono numerati (CONCETTO 11, ...) e proseguono la numerazione di
code_driven_example.py / code_driven_example_raw_api.py.

Stesso scenario di code_driven_example.py (smistamento ticket di supporto),
stessi 4 ticket di esempio, ma qui Claude riceve direttamente il testo del
ticket e sceglie DA SOLO, tra più tool applicativi disponibili, quale
azione intraprendere — un vero, piccolo ciclo agentico (tool_use ->
esecuzione -> tool_result), non una singola chiamata a output strutturato.

Richiede che la CLI di Claude Code sia autenticata: riusa le credenziali
già configurate; non serve ANTHROPIC_API_KEY se sei già loggato.
"""

import asyncio
import sys
from pathlib import Path

# necessario per trovare shared/ nella root del repo, indipendentemente
# dalla cwd da cui viene lanciato lo script
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from claude_agent_sdk import ClaudeAgentOptions, create_sdk_mcp_server, query, tool

from shared.message_logger import configure_logging, log_message

MODEL = "claude-haiku-4-5"

# CONCETTO 11 (CONCETTI.md): stesse otto azioni possibili di decision_tree.py
# (stessi nomi, stesse condizioni descritte in linguaggio naturale invece che
# in if/elif), così i risultati restano confrontabili ticket per ticket con
# code_driven_example.py — cambia solo CHI decide, non lo spazio delle
# decisioni.
SYSTEM_PROMPT = (
    "You are a customer-support triage agent. Read the customer message and "
    "decide, yourself, the single best next action by calling exactly ONE of "
    "the available tools — do not call more than one, and do not just reply "
    "with text. Use this guidance, mirroring how a support team would triage:\n"
    "- billing issue, high urgency, negative sentiment -> escalate_to_billing_lead\n"
    "- billing issue, otherwise -> standard_billing_queue\n"
    "- technical issue, high urgency -> escalate_to_engineering\n"
    "- technical issue, otherwise -> standard_support_queue\n"
    "- account issue, low urgency -> self_service_kb_link\n"
    "- account issue, negative sentiment (not low urgency) -> flag_for_retention_team\n"
    "- account issue, otherwise -> standard_support_queue\n"
    "- general message, positive sentiment -> auto_thank_you_reply\n"
    "- general message, otherwise -> standard_queue\n"
    "Always pass a short 'reason' explaining your choice in plain English."
)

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


# CONCETTO 12 (CONCETTI.md): otto tool distinti, uno per azione possibile —
# non un solo tool con un parametro enum "action". La differenza è
# didatticamente importante: qui Claude sceglie DAVVERO quale funzione
# chiamare tra più opzioni disponibili ("Claude reasons about which tool to
# call next based on context", guida d'esame Domain 1/Task 1.1), non sta
# solo riempiendo un campo dentro un unico schema fisso come in
# code_driven_example.py (CONCETTO 3).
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

# Nomi "nudi" (quelli passati a @tool) vs nomi namespaced che Claude usa
# davvero nei ToolUseBlock: l'Agent SDK espone ogni tool MCP come
# mcp__<server>__<tool> (stesso schema visto in weather_example.py,
# CONCETTO 5 di stop_reason/CONCETTI.md) — bisogna confrontare i
# ToolUseBlock con i nomi namespaced, non con quelli "nudi".
ACTION_TOOL_NAMES = [t.name for t in ACTION_TOOLS]
QUALIFIED_ACTION_TOOL_NAMES = {f"mcp__triage__{name}" for name in ACTION_TOOL_NAMES}

TRIAGE_SERVER = create_sdk_mcp_server(name="triage", tools=ACTION_TOOLS)

OPTIONS = ClaudeAgentOptions(
    system_prompt=SYSTEM_PROMPT,
    model=MODEL,
    tools=[],  # niente tool built-in di Claude Code: solo le nostre otto azioni
    mcp_servers={"triage": TRIAGE_SERVER},
    allowed_tools=sorted(QUALIFIED_ACTION_TOOL_NAMES),
    # A differenza di code_driven_example.py (max_turns=1, "nulla su cui
    # iterare"), qui serve spazio per un vero giro tool_use -> tool_result
    # -> risposta finale di chiusura.
    max_turns=4,
)

# Stessi 4 ticket di code_driven_example.py, copiati (non importati) per tenere
# gli script indipendenti e confrontabili fianco a fianco — stessa
# convenzione dei dati di dominio duplicati vista in weather_example*.py.
SAMPLE_TICKETS = [
    "I was charged twice for my subscription this month and I'm furious, "
    "I need this fixed right now!",
    "The app crashes every time I try to upload a file, and it's blocking "
    "my whole team from working.",
    "How do I change the email address linked to my account?",
    "Just wanted to say the new dashboard update looks great, nice job!",
]


async def decide(ticket_text: str) -> dict:
    # CONCETTO 11 (CONCETTI.md): qui, a differenza di code_driven_example.py,
    # NON c'è alcuno schema di output strutturato: Claude legge il testo grezzo
    # del ticket e reagisce chiamando uno dei tool azione — la decisione è
    # presa DAL modello, in un vero ciclo agentico (per quanto breve).
    action_name = None
    reason = None
    async for message in query(prompt=ticket_text, options=OPTIONS):
        log_message(message)
        if type(message).__name__ == "AssistantMessage":
            for block in message.content:
                if type(block).__name__ == "ToolUseBlock" and block.name in QUALIFIED_ACTION_TOOL_NAMES:
                    action_name = block.name.removeprefix("mcp__triage__")
                    reason = block.input.get("reason", "")
    if action_name is None:
        raise RuntimeError("Claude non ha chiamato nessun tool azione.")
    return {"action": action_name, "reason": reason}


async def run() -> None:
    for i, ticket in enumerate(SAMPLE_TICKETS, start=1):
        decision = await decide(ticket)
        print(f"\n--- Ticket {i} ---")
        print(f"testo: {ticket!r}")
        print(f"azione (scelta da Claude): {decision['action']} ({decision['reason']})")


if __name__ == "__main__":
    configure_logging()
    asyncio.run(run())
