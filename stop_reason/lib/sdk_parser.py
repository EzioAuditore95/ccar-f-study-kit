"""Helper di logging per la demo stop_reason con il Claude Agent SDK.

Guida ai concetti: vedi ../CONCETTI.md. I commenti qui sotto sono numerati
(CONCETTO 1, 2, ...) e corrispondono alle sezioni di quel documento.

Formatta lo stream di messaggi/eventi restituito da claude_agent_sdk.query()
in modo da rendere visibili tre cose:

  - lo stop_reason per-turno ("tool_use", poi "end_turn") nel punto in cui
    nasce, cioe' lo stream grezzo sottostante (eventi message_delta). Lo
    stesso valore e' anche nel campo stop_reason di ogni AssistantMessage
    (correzione del 04/11/2026: una versione precedente diceva il contrario)
  - i blocchi tool_use / tool_result man mano che accadono
  - lo UserMessage che il motore "appende" da solo alla conversazione non
    appena un tool ha finito -- a differenza dell'API grezza, questo
    messaggio non lo costruiamo noi

La formattazione di base (AssistantMessage/UserMessage/SystemMessage) è
condivisa con gli altri task tramite ../../shared/message_logger.py; qui
resta solo ciò che è specifico di questa demo: log_stream_event() e la
spiegazione di stop_reason nel ResultMessage finale.
"""

import logging

from shared.message_logger import configure_logging, log_message as _generic_log_message

logger = logging.getLogger("stop_reason_demo")

# CONCETTO 1 (CONCETTI.md): i valori possibili di stop_reason e cosa
# significano. "tool_use" ed "end_turn" sono quelli protagonisti di questa
# demo; gli altri sono qui solo per completezza.
STOP_REASON_EXPLANATIONS = {
    "end_turn": "Claude finished its response naturally.",
    "tool_use": "Claude wants to call a tool; the harness executes it and continues automatically.",
    "max_tokens": "Hit the max_tokens limit before finishing.",
    "stop_sequence": "Hit a custom stop sequence.",
    "pause_turn": "Model paused mid-turn (agentic/server-tool flow) and can be resumed.",
    "refusal": "Claude declined to continue.",
}


def log_stream_event(event: dict) -> None:
    """CONCETTO 4 (CONCETTI.md): qui si legge stop_reason nel punto in cui
    nasce (lo stesso valore arriva anche su AssistantMessage.stop_reason).
    message_start/message_delta/
    message_stop sono gli eventi "grezzi", nello stesso formato dell'API
    Messages pura, che la CLI trasmette sotto al livello di astrazione
    dell'Agent SDK. Il campo che ci interessa vive dentro
    message_delta -> delta -> stop_reason.
    """
    if event.get("type") != "message_delta":
        return
    stop_reason = event.get("delta", {}).get("stop_reason")
    if not stop_reason:
        return
    explanation = STOP_REASON_EXPLANATIONS.get(stop_reason, "Unknown stop reason.")
    logger.info("")
    logger.info("--- raw stream stop_reason=%s -> %s", stop_reason, explanation)


def log_message(message) -> None:
    """Logga uno dei messaggi "di alto livello" gia' assemblati dal motore
    dell'Agent SDK (a differenza di log_stream_event, che legge gli eventi
    grezzi).

    AssistantMessage/UserMessage/SystemMessage riusano la formattazione
    condivisa (shared/message_logger.py::log_message). Solo ResultMessage
    e' gestito qui, per aggiungere la spiegazione di stop_reason specifica
    di questa demo (STOP_REASON_EXPLANATIONS).
    """
    name = type(message).__name__

    if name == "ResultMessage":
        # Un solo ResultMessage per l'intera sessione, alla fine di tutto.
        # message.stop_reason qui e' il riepilogo finale (di solito
        # "end_turn"), diverso dai singoli stop_reason per-turno visti in
        # log_stream_event.
        logger.info("")
        logger.info("=== ResultMessage (session summary) ===")
        explanation = STOP_REASON_EXPLANATIONS.get(message.stop_reason, "Unknown stop reason.")
        logger.info("final stop_reason=%s -> %s", message.stop_reason, explanation)
        logger.info("num_turns=%d cost_usd=%.4f", message.num_turns, message.total_cost_usd or 0.0)
        logger.info("result: %s", message.result)
    else:
        # AssistantMessage / UserMessage / SystemMessage: stessa logica
        # usata da tutti gli altri task (vedi format_block per il dettaglio
        # dei content block).
        _generic_log_message(message)
