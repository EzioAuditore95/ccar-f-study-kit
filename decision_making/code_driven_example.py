"""Dimostra il pattern "routing": Claude CLASSIFICA un messaggio di supporto
clienti (output strutturato, schema JSON), e un albero di decisione
hardcoded (decision_tree.py) — non Claude — decide l'azione da intraprendere.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella. I commenti nel
codice qui sotto sono numerati (CONCETTO 1, 2, ...) e corrispondono alle
sezioni di quel documento.

A differenza di stop_reason/weather_example.py, qui NON c'è alcun ciclo
agentico: Claude viene chiamato una sola volta per ogni ticket, non gli
viene dato nessun tool da eseguire, e la sua unica "uscita" è un oggetto
JSON conforme a uno schema (vedi CONCETTO 3).

Richiede che la CLI di Claude Code sia autenticata: riusa le credenziali
già configurate; non serve ANTHROPIC_API_KEY se sei già loggato.
"""

import asyncio
import sys
from pathlib import Path

# necessario per trovare shared/ nella root del repo, indipendentemente
# dalla cwd da cui viene lanciato lo script
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from claude_agent_sdk import ClaudeAgentOptions, query

from shared.message_logger import configure_logging, log_message

# CONCETTO 5 (CONCETTI.md): decision_tree.py viene IMPORTATO, non duplicato
# come invece succede con i dati di dominio negli altri task di questo
# repository (es. WEATHER_DATA in stop_reason/). L'albero di decisione è il
# concetto stesso da insegnare: la stessa identica funzione deve decidere
# l'azione indipendentemente da come è stata ottenuta la classificazione.
from decision_tree import route

MODEL = "claude-haiku-4-5"

SYSTEM_PROMPT = (
    "You are a support-ticket classifier. Classify the customer message "
    "into category, urgency and sentiment. Do not propose or take any "
    "action yourself: only classify."
)

# CONCETTO 3 (CONCETTI.md): schema JSON dell'output strutturato. Claude non
# può rispondere con nient'altro che un oggetto conforme a questo schema.
CLASSIFICATION_SCHEMA = {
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
    "additionalProperties": False,
}

# CONCETTO 2 (CONCETTI.md): nessun tool nostro, nessun mcp_servers, nessun
# allowed_tools. A differenza di weather_example.py, qui non definiamo né
# eseguiamo alcun tool applicativo: l'unica cosa richiesta a Claude è un
# output strutturato (CONCETTO 8: output_format è il modo in cui l'Agent SDK
# espone questa funzionalità, equivalente a output_config lato API raw).
# Nota pratica: internamente il motore implementa output_format con un tool
# "StructuredOutput" gestito automaticamente (si vede nei log come
# stop_reason=tool_use, num_turns=2) — ma è un dettaglio implementativo del
# harness: noi non lo definiamo, non lo vediamo come tool disponibile, e non
# scriviamo alcun codice per eseguirlo. Per il nostro script è, a tutti gli
# effetti, "una singola chiamata che restituisce dati strutturati".
OPTIONS = ClaudeAgentOptions(
    system_prompt=SYSTEM_PROMPT,
    model=MODEL,
    max_turns=1,  # difensivo: senza tool non c'è nulla su cui iterare
    output_format={"type": "json_schema", "schema": CLASSIFICATION_SCHEMA},
)

# CONCETTO 6 (CONCETTI.md): quattro ticket, uno per ciascun ramo principale
# dell'albero in decision_tree.py.
SAMPLE_TICKETS = [
    "I was charged twice for my subscription this month and I'm furious, "
    "I need this fixed right now!",
    "The app crashes every time I try to upload a file, and it's blocking "
    "my whole team from working.",
    "How do I change the email address linked to my account?",
    "Just wanted to say the new dashboard update looks great, nice job!",
]


async def classify(ticket_text: str) -> dict:
    # CONCETTO 1 (CONCETTI.md): questa è l'UNICA chiamata a Claude per ogni
    # ticket. Non c'è un ciclo che si ripete finché un tool non è stato
    # eseguito: si chiama query() una volta, si legge l'output strutturato,
    # e si passa la mano al codice (route(), sotto in run()).
    classification = None
    # Si lascia che l'async generator si esaurisca da solo (niente "return"
    # anticipato dentro il for): interromperlo a metà mentre il motore sta
    # ancora chiudendo la sessione genera un RuntimeError innocuo ma rumoroso
    # in fase di cleanup.
    async for message in query(prompt=ticket_text, options=OPTIONS):
        log_message(message)
        if type(message).__name__ == "ResultMessage":
            # structured_output e' già un dict pronto: l'SDK ha validato e
            # deserializzato il JSON per noi (vedi CONCETTI.md, sezione 3).
            classification = message.structured_output
    if classification is None:
        raise RuntimeError("Nessun ResultMessage ricevuto dalla sessione.")
    return classification


async def run() -> None:
    for i, ticket in enumerate(SAMPLE_TICKETS, start=1):
        classification = await classify(ticket)
        # CONCETTO 1 (CONCETTI.md): qui, e solo qui, viene decisa l'azione —
        # ed è codice deterministico (decision_tree.route), non Claude.
        decision = route(classification)
        print(f"\n--- Ticket {i} ---")
        print(f"testo: {ticket!r}")
        print(f"classificazione: {classification}")
        print(f"azione: {decision['action']} ({decision['reason']})")


if __name__ == "__main__":
    configure_logging()
    asyncio.run(run())
