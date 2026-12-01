"""Formattazione/logging condivisa dello stream di messaggi restituito da
claude_agent_sdk.query(), riusata da più task di questo repository.

Ogni task può usare questo modulo così com'è (vedi hello-world/main.py)
oppure riusarne solo le funzioni di base e aggiungere logica propria sopra
(vedi stop_reason/lib/sdk_parser.py, che aggiunge la spiegazione di
stop_reason specifica di quel task).

configure_logging() scrive sia a schermo sia su file, in una cartella
logs/ relativa al progetto (task) che lo invoca -- non a questa cartella
shared/. Vedi _project_log_dir().
"""

import logging
import sys
from datetime import datetime
from pathlib import Path

logger = logging.getLogger("agent_sdk_demo")


def _project_log_dir() -> Path:
    """La cartella logs/ deve stare dentro il task che sta girando (es.
    stop_reason/logs/, hello-world/logs/), non dentro shared/. La
    determiniamo dallo script lanciato come __main__: ogni entry point dei
    task (weather_example.py, main.py, ...) vive direttamente nella
    cartella del task, quindi la sua directory *è* il progetto chiamante."""
    main_module = sys.modules.get("__main__")
    main_file = getattr(main_module, "__file__", None)
    project_dir = Path(main_file).resolve().parent if main_file else Path.cwd()
    return project_dir / "logs"


def configure_logging(level: int = logging.INFO) -> None:
    log_dir = _project_log_dir()
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / f"{datetime.now():%Y%m%d_%H%M%S}.log"

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter("%(message)s"))

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(logging.Formatter("%(asctime)s %(message)s"))

    logging.basicConfig(level=level, handlers=[console_handler, file_handler], force=True)
    logger.info("Log salvato in: %s", log_file)


def format_block(block) -> str:
    """Formatta un singolo "content block" del messaggio.

    Un AssistantMessage può contenere testo normale (TextBlock) oppure una
    richiesta di usare un tool (ToolUseBlock). Un UserMessage costruito dal
    motore contiene invece ToolResultBlock: la risposta a quella richiesta.
    """
    block_type = type(block).__name__
    if block_type == "TextBlock":
        return f"  [text] {block.text!r}"
    if block_type == "ToolUseBlock":
        # Claude sta CHIEDENDO di eseguire un tool -- non lo sta eseguendo lui.
        return f"  [tool_use] id={block.id} name={block.name} input={block.input}"
    if block_type == "ToolResultBlock":
        tag = "tool_result(error)" if block.is_error else "tool_result"
        return f"  [{tag}] tool_use_id={block.tool_use_id} content={block.content}"
    if block_type == "ThinkingBlock":
        preview = block.thinking[:80]
        return f"  [thinking] {preview!r}"
    return f"  [{block_type}] {block}"


def log_message(message) -> None:
    """Logga uno dei messaggi "di alto livello" già assemblati dal motore
    dell'Agent SDK: AssistantMessage, UserMessage, ResultMessage,
    SystemMessage."""
    name = type(message).__name__

    # Un messaggio con parent_tool_use_id valorizzato non viene dal turno
    # "principale" della sessione, ma da un subagente delegato tramite il
    # tool built-in Agent (vedi coordinator_agent_basic/): l'attributo lega
    # quel messaggio al ToolUseBlock "Agent" che lo ha generato. Le sessioni
    # senza subagenti (tutti gli altri task) non lo valorizzano mai.
    subagent_of = getattr(message, "parent_tool_use_id", None)
    subagent_tag = f" [subagente di tool_use={subagent_of}]" if subagent_of else ""

    if name == "AssistantMessage":
        logger.info("")
        logger.info("=== AssistantMessage%s ===", subagent_tag)
        for block in message.content:
            logger.info(format_block(block))

    elif name == "UserMessage":
        # E' il motore dell'Agent SDK che costruisce e "appende" questo
        # messaggio (contenente il risultato del tool) alla conversazione,
        # subito dopo aver eseguito il tool richiesto.
        logger.info(">> harness-appended UserMessage (tool results)%s:", subagent_tag)
        content = message.content
        if isinstance(content, str):
            logger.info("  %r", content)
        else:
            for block in content:
                logger.info(format_block(block))

    elif name == "ResultMessage":
        logger.info("")
        logger.info("=== ResultMessage (session summary) ===")
        logger.info("stop_reason=%s", message.stop_reason)
        logger.info("num_turns=%d cost_usd=%.4f", message.num_turns, message.total_cost_usd or 0.0)
        logger.info("result: %s", message.result)

    elif name == "SystemMessage":
        # Solo informazioni di avvio sessione: non serve al nostro scopo
        # didattico, quindi resta a livello debug invece che info.
        logger.debug("SystemMessage(subtype=%s)", message.subtype)

    elif name in ("TaskStartedMessage", "TaskProgressMessage"):
        # Un subagente (creato con ClaudeAgentOptions.agents, vedi
        # coordinator_agent_basic/) viene lanciato dal motore come task
        # asincrono in background: questi messaggi ne segnalano l'avvio e
        # l'avanzamento, separatamente dai messaggi AssistantMessage/
        # UserMessage "annidati" (parent_tool_use_id) che ne mostrano il
        # contenuto vero e proprio.
        logger.info(">> %s: task_id=%s descrizione=%r", name, message.task_id, message.description)

    elif name == "TaskUpdatedMessage":
        logger.info(">> TaskUpdatedMessage: task_id=%s patch=%s", message.task_id, message.patch)

    elif name == "TaskNotificationMessage":
        # Il motore notifica QUI che il subagente ha finito (o e' fallito):
        # e' questo evento, non una singola chiamata bloccante, a far
        # riprendere il coordinator sul risultato del delegate.
        logger.info(
            ">> TaskNotificationMessage: task_id=%s status=%s summary=%r",
            message.task_id, message.status, message.summary,
        )
