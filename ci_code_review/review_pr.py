"""Review automatica di una pull request con Claude Code in modalità CI.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella. I commenti qui
sotto sono numerati (CONCETTO 1, 2, ...) e corrispondono alle sezioni di
quel documento.

Lancia la CLI `claude` esattamente come farebbe una pipeline CI:
non interattiva (`-p`), output JSON validato da uno schema
(`--output-format json --json-schema`), configurazione letta solo dal
progetto (`--setting-sources project`). Tre esperimenti sulla stessa PR
(sample_pr/, con problemi piantati apposta):

    python review_pr.py baseline   # una passata, prompt vago, nessun criterio
    python review_pr.py multipass  # passate per file + passata d'integrazione, criteri espliciti
    python review_pr.py rerun      # nuovo commit: riporta solo problemi nuovi o ancora aperti
    python review_pr.py            # tutti e tre, in sequenza

Niente gemello _raw_api: l'oggetto del task è Claude Code usato in CI (i
flag della CLI, CLAUDE.md come contesto), che l'API grezza non ha. I
principi di architettura della review (sezioni 4-5) valgono anche con
l'API grezza, e sono scritti qui come codice Python ordinario.

Richiede la CLI `claude` autenticata (in CI: ANTHROPIC_API_KEY come
segreto della pipeline).
"""

import asyncio
import json
import shutil
import sys
import tempfile
import time
from pathlib import Path

from scoring import GROUND_TRUTH_COMMIT_1, GROUND_TRUTH_COMMIT_2, score

HERE = Path(__file__).resolve().parent
SAMPLE_PR = HERE / "sample_pr"
MODEL = "claude-haiku-4-5"
PR_FILES = ["stock/inventory.py", "stock/reservations.py", "stock/pricing.py", "stock/report.py"]

# CONCETTO 2 (CONCETTI.md): lo schema dei finding. Con --json-schema la CLI
# garantisce un JSON valido: la pipeline lo trasforma in commenti inline
# senza parsare prosa. `prior_id` serve solo al rerun (CONCETTO 5).
FINDINGS_SCHEMA = {
    "type": "object",
    "properties": {
        "findings": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "file": {"type": "string", "description": "Path relative to the repository root, e.g. stock/pricing.py"},
                    "line": {"type": "integer"},
                    "category": {"type": "string", "enum": ["security", "correctness", "money", "misleading-comment", "other"]},
                    "severity": {"type": "string", "enum": ["critical", "major", "minor"]},
                    "message": {"type": "string"},
                    "prior_id": {"type": ["string", "null"], "description": "Id of a previously reported finding this one repeats, or null if new."},
                },
                "required": ["file", "line", "category", "severity", "message", "prior_id"],
            },
        }
    },
    "required": ["findings"],
}

# Secondo commit della PR: il float viene corretto, e compare un path
# costruito con un nome passato dall'esterno. Applicato a una copia.
COMMIT_2_CHANGES = {
    "stock/pricing.py": '''"""Calcolo dei prezzi delle righe d'ordine."""

from decimal import Decimal


def line_total(unit_price: str, qty: int) -> Decimal:
    """Total price of an order line."""
    return Decimal(unit_price) * qty


# Applies a 10% discount for loyalty customers.
def loyalty_discount(total):
    return total * Decimal("0.85")
''',
    "stock/report.py": '''"""Report giornaliero del magazzino."""


def daily_report(conn, report_name: str):
    """Write the daily stock report to reports/<report_name> (name comes from the HTTP query string)."""
    x = conn.execute("SELECT sku, qty FROM stock ORDER BY sku").fetchall()
    with open("reports/" + report_name, "w") as out:
        for r in x:
            out.write(f"{r[0]}: {r[1]}\\n")
    return len(x)
''',
}


