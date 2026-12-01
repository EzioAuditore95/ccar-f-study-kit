"""Stesso obiettivo di main.py (trovare e correggere un bug in uno script
Ruby), ma con l'API Anthropic "raw" invece del Claude Agent SDK: qui non
esiste nessun tool built-in ne' nessun harness/permission model. Tool,
ciclo agentico e confinamento dei path vanno scritti tutti a mano.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella, sezioni 6-9.
I commenti qui sotto sono numerati (CONCETTO 6, ...) e proseguono la
numerazione di main.py.

Richiede ANTHROPIC_API_KEY nell'ambiente (vedi stop_reason/CONCETTI.md,
sezione 10, per il perche').

Nota: main.py di questo task modifica DAVVERO hello_world.rb, che a forza
di run precedenti e' gia' corretto (nessun bug rimasto). Per restare
ripetibile e indipendente da quello stato, questo script non tocca
hello_world.rb: genera un proprio target, hello_world_target.rb, riscritto
da zero ad ogni esecuzione con lo stesso bug deterministico (vedi
write_buggy_target() e CONCETTO 7).
"""

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import anthropic

from shared import raw_api_logger

MODEL = "claude-haiku-4-5"
MAX_TURNS = 10
TASK_DIR = Path(__file__).resolve().parent
TARGET_FILE = TASK_DIR / "hello_world_target.rb"

SYSTEM_PROMPT = (
    "You are a coding assistant. Use the available tools to find and fix "
    "the bug in hello_world_target.rb, then verify the fix actually works "
    "by running the file."
)
USER_PROMPT = "Find and fix the bug in hello_world_target.rb"


def write_buggy_target() -> None:
    """CONCETTO 7 (CONCETTI.md): rigenera il file bersaglio con lo stesso
    bug deterministico ad ogni run, cosi' la demo resta ripetibile senza
    dipendere dallo stato (gia' corretto) di hello_world.rb."""
    TARGET_FILE.write_text('put "hello world"\n')


# CONCETTO 9 (CONCETTI.md): nessun harness qui sotto protegge l'esecuzione.
# _resolve_safe_path e' l'UNICA cosa che impedisce ai tool di uscire dalla
# cartella del task: nell'Agent SDK questo confinamento e' un affare del
# motore (allowed_tools + il suo permission model); qui, se non lo scriviamo
# noi, semplicemente non esiste.
def _resolve_safe_path(path_str: str) -> Path:
    resolved = (TASK_DIR / path_str).resolve()
    if resolved != TASK_DIR and TASK_DIR not in resolved.parents:
        raise ValueError(f"Access denied: '{path_str}' is outside the task directory")
    return resolved


def execute_read_file(tool_input: dict) -> str:
    path = _resolve_safe_path(tool_input["file_path"])
    return path.read_text()


def execute_edit_file(tool_input: dict) -> str:
    path = _resolve_safe_path(tool_input["file_path"])
    old_string = tool_input["old_string"]
    new_string = tool_input["new_string"]
    content = path.read_text()
    count = content.count(old_string)
    if count != 1:
        raise ValueError(
            f"old_string must appear exactly once in {path.name}, found {count} occurrence(s)"
        )
    path.write_text(content.replace(old_string, new_string, 1))
    return f"Replaced 1 occurrence in {path.name}"


def execute_run_bash(tool_input: dict) -> str:
    # CONCETTO 9 (CONCETTI.md): shell=True dentro cwd=TASK_DIR e basta -
    # nessun sandbox oltre a questo. E' deliberato: mostra cosa manca di
    # default quando non c'e' un harness a farlo per noi.
    result = subprocess.run(
        tool_input["command"],
        shell=True,
        cwd=TASK_DIR,
        capture_output=True,
        text=True,
        timeout=15,
    )
    return f"exit_code={result.returncode}\nstdout:\n{result.stdout}\nstderr:\n{result.stderr}"


# CONCETTO 6 (CONCETTI.md): tre schemi JSON grezzi al posto dei tool
# built-in Read/Edit/Bash che l'Agent SDK offre gia' pronti in main.py.
TOOLS = [
    {
        "name": "read_file",
        "description": "Read a text file's contents.",
        "input_schema": {
            "type": "object",
            "properties": {"file_path": {"type": "string"}},
            "required": ["file_path"],
        },
    },
    {
        "name": "edit_file",
        "description": "Replace an exact, unique string occurrence in a file.",
        "input_schema": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string"},
                "old_string": {"type": "string"},
                "new_string": {"type": "string"},
            },
            "required": ["file_path", "old_string", "new_string"],
        },
    },
    {
        "name": "run_bash",
        "description": "Run a shell command inside the task directory.",
        "input_schema": {
            "type": "object",
            "properties": {"command": {"type": "string"}},
            "required": ["command"],
        },
    },
]

DISPATCH = {
    "read_file": execute_read_file,
    "edit_file": execute_edit_file,
    "run_bash": execute_run_bash,
}


def execute_tool(name: str, tool_input: dict) -> tuple[str, bool]:
    try:
        return DISPATCH[name](tool_input), False
    except Exception as exc:  # noqa: BLE001 - un tool fallito diventa un tool_result d'errore, non un crash
        return str(exc), True


def run(user_prompt: str) -> str:
    client = anthropic.Anthropic()
    messages = [{"role": "user", "content": user_prompt}]
    final_text = ""

    # CONCETTO 8 (CONCETTI.md): stesso schema di ciclo manuale visto in
    # stop_reason/weather_example_raw_api.py, qui applicato a un task di
    # debugging/editing invece che a un tool "dati".
    for turn in range(1, MAX_TURNS + 1):
        response = client.messages.create(
            model=MODEL,
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )
        raw_api_logger.log_response(response, turn)

        if response.stop_reason != "tool_use":
            final_text = "".join(block.text for block in response.content if block.type == "text")
            break

        messages.append({"role": "assistant", "content": response.content})

        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            content, is_error = execute_tool(block.name, block.input)
            result = {"type": "tool_result", "tool_use_id": block.id, "content": content}
            if is_error:
                result["is_error"] = True
            tool_results.append(result)

        messages.append({"role": "user", "content": tool_results})
        raw_api_logger.log_tool_results(tool_results)
    else:
        raw_api_logger.logger.warning("Reached MAX_TURNS=%d without stop_reason=end_turn", MAX_TURNS)

    raw_api_logger.log_final(final_text, turn)
    return final_text


if __name__ == "__main__":
    raw_api_logger.configure_logging()
    write_buggy_target()
    run(USER_PROMPT)
