"""Formattazione/logging condivisa per gli script che usano l'API Anthropic
"raw" (pacchetto `anthropic`, ciclo agentico scritto a mano), riusata dagli
script gemelli di più task (vedi stop_reason/weather_example_raw_api.py e
hello-world/main_raw_api.py).

Speculare a shared/message_logger.py, che invece formatta i messaggi del
Claude Agent SDK. Le due formattazioni sono diverse perché le due API
restituiscono oggetti diversi: qui `response.content` è una lista di blocchi
con un attributo `.type` che e' una STRINGA (es. "text", "tool_use"), mentre
l'SDK usa istanze di classi con nomi come TextBlock/ToolUseBlock.

configure_logging() non e' duplicata qui: e' gia' generica (si limita a
impostare handler su file + console) e viene semplicemente riesportata.
"""

import logging

from shared.message_logger import configure_logging  # noqa: F401 (re-esportata)

logger = logging.getLogger("raw_api_demo")

# Stessi valori/spiegazioni di stop_reason/lib/sdk_parser.py::STOP_REASON_EXPLANATIONS,
# ma qui e' la versione "raw API", riusata da entrambi gli script gemelli
# (a differenza della sua controparte SDK, che resta specifica a stop_reason/).
STOP_REASON_EXPLANATIONS = {
    "end_turn": "Claude finished its response naturally.",
    "tool_use": "Claude wants to call a tool; OUR code must execute it and continue.",
    "max_tokens": "Hit the max_tokens limit before finishing.",
    "stop_sequence": "Hit a custom stop sequence.",
    "pause_turn": "Model paused mid-turn (agentic/server-tool flow) and can be resumed.",
    "refusal": "Claude declined to continue.",
}


def _format_block(block) -> str:
    """Formatta un blocco di response.content. A differenza di
    shared/message_logger.py::format_block, qui il tipo si legge da
    `block.type` (stringa), non da `type(block).__name__` (nome di classe)."""
    if block.type == "text":
        return f"  [text] {block.text!r}"
    if block.type == "tool_use":
        return f"  [tool_use] id={block.id} name={block.name} input={block.input}"
    if block.type == "thinking":
        preview = block.thinking[:80]
        return f"  [thinking] {preview!r}"
    return f"  [{block.type}] {block}"


def log_response(response, turn: int) -> None:
    """Logga una risposta grezza di client.messages.create().

    Qui `response.stop_reason` e' un attributo della risposta, ad ogni turno,
    ed e' il nostro ciclo a usarlo per decidere se continuare. Nell'Agent SDK
    lo stesso valore arriva su ogni AssistantMessage, ma a usarlo e' il motore.
    """
    logger.info("")
    logger.info("=== API response (turn %d) ===", turn)
    stop_reason = response.stop_reason
    explanation = STOP_REASON_EXPLANATIONS.get(stop_reason, "Unknown stop reason.")
    logger.info("stop_reason=%s -> %s", stop_reason, explanation)
    for block in response.content:
        logger.info(_format_block(block))
    if response.usage:
        logger.info(
            "usage: input_tokens=%d output_tokens=%d",
            response.usage.input_tokens,
            response.usage.output_tokens,
        )


def log_tool_results(tool_results: list) -> None:
    """Logga il messaggio "tool_result" che il NOSTRO codice costruisce e
    appende a mano a `messages`. Contrasto diretto col ramo UserMessage di
    shared/message_logger.py::log_message, che invece e' il motore
    dell'Agent SDK a costruire e appendere automaticamente."""
    logger.info(">> manually appended user message (tool results):")
    for result in tool_results:
        tag = "tool_result(error)" if result.get("is_error") else "tool_result"
        logger.info(
            "  [%s] tool_use_id=%s content=%r",
            tag,
            result["tool_use_id"],
            result["content"],
        )


def log_final(final_text: str, num_turns: int) -> None:
    """Riepilogo finale minimale. A differenza del ResultMessage dell'Agent
    SDK, l'API raw non calcola un costo in $: solo i conteggi token per
    risposta (vedi log_response), da sommare a mano se serve."""
    logger.info("")
    logger.info("=== Done (num_turns=%d) ===", num_turns)
    logger.info("result: %s", final_text)