# ---------------------------------------------------------------- CLI
async def claude_p(prompt: str, cwd: Path, tools: list[str]) -> dict:
    """Una chiamata `claude -p` come in CI. Restituisce l'oggetto JSON finale.

    CONCETTO 1 (CONCETTI.md): `-p` rende la CLI non interattiva: esegue,
    stampa su stdout ed esce. Senza, in una pipeline il job resta appeso in
    attesa di input.
    """
    args = [
        "claude", "-p", prompt,
        "--output-format", "json",
        "--json-schema", json.dumps(FINDINGS_SCHEMA),
        "--model", MODEL,
        # CONCETTO 3 (CONCETTI.md): in CI la configurazione arriva solo dal
        # repository (CLAUDE.md di progetto), non dalla home di chi ha
        # scritto la pipeline. Qui lo rendiamo esplicito.
        "--setting-sources", "project",
        "--tools", ",".join(tools),
        "--allowedTools", *tools,
        "--no-session-persistence",
    ]
    proc = await asyncio.create_subprocess_exec(*args, cwd=cwd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    stdout, stderr = await proc.communicate()
    if proc.returncode != 0:
        raise RuntimeError(f"claude -p fallita ({proc.returncode}): {stderr.decode()[:500]}")
    result = json.loads(stdout)
    if result.get("is_error") or "structured_output" not in result:
        raise RuntimeError(f"Nessun output strutturato: {result.get('subtype')} {str(result.get('result'))[:300]}")
    return result


def findings_of(result: dict) -> list[dict]:
    return result["structured_output"]["findings"]


# ---------------------------------------------------------------- architetture
async def baseline_review(repo: Path) -> tuple[list[dict], float]:
    """Una sola passata su tutti i file, con un'istruzione generica.

    CONCETTO 4 (CONCETTI.md): è l'architettura della sample question 12
    della guida. Il CLAUDE.md con i criteri viene tolto dalla copia: questa
    variante rappresenta la pipeline "prima", senza criteri espliciti.
    """
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "repo"
        shutil.copytree(repo, copy)
        (copy / "CLAUDE.md").unlink()
        prompt = (
            "You are reviewing a pull request that modifies these files: " + ", ".join(PR_FILES) + ". "
            "Review all of them for issues. Be conservative and only report high-confidence findings. "
            "Set prior_id to null."
        )
        result = await claude_p(prompt, copy, ["Read", "Glob"])
    return findings_of(result), result["total_cost_usd"]


LOCAL_PASS_PROMPT = (
    "Review ONLY the file {file} for local issues, following the review criteria and severity levels in CLAUDE.md. "
    "Do not review other files and do not report cross-file issues: a separate pass handles those. "
    "Report nothing outside the categories listed in CLAUDE.md. {prior}"
)

INTEGRATION_PASS_PROMPT = (
    "This is the integration pass of a multi-pass review of a pull request that modifies: {files}. "
    "Per-file passes already reported these local findings, do NOT repeat them: {local}. "
    "Look only at cross-file data flow: calls between these modules, argument order against the callee "
    "signature, return values used by callers. Use Grep and Read to follow the calls. "
    "Apply the review criteria and severity levels in CLAUDE.md. {prior}"
)


def prior_instruction(prior: list[dict] | None) -> str:
    """CONCETTO 5 (CONCETTI.md): al rerun, i finding già pubblicati entrano
    nel contesto, con il loro id. Il modello riporta un problema ancora
    presente con il suo prior_id, e usa null solo per i problemi nuovi."""
    if not prior:
        return "Set prior_id to null."
    listed = json.dumps([{"id": f["id"], "file": f["file"], "message": f["message"]} for f in prior])
    return (
        f"These findings were already posted on an earlier commit: {listed}. "
        "If one of them is still present in the current code, report it again with its id in prior_id. "
        "If it has been fixed, do not report it. For issues that are new, set prior_id to null."
    )


async def multipass_review(repo: Path, prior: list[dict] | None = None) -> tuple[list[dict], float]:
    """Passate locali per file (in parallelo) + una passata d'integrazione.

    CONCETTO 4 (CONCETTI.md): ogni passata locale guarda un solo file,
    quindi l'attenzione non si diluisce su tutta la PR. Quella d'integrazione
    guarda solo le relazioni fra file. Ogni passata è un'istanza nuova, senza
    il contesto di chi ha scritto il codice (CONCETTO 7).
    """
    prior_text = prior_instruction(prior)
    local_results = await asyncio.gather(
        *(claude_p(LOCAL_PASS_PROMPT.format(file=f, prior=prior_text), repo, ["Read"]) for f in PR_FILES)
    )
    local = [finding for result in local_results for finding in findings_of(result)]
    local_brief = json.dumps([{"file": f["file"], "line": f["line"], "message": f["message"]} for f in local])
    integration = await claude_p(
        INTEGRATION_PASS_PROMPT.format(files=", ".join(PR_FILES), local=local_brief, prior=prior_text),
        repo,
        ["Read", "Grep"],
    )
    cost = sum(r["total_cost_usd"] for r in local_results) + integration["total_cost_usd"]
    return local + findings_of(integration), cost


# ---------------------------------------------------------------- output
def post_inline_comments(findings: list[dict], label: str) -> None:
    """Qui una pipeline vera chiamerebbe l'API del sistema di code review
    (un commento inline per finding). Il JSON validato rende questo passo
    una semplice iterazione, senza parsing."""
    print(f"\n  Commenti inline ({label}): {len(findings)}")
    for f in sorted(findings, key=lambda f: (f["file"], f["line"])):
        print(f"    {f['file']}:{f['line']} [{f['severity']}/{f['category']}] {f['message'][:110]}")


def print_score(findings: list[dict], truth: list[dict], cost: float, seconds: float) -> dict:
    result = score(findings, truth)
    print(f"  trovati={result['found']}")
    print(f"  mancati={result['missed']}  falsi positivi={len(result['false_positives'])}  duplicati={result['duplicates']}")
    for fp in result["false_positives"]:
        print(f"    falso positivo: {fp['file']}:{fp['line']} {fp['message'][:100]}")
    print(f"  costo=${cost:.4f}  durata={seconds:.0f}s")
    return result


# ---------------------------------------------------------------- esperimenti
async def run_baseline() -> None:
    print("\n### Baseline: una passata, prompt vago")
    start = time.monotonic()
    findings, cost = await baseline_review(SAMPLE_PR)
    post_inline_comments(findings, "baseline")
    print_score(findings, GROUND_TRUTH_COMMIT_1, cost, time.monotonic() - start)


async def run_multipass() -> list[dict]:
    print("\n### Multi-pass con criteri espliciti")
    start = time.monotonic()
    findings, cost = await multipass_review(SAMPLE_PR)
    post_inline_comments(findings, "multi-pass")
    print_score(findings, GROUND_TRUTH_COMMIT_1, cost, time.monotonic() - start)
    return findings


async def run_rerun(prior: list[dict] | None) -> None:
    print("\n### Rerun dopo il commit 2, con i finding già pubblicati nel contesto")
    if prior is None:
        prior, _ = await multipass_review(SAMPLE_PR)
    prior = [{**f, "id": f"F{i}"} for i, f in enumerate(prior, start=1)]
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "repo"
        shutil.copytree(SAMPLE_PR, repo)
        for rel, content in COMMIT_2_CHANGES.items():
            (repo / rel).write_text(content)
        start = time.monotonic()
        findings, cost = await multipass_review(repo, prior)

    # CONCETTO 5 (CONCETTI.md): si pubblicano solo i finding nuovi. Quelli
    # con prior_id sono già sulla PR: ripubblicarli è ciò che porta gli
    # sviluppatori a silenziare il bot.
    known = {f["id"] for f in prior}
    still_open = sorted({f["prior_id"] for f in findings if f.get("prior_id") in known})
    new = [f for f in findings if f.get("prior_id") not in known]
    resolved = sorted(known - set(still_open))
    print(f"  finding del commit 1: {len(prior)}; ancora aperti (non ripubblicati): {still_open}")
    print(f"  considerati risolti: {resolved}")
    for pid in resolved:
        f = next(p for p in prior if p["id"] == pid)
        print(f"    {pid} {f['file']}:{f['line']} {f['message'][:90]}")
    post_inline_comments(new, "solo nuovi")
    print_score(findings, GROUND_TRUTH_COMMIT_2, cost, time.monotonic() - start)


async def main(steps: list[str]) -> None:
    prior = None
    if "baseline" in steps:
        await run_baseline()
    if "multipass" in steps:
        prior = await run_multipass()
    if "rerun" in steps:
        await run_rerun(prior)


if __name__ == "__main__":
    if shutil.which("claude") is None:
        sys.exit("CLI `claude` non trovata nel PATH.")
    selected = sys.argv[1:] or ["baseline", "multipass", "rerun"]
    asyncio.run(main(selected))
