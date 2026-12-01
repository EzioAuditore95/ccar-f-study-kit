"""Raffinamento iterativo, verificato dal vivo con l'Agent SDK.

Guida ai concetti: vedi CONCETTI.md, sezione 10. I commenti CONCETTO 10x
corrispondono alle sottosezioni.

Tre esperimenti, ciascuno con una misura deterministica:
    python refinement.py io         # 10a: prosa contro esempi di input/output
    python refinement.py tdd        # 10b: test scritti prima, fallimenti rimandati a Claude
    python refinement.py interview  # 10c: Claude fa le domande prima di progettare
    python refinement.py            # tutti e tre

Tutto gira su copie temporanee e con setting_sources=[]: nessun CLAUDE.md
influenza il risultato. Richiede che la CLI di Claude Code sia autenticata.
Niente gemello _raw_api, come per il resto del task (vedi CONCETTI.md).
"""

import asyncio
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient, query

from shared.message_logger import configure_logging, logger

MODEL = "claude-haiku-4-5"
KIT = Path(__file__).resolve().parent / "refinement_kit"


def options(**overrides) -> ClaudeAgentOptions:
    base = dict(model=MODEL, setting_sources=[], tools=[], allowed_tools=[], max_turns=4,
                strict_mcp_config=True, mcp_servers={})
    base.update(overrides)
    return ClaudeAgentOptions(**base)


async def ask(client: ClaudeSDKClient, prompt: str) -> tuple[str, list[str]]:
    await client.query(prompt)
    text, tools = "", []
    async for message in client.receive_response():
        name = type(message).__name__
        if name == "AssistantMessage":
            tools += [b.name for b in message.content if type(b).__name__ == "ToolUseBlock"]
        elif name == "ResultMessage":
            text = message.result or ""
    return text, tools


# ---------------------------------------------------------------- 10a. esempi di I/O
LOG_LINES = """job=backup duration=1.5
job=sync duration=1500
job=index duration=2m
job=mail duration=90s
job=report duration=
job=thumbs duration=0.25"""
# Due convenzioni. Nella prima i numeri senza unità sotto 100 sono secondi e
# gli altri millisecondi: un'euristica che il modello indovina da solo. Nella
# seconda (sistema batch "legacy") i numeri senza unità sono SEMPRE secondi:
# una convenzione del team che dalla prosa non si ricava.
CONVENTIONS = {
    "indovinabile": {
        "expected": {"backup": 1500, "sync": 1500, "index": 120_000, "mail": 90_000, "report": None, "thumbs": 250},
        "examples": """Examples:
job=a duration=3      -> {"job": "a", "duration_ms": 3000}
job=b duration=850    -> {"job": "b", "duration_ms": 850}
job=c duration=1m     -> {"job": "c", "duration_ms": 60000}
job=d duration=       -> {"job": "d", "duration_ms": null}""",
    },
    "del team": {
        "expected": {"backup": 1500, "sync": 1_500_000, "index": 120_000, "mail": 90_000, "report": None, "thumbs": 250},
        "examples": """Examples:
job=a duration=3      -> {"job": "a", "duration_ms": 3000}
job=b duration=850    -> {"job": "b", "duration_ms": 850000}
job=c duration=1m     -> {"job": "c", "duration_ms": 60000}
job=d duration=       -> {"job": "d", "duration_ms": null}""",
    },
}

PROSE = ("Convert each log line into a record with the job name and the duration in milliseconds. "
         "Durations are written in different ways in these logs, and plain numbers follow the convention of our "
         "legacy batch system: normalize all of them to milliseconds, as an integer, or null when the duration is missing.")
# CONCETTO 10a (CONCETTI.md): gli esempi sono DIVERSI dalle righe vere e
# mostrano la trasformazione invece di descriverla.
RECORDS_SCHEMA = {"type": "object", "required": ["records"], "properties": {"records": {"type": "array", "items": {
    "type": "object", "required": ["job", "duration_ms"],
    "properties": {"job": {"type": "string"}, "duration_ms": {"type": ["integer", "null"]}}}}}}


