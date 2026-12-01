"""Stessa demo di model_driven_example.py (Claude sceglie l'azione tra più
tool, non solo classifica), ma con l'API Anthropic "raw" (pacchetto
`anthropic`) invece del Claude Agent SDK.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella, sezione 13 (e 14
per il confronto diretto con code_driven_example_raw_api.py). I commenti qui
sotto sono numerati (CONCETTO 13, ...) e proseguono la numerazione degli
altri script di questo task.

A differenza di code_driven_example_raw_api.py (una sola chiamata, tool_choice
FORZATO su un unico tool "contenitore"), qui serve un vero ciclo agentico
manuale — come in stop_reason/weather_example_raw_api.py — perché il tool
scelto da Claude va davvero eseguito e il suo risultato rimandato indietro.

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

MODEL = "claude-haiku-4-5"
MAX_TURNS = 4  # un giro tool_use -> tool_result -> risposta finale basta quasi sempre

# Duplicato volutamente rispetto a model_driven_example.py (non importato):
# stessa convenzione dei dati/config di dominio vista negli altri script
# gemelli di questo repository.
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

# CONCETTO 13 (CONCETTI.md): otto tool distinti nello schema grezzo passato a
# client.messages.create(tools=...) — stessa scelta "un tool per azione"
# vista lato SDK (CONCETTO 12), non un unico tool con parametro enum.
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

TOOLS = [
    {"name": name, "description": description, "input_schema": REASON_SCHEMA}
    for name, description in ACTION_DESCRIPTIONS.items()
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
    """Esegue davvero l'azione scelta da Claude (qui: solo una conferma
    testuale; in un sistema reale sarebbe qui che parte la mail, il ticket
    Jira, ecc. — stesso ruolo di execute_get_weather in
    weather_example_raw_api.py)."""
    reason = tool_input.get("reason", "")
    return f"Action '{tool_name}' recorded. Reason: {reason}"


def decide(client: anthropic.Anthropic, ticket_text: str) -> dict:
    messages = [{"role": "user", "content": ticket_text}]
    action_name = None
    reason = None

    # CONCETTO 13 (CONCETTI.md): ciclo manuale come in
    # weather_example_raw_api.py — a differenza di
    # code_driven_example_raw_api.py, qui il tool scelto va davvero eseguito.
    for turn in range(1, MAX_TURNS + 1):
        response = client.messages.create(
            model=MODEL,
            max_tokens=512,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            # CONCETTO 13 (CONCETTI.md): tool_choice "auto" ESPLICITO — non
            # forzato su un nome specifico come in
            # code_driven_example_raw_api.py ({"type": "tool", "name":
            # "classify_ticket"}). Claude è libero
            # di scegliere QUALE degli otto tool chiamare in base al
            # contenuto del ticket: è qui che si vede, nell'API raw, la
            # differenza tra "output strutturato forzato" e "model-driven
            # decision-making" (guida d'esame, Domain 1/Task 1.1).
            tool_choice={"type": "auto"},
            messages=messages,
        )
        raw_api_logger.log_response(response, turn)

        tool_use_block = next(
            (block for block in response.content if block.type == "tool_use"), None
        )
        if tool_use_block is None:
            # Con tool_choice="auto" Claude potrebbe, in teoria, rispondere
            # solo con testo: qui lo trattiamo come un errore di guida,
            # perché il system prompt richiede esplicitamente una tool call.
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
            # CONCETTO 13 (CONCETTI.md): e' QUESTO controllo su stop_reason
            # (insieme al break sopra su tool_use_block is None), non
            # MAX_TURNS, il meccanismo primario che chiude il loop. MAX_TURNS
            # resta solo un tetto di sicurezza per il caso patologico —
            # coerente con l'anti-pattern "arbitrary iteration caps as the
            # primary stopping mechanism" della guida d'esame (Domain 1,
            # Task 1.1). Un solo giro basta: abbiamo già l'azione scelta da
            # Claude.
            break

    if action_name is None:
        # Se si arriva qui e' perche' MAX_TURNS e' stato esaurito (o Claude
        # ha risposto solo testo) senza mai ottenere una tool call valida:
        # il backstop e' scattato, ed e' segnalato in modo esplicito (un
        # errore), non ignorato in silenzio.
        raise RuntimeError("Claude non ha chiamato nessun tool azione.")
    return {"action": action_name, "reason": reason}


def run() -> None:
    client = anthropic.Anthropic()
    for i, ticket in enumerate(SAMPLE_TICKETS, start=1):
        decision = decide(client, ticket)
        print(f"\n--- Ticket {i} ---")
        print(f"testo: {ticket!r}")
        print(f"azione (scelta da Claude): {decision['action']} ({decision['reason']})")


if __name__ == "__main__":
    raw_api_logger.configure_logging()
    run()
