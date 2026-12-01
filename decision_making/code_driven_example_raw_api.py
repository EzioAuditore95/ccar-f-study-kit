"""Stessa demo di code_driven_example.py (classificazione + albero di decisione
hardcoded), ma con l'API Anthropic "raw" (pacchetto `anthropic`) invece del
Claude Agent SDK.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella, sezioni 7-10.
I commenti qui sotto sono numerati (CONCETTO 7, ...) e proseguono la
numerazione di code_driven_example.py.

A differenza di stop_reason/weather_example_raw_api.py, qui non c'è alcun
ciclo manuale da scrivere (`for turn in range(...)`): una singola chiamata
a client.messages.create() basta, e non si rimanda mai indietro un
tool_result — si legge l'input del tool forzato e ci si ferma (vedi
CONCETTO 8).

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

# CONCETTO 5 (CONCETTI.md): importato, non duplicato — stessa funzione di
# code_driven_example.py, così la stessa identica decisione vale
# indipendentemente da quale dei due script ha prodotto la classificazione.
from decision_tree import route

MODEL = "claude-haiku-4-5"

# Duplicati volutamente rispetto a code_driven_example.py (non importati):
# stessa convenzione vista in weather_example_raw_api.py per i dati di
# dominio — i due script devono restare indipendenti e confrontabili fianco
# a fianco.
SYSTEM_PROMPT = (
    "You are a support-ticket classifier. Classify the customer message "
    "into category, urgency and sentiment."
)

# CONCETTO 8 (CONCETTI.md): qui, a differenza di code_driven_example.py,
# l'output strutturato passa da un vero e proprio TOOL con schema JSON —
# lo stesso meccanismo di weather_example_raw_api.py — ma senza eseguirlo
# mai davvero: ci serve solo come "contenitore" tipizzato per la
# classificazione.
CLASSIFY_TOOL = {
    "name": "classify_ticket",
    "description": "Record the classification of a customer support ticket.",
    "input_schema": {
        "type": "object",
        "properties": {
            "category": {
                "type": "string",
                "enum": ["billing", "technical", "account", "general"],
            },
            "urgency": {
                "type": "string",
                "enum": ["low", "medium", "high"],
            },
            "sentiment": {
                "type": "string",
                "enum": ["positive", "neutral", "negative"],
            },
        },
        "required": ["category", "urgency", "sentiment"],
    },
}

SAMPLE_TICKETS = [
    "I was charged twice for my subscription this month and I'm furious, "
    "I need this fixed right now!",
    "The app crashes every time I try to upload a file, and it's blocking "
    "my whole team from working.",
    "How do I change the email address linked to my account?",
    "Just wanted to say the new dashboard update looks great, nice job!",
]


def classify(client: anthropic.Anthropic, ticket_text: str) -> dict:
    # CONCETTO 7 (CONCETTI.md): un'unica chiamata sincrona, nessun ciclo
    # `for turn in range(MAX_TURNS)` come in weather_example_raw_api.py.
    response = client.messages.create(
        model=MODEL,
        max_tokens=256,  # piccolo: l'output atteso e' solo l'input del tool, non testo libero
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": ticket_text}],
        tools=[CLASSIFY_TOOL],
        # CONCETTO 8 (CONCETTI.md): tool_choice FORZATO — non "auto" (Claude
        # potrebbe rispondere solo testo) né "any" (potrebbe scegliere un
        # tool diverso, se ce ne fossero altri): con {"type": "tool", "name":
        # "classify_ticket"} Claude e' obbligato a chiamare esattamente
        # questo tool. E' la garanzia di output strutturato descritta nella
        # guida d'esame (Domain 4, Task Statement 4.3).
        tool_choice={"type": "tool", "name": "classify_ticket"},
    )
    raw_api_logger.log_response(response, turn=1)
    # CONCETTO 8 (CONCETTI.md): a differenza di weather_example_raw_api.py,
    # qui non si rimanda mai indietro un tool_result: il tool non viene
    # "eseguito" davvero, ci interessa solo l'input che Claude ha prodotto.
    tool_use_block = next(block for block in response.content if block.type == "tool_use")
    return tool_use_block.input


def run() -> None:
    client = anthropic.Anthropic()
    for i, ticket in enumerate(SAMPLE_TICKETS, start=1):
        classification = classify(client, ticket)
        # CONCETTO 1 (CONCETTI.md): qui, e solo qui, viene decisa l'azione —
        # ed è codice deterministico (decision_tree.route), non Claude.
        decision = route(classification)
        print(f"\n--- Ticket {i} ---")
        print(f"testo: {ticket!r}")
        print(f"classificazione: {classification}")
        print(f"azione: {decision['action']} ({decision['reason']})")


if __name__ == "__main__":
    raw_api_logger.configure_logging()
    run()