async def convert(prompt: str) -> dict:
    opts = options(output_format={"type": "json_schema", "schema": RECORDS_SCHEMA})
    async for message in query(prompt=prompt, options=opts):
        if type(message).__name__ == "ResultMessage":
            records = (message.structured_output or {}).get("records", [])
            return {r["job"]: r["duration_ms"] for r in records}
    return {}


async def experiment_io(runs: int = 3) -> None:
    logger.info("\n### 10a. Prosa contro esempi di input/output (%d esecuzioni per variante)", runs)
    for convention, spec in CONVENTIONS.items():
        expected = spec["expected"]
        for label, prompt in (("solo prosa", f"{PROSE}\n\n{LOG_LINES}"),
                              ("prosa + 4 esempi", f"{PROSE}\n\n{spec['examples']}\n\n{LOG_LINES}")):
            scores = []
            for _ in range(runs):
                got = await convert(prompt)
                wrong = {job: got.get(job) for job, ms in expected.items() if got.get(job, "missing") != ms}
                scores.append(len(expected) - len(wrong))
                logger.info("  convenzione %-12s %-18s %d/%d corretti, sbagliati: %s", convention, label, scores[-1], len(expected), wrong or "nessuno")
            logger.info("  convenzione %-12s %-18s totale %d/%d", convention, label, sum(scores), runs * len(expected))


# ---------------------------------------------------------------- 10b. TDD
def run_tests(work: Path, suite: Path | None = None) -> tuple[str, int]:
    """Lancia la suite. Con `suite` diversa da `work`, la suite vive fuori
    dalla cartella di Claude: gli si copia accanto solo durations.py."""
    if suite is not None:
        shutil.copy(work / "durations.py", suite / "durations.py")
    out = subprocess.run([sys.executable, "test_durations.py"], cwd=suite or work, capture_output=True, text=True, timeout=60)
    report = (out.stdout + out.stderr).strip()
    passed = int(report.splitlines()[-1].split("/")[0]) if report and "passed" in report.splitlines()[-1] else 0
    return report, passed


TDD_VARIANTS = {
    # A: la suite è nella cartella di Claude, che la legge prima di scrivere.
    "suite leggibile": ("Implement to_ms in durations.py. The contract is defined by test_durations.py: read it first. "
                        "You cannot run the tests; I will run them and send you the results."),
    # B: la suite resta fuori (una CI che Claude non vede). Claude parte da una
    # descrizione in prosa e impara il resto dai fallimenti che gli rimandiamo.
    "suite nascosta": ("Implement to_ms in durations.py: it converts a duration from our logs (like '90s' or '2m') "
                       "into integer milliseconds, or None when missing. The tests run in CI, where you cannot see them: "
                       "I will send you the failures."),
}


async def experiment_tdd(max_rounds: int = 4) -> None:
    logger.info("\n### 10b. Iterazione guidata dai test")
    for variant, first_prompt in TDD_VARIANTS.items():
        with tempfile.TemporaryDirectory() as tmp:
            work, suite = Path(tmp) / "kit", Path(tmp) / "ci"
            shutil.copytree(KIT, work)
            hidden = variant == "suite nascosta"
            if hidden:
                suite.mkdir()
                shutil.move(work / "test_durations.py", suite / "test_durations.py")
            # CONCETTO 10b (CONCETTI.md): Claude può leggere e modificare i
            # file, ma non eseguire comandi. I test li lanciamo NOI, e gli
            # rimandiamo i fallimenti: "scrivi i test, condividi i fallimenti".
            tools = ["Read", "Edit", "Write"]
            opts = options(cwd=str(work), tools=tools, allowed_tools=tools, max_turns=12)
            async with ClaudeSDKClient(options=opts) as client:
                prompt = first_prompt
                for round_no in range(1, max_rounds + 1):
                    _, used = await ask(client, prompt)
                    report, _ = run_tests(work, suite if hidden else None)
                    logger.info("  %-15s giro %d: tool=%s -> %s", variant, round_no, used, report.splitlines()[-1] if report else "nessun output")
                    if "FAIL" not in report and "ERROR" not in report:
                        break
                    failing = [line for line in report.splitlines() if line.startswith(("FAIL", "ERROR"))]
                    logger.info("    fallimenti rimandati (%d): %s", len(failing), failing)
                    prompt = f"Test results:\n{report}\n\nFix durations.py so that the failing tests pass, without breaking the others."


