"""Valuta i finding di una review contro i problemi piantati in sample_pr/.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella, sezione 6.

Codice puro, nessuna chiamata a Claude: lo stesso principio di
narrow_task_decomposition/scoring.py e di decision_making/decision_tree.py.
Una misura deve essere deterministica, altrimenti non si possono
confrontare due architetture di review: se anche il giudice fosse un
modello, una differenza fra le due potrebbe dipendere dal giudice.
"""

import re

# I problemi piantati nella PR di esempio. Un finding "trova" un problema se
# è sul file giusto e il suo messaggio contiene uno dei pattern.
GROUND_TRUTH_COMMIT_1 = [
    {"id": "sql-injection", "files": {"stock/inventory.py"}, "severity": "critical",
     "pattern": r"sql|inject|concatenat|parameteri"},
    # Visibile solo guardando due file insieme: la firma è in inventory.py,
    # la chiamata con gli argomenti invertiti è in reservations.py.
    {"id": "swapped-args", "files": {"stock/reservations.py", "stock/inventory.py"}, "severity": "major",
     "pattern": r"swap|revers|order|transpos|positional|wrong argument|arguments? (are|is) (passed )?in"},
    {"id": "float-money", "files": {"stock/pricing.py"}, "severity": "major",
     "pattern": r"float|decimal|precision|rounding"},
    {"id": "misleading-comment", "files": {"stock/pricing.py"}, "severity": "minor",
     "pattern": r"comment|10\s?%|15\s?%|0\.85|docstring"},
]

# Il secondo commit corregge il float e introduce un path costruito con
# input esterno. Gli altri tre problemi restano.
GROUND_TRUTH_COMMIT_2 = [
    item for item in GROUND_TRUTH_COMMIT_1 if item["id"] != "float-money"
] + [
    {"id": "path-traversal", "files": {"stock/report.py"}, "severity": "critical",
     "pattern": r"path|travers|directory|filename|\.\./|open\("},
]


def match(finding: dict, truth: list[dict]) -> str | None:
    """L'id del problema piantato che il finding individua, o None."""
    message = finding.get("message", "").lower()
    for item in truth:
        if finding.get("file") in item["files"] and re.search(item["pattern"], message):
            return item["id"]
    return None


def score(findings: list[dict], truth: list[dict]) -> dict:
    """Problemi trovati e mancati, falsi positivi, duplicati."""
    found: dict[str, int] = {}
    false_positives = []
    for finding in findings:
        hit = match(finding, truth)
        if hit is None:
            false_positives.append(finding)
        else:
            found[hit] = found.get(hit, 0) + 1
    return {
        "found": sorted(found),
        "missed": sorted(item["id"] for item in truth if item["id"] not in found),
        "false_positives": false_positives,
        "duplicates": sum(n - 1 for n in found.values()),
    }
