"""Ispeziona la configurazione Claude Code di demo_repo/ e mostra, per ogni
file di destinazione, QUALI istruzioni si applicano e PERCHÉ.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella. I commenti qui
sotto sono numerati (CONCETTO 1, 2, ...) e corrispondono alle sezioni di
quel documento.

Non chiama Claude: è un modello **deterministico** delle regole di
caricamento descritte nella guida d'esame (Domain 3). Serve a ragionare
sulla configurazione prima di verificarla dal vivo con verify_live.py, e a
poterla testare offline (test_inspect_config.py). È una semplificazione:
riproduce le regole che l'esame chiede di conoscere, non ogni dettaglio
dell'implementazione di Claude Code.

Uso:
    python inspect_config.py                      # tutti i file d'esempio
    python inspect_config.py infra/main.tf        # un file specifico
"""

import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parent / "demo_repo"

EXAMPLE_TARGETS = [
    "packages/payments/api/refunds.py",
    "packages/payments/tests/test_refunds.py",
    "packages/catalog/api/products.py",
    "packages/catalog/tests/test_products.py",
    "infra/main.tf",
]

MARKER = re.compile(r"\b(?:STD|RULE)-[A-Z-]+\b")


# ---------------------------------------------------------------- frontmatter
def parse_frontmatter(text: str) -> tuple[dict, str]:
    """Legge il frontmatter YAML minimale usato da rules, commands e skill.

    Supporta solo ciò che serve qui (chiave: valore, e liste con "- "):
    evita una dipendenza da PyYAML per uno script didattico.
    """
    if not text.startswith("---\n"):
        return {}, text
    end = text.index("\n---", 4)
    raw, body = text[4:end], text[end + 4 :]
    data: dict = {}
    current_list = None
    for line in raw.splitlines():
        if not line.strip():
            continue
        if line.lstrip().startswith("- ") and current_list is not None:
            data[current_list].append(line.strip()[2:].strip().strip('"'))
            continue
        key, _, value = line.partition(":")
        value = value.strip()
        if value:
            data[key.strip()] = value.strip('"')
            current_list = None
        else:
            data[key.strip()] = []
            current_list = key.strip()
    return data, body