# ---------------------------------------------------------------- 10c. interview pattern
TASK = "I need to add a cache in front of the pricing service of our online shop."
ANSWERS = ("1. Prices change at most twice a day, from an admin panel.\n"
           "2. Showing a price that is up to 60 seconds old is acceptable; older is not.\n"
           "3. If the pricing service is down, serve the last known price and log a warning.\n"
           "4. About 200 requests per second, 5,000 products.")
TOPICS = {
    "invalidazione": ("invalidat", "purge", "evict", "bust"),
    "freschezza/TTL": ("stale", "ttl", "expir", "fresh", "how old", "how long"),
    "guasto del servizio": ("down", "unavailable", "outage", "fail", "fallback", "error"),
}
DESIGN_CHECKS = {
    "invalida all'aggiornamento dall'admin": lambda t: "invalidat" in t and ("admin" in t or "update" in t),
    "TTL di 60 secondi": lambda t: "60" in t and ("ttl" in t or "second" in t),
    "prezzo noto se il servizio è giù": lambda t: ("last known" in t or "stale" in t or "fallback" in t) and ("down" in t or "unavailable" in t or "fail" in t),
}


async def experiment_interview() -> None:
    logger.info("\n### 10c. Interview pattern")
    async with ClaudeSDKClient(options=options()) as client:
        # CONCETTO 10c (CONCETTI.md): prima le domande, poi il progetto.
        questions, _ = await ask(client, f"{TASK} Before proposing any design, interview me: ask the questions you need "
                                         "to design it well, as a numbered list, and stop there.")
        design, _ = await ask(client, f"My answers:\n{ANSWERS}\n\nNow propose the design in at most 8 lines.")
    async with ClaudeSDKClient(options=options()) as client:
        direct, _ = await ask(client, f"{TASK} Propose the design in at most 8 lines.")
    asked = sum(1 for line in questions.splitlines() if line.strip()[:3].rstrip(".").isdigit() or line.strip().endswith("?"))
    covered = [topic for topic, words in TOPICS.items() if any(w in questions.lower() for w in words)]
    logger.info("  domande fatte: %d, temi toccati: %s", asked, covered)
    logger.info("  domande:\n%s", questions)
    for label, text in (("progetto dopo l'intervista", design), ("progetto diretto", direct)):
        passed = [name for name, check in DESIGN_CHECKS.items() if check(text.lower())]
        logger.info("  %-27s requisiti rispettati %d/%d: %s", label, len(passed), len(DESIGN_CHECKS), passed)
        logger.info("    %s", text.replace("\n", " ")[:700])


EXPERIMENTS = {"io": experiment_io, "tdd": experiment_tdd, "interview": experiment_interview}


async def main(names: list[str]) -> None:
    for name in names:
        await EXPERIMENTS[name]()


if __name__ == "__main__":
    configure_logging()
    selected = sys.argv[1:] or list(EXPERIMENTS)
    unknown = [n for n in selected if n not in EXPERIMENTS]
    if unknown:
        sys.exit(f"Esperimenti sconosciuti: {unknown}. Disponibili: {list(EXPERIMENTS)}")
    asyncio.run(main(selected))
