"""Verifica offline di `scoring.py::aggregate_score()` — CONCETTO 7 di
optimal.py (CONCETTI.md, sezione 4).

Non chiama Claude, non richiede né ANTHROPIC_API_KEY né una CLI
autenticata, e non richiede nemmeno `claude-agent-sdk`/`anthropic`
installati: `scoring.py` è codice Python puro (vedi il docstring di quel
file), quindi si può testare con normali asserzioni, con input fissi che
imitano l'output già strutturato dei tre spoke (`keyword_scanner`,
`deep_evaluator`, `red_flag_detector`). È esattamente il punto della
sezione 4 del CONCETTI.md di questo task: la stessa logica, se delegata a
`score_aggregator` in too_narrow.py, non sarebbe testabile così —
servirebbe una vera chiamata a Claude, il cui output non è garantito
identico a parità di input.

Esegui con: python3 test_optimal.py
"""

from scoring import aggregate_score

REQUIRED_SKILLS = ["Python", "distributed systems", "PostgreSQL", "AWS"]

CHECKS = 0


def check(label: str, actual, expected) -> None:
    global CHECKS
    assert actual == expected, f"{label}: atteso {expected!r}, ottenuto {actual!r}"
    CHECKS += 1
    print(f"  ok — {label}")


print("Elena Rossi: 4/4 skill, esperienza oltre soglia, nessun red flag")
result = aggregate_score(
    REQUIRED_SKILLS,
    keyword={"skills_found": ["Python", "distributed systems", "PostgreSQL", "AWS"], "skills_missing": []},
    deep={"years_experience": 8, "seniority_match": "exceeds", "rationale": "8 anni, ha guidato una migrazione architetturale."},
    red_flags={"red_flags": [], "severity": "none"},
)
check("decisione", result["decision"], "strong_match")

print("\nMarco Bianchi: solo 1/4 skill presenti -> reject in fase di routing, senza deep/red_flags")
result = aggregate_score(
    REQUIRED_SKILLS,
    keyword={"skills_found": ["Python"], "skills_missing": ["distributed systems", "PostgreSQL", "AWS"]},
)
check("decisione", result["decision"], "reject")

print("\nLuca Ferri: skill e anni a posto, ma red flag di severità alta -> reject nonostante il resto")
result = aggregate_score(
    REQUIRED_SKILLS,
    keyword={"skills_found": ["Python", "distributed systems", "PostgreSQL", "AWS"], "skills_missing": []},
    deep={"years_experience": 7, "seniority_match": "meets", "rationale": "7 anni, in linea con la soglia."},
    red_flags={
        "red_flags": ["job-hopping: 5 aziende in 4 anni", "gap di 14 mesi non spiegato", "data di certificazione impossibile"],
        "severity": "high",
    },
)
check("decisione", result["decision"], "reject")

print("\nCaso di soglia: seniority 'below' con skill incomplete (3/4) -> reject")
result = aggregate_score(
    REQUIRED_SKILLS,
    keyword={"skills_found": ["Python", "distributed systems", "PostgreSQL"], "skills_missing": ["AWS"]},
    deep={"years_experience": 3, "seniority_match": "below", "rationale": "solo 3 anni, sotto soglia."},
    red_flags={"red_flags": [], "severity": "none"},
)
check("decisione", result["decision"], "reject")

print("\nCaso di soglia: seniority 'below' ma skill complete (4/4) -> interview, non reject automatico")
result = aggregate_score(
    REQUIRED_SKILLS,
    keyword={"skills_found": ["Python", "distributed systems", "PostgreSQL", "AWS"], "skills_missing": []},
    deep={"years_experience": 4, "seniority_match": "below", "rationale": "poco sotto soglia, ma skill tutte presenti."},
    red_flags={"red_flags": [], "severity": "none"},
)
check("decisione", result["decision"], "interview")

print("\nCaso di soglia: red flag di severità 'low' -> interview (non reject automatico, non ignorato)")
result = aggregate_score(
    REQUIRED_SKILLS,
    keyword={"skills_found": ["Python", "distributed systems", "PostgreSQL", "AWS"], "skills_missing": []},
    deep={"years_experience": 6, "seniority_match": "meets", "rationale": "in linea con la soglia."},
    red_flags={"red_flags": ["un breve gap di 2 mesi"], "severity": "low"},
)
check("decisione", result["decision"], "interview")

print("\nCaso di default: skill incomplete (3/4) ma seniority 'exceeds', nessun red flag -> interview, non strong_match")
result = aggregate_score(
    REQUIRED_SKILLS,
    keyword={"skills_found": ["Python", "distributed systems", "PostgreSQL"], "skills_missing": ["AWS"]},
    deep={"years_experience": 10, "seniority_match": "exceeds", "rationale": "molto oltre soglia."},
    red_flags={"red_flags": [], "severity": "none"},
)
check("decisione", result["decision"], "interview")

print(f"\n{CHECKS}/7 asserzioni passate — aggregate_score() è deterministico: stesso input, stesso output, verificato senza alcuna chiamata a Claude.")