# ---------------------------------------------------------------- glob
def glob_to_regex(pattern: str) -> re.Pattern:
    """Converte un glob con `**` in una regex sul path relativo alla root.

    `**/` corrisponde a zero o più directory, `*` a un segmento senza `/`.
    Per questo `**/test_*.py` trova i test a qualunque profondità.
    """
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif pattern.startswith("**", i):
            out, i = out + ".*", i + 2
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif pattern[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return re.compile(f"^{out}$")


# ---------------------------------------------------------------- modello
@dataclass
class Source:
    path: str          # relativo a demo_repo/
    why: str           # perché viene caricato
    markers: list[str] = field(default_factory=list)


def _source(path: Path, why: str) -> Source:
    text = path.read_text(encoding="utf-8")
    return Source(str(path.relative_to(REPO)), why, sorted(set(MARKER.findall(text))))


def resolve_imports(md_file: Path, seen: set[Path]) -> list[Source]:
    """CONCETTO 2 (CONCETTI.md): le righe `@percorso` in un CLAUDE.md
    importano un altro file, risolto relativamente al file che lo importa.
    Gli import sono ricorsivi; `seen` evita di caricare due volte lo stesso
    file."""
    found = []
    for line in md_file.read_text(encoding="utf-8").splitlines():
        if line.startswith("@"):
            target = (md_file.parent / line[1:].strip()).resolve()
            if target in seen or not target.exists():
                continue
            seen.add(target)
            found.append(_source(target, f"@import da {md_file.relative_to(REPO)}"))
            found.extend(resolve_imports(target, seen))
    return found


def sources_for(target: str) -> list[Source]:
    """Tutte le istruzioni caricate quando Claude lavora su `target`."""
    target_path = (REPO / target).resolve()
    seen: set[Path] = set()
    sources: list[Source] = []

    # CONCETTO 1 (CONCETTI.md): gerarchia. Il CLAUDE.md di progetto è sempre
    # caricato; quelli di directory si aggiungono quando si lavora su file
    # sotto quella directory. (Il livello utente, ~/.claude/CLAUDE.md, è
    # fuori dal repository: vedi user_level_examples/.)
    directories = [REPO] + [p for p in reversed(target_path.parents) if REPO in p.parents]
    for directory in directories:
        md = directory / "CLAUDE.md"
        if md.exists() and md.resolve() not in seen:
            seen.add(md.resolve())
            why = "CLAUDE.md di progetto (sempre)" if directory == REPO else "CLAUDE.md di directory (file sotto questa cartella)"
            sources.append(_source(md, why))
            sources.extend(resolve_imports(md, seen))

    # CONCETTO 3 (CONCETTI.md): regole in .claude/rules/. Senza `paths` sono
    # sempre attive; con `paths` solo se il target corrisponde a un glob.
    for rule in sorted((REPO / ".claude" / "rules").glob("*.md")):
        meta, _ = parse_frontmatter(rule.read_text(encoding="utf-8"))
        patterns = meta.get("paths") or []
        if not patterns:
            sources.append(_source(rule, "regola senza paths (sempre)"))
            continue
        matched = [p for p in patterns if glob_to_regex(p).match(target)]
        if matched:
            sources.append(_source(rule, f"regola condizionale: {target} corrisponde a {matched[0]!r}"))
    return sources


def on_demand_workflows() -> list[dict]:
    """CONCETTO 4-5 (CONCETTI.md): command e skill NON sono caricati da
    soli: si attivano quando vengono invocati. Qui si leggono i loro
    frontmatter per mostrare come sono configurati."""
    items = []
    for cmd in sorted((REPO / ".claude" / "commands").glob("*.md")):
        meta, _ = parse_frontmatter(cmd.read_text(encoding="utf-8"))
        items.append({"kind": "command", "invoke": f"/{cmd.stem}", **meta})
    for skill in sorted((REPO / ".claude" / "skills").glob("*/SKILL.md")):
        meta, _ = parse_frontmatter(skill.read_text(encoding="utf-8"))
        items.append({"kind": "skill", "invoke": f"/{meta.get('name', skill.parent.name)}", **meta})
    return items


def mcp_servers() -> list[dict]:
    """CONCETTO 7 (CONCETTI.md): per ogni server in .mcp.json, quali
    variabili d'ambiente servono (sintassi ${VAR}) e se sono presenti nella
    shell corrente. I valori non vengono mai stampati."""
    config = json.loads((REPO / ".mcp.json").read_text(encoding="utf-8"))
    report = []
    for name, server in config["mcpServers"].items():
        needed = sorted(set(re.findall(r"\$\{(\w+)", json.dumps(server))))
        report.append({"server": name, "command": server["command"], "env_vars": {v: bool(os.environ.get(v)) for v in needed}})
    return report


def main(targets: list[str]) -> None:
    for target in targets:
        print(f"\n=== {target}")
        for src in sources_for(target):
            print(f"  {src.path:<40} {', '.join(src.markers):<22} <- {src.why}")

    print("\n=== Workflow su richiesta (non caricati finché non invocati)")
    for item in on_demand_workflows():
        extras = {k: v for k, v in item.items() if k in ("context", "allowed-tools", "argument-hint")}
        print(f"  {item['kind']:<8} {item['invoke']:<20} {extras}")

    print("\n=== Server MCP di progetto (.mcp.json)")
    for srv in mcp_servers():
        env = ", ".join(f"{k}={'impostata' if ok else 'MANCANTE'}" for k, ok in srv["env_vars"].items())
        print(f"  {srv['server']:<10} command={srv['command']:<8} {env}")


if __name__ == "__main__":
    main(sys.argv[1:] or EXAMPLE_TARGETS)
