"""Aggregazione deterministica dello screener OTTIMALE — CONCETTO 7 di
optimal.py (CONCETTI.md, sezione 4).

Modulo condiviso, IMPORTATO (non duplicato) da `optimal.py` e
`optimal_raw_api.py` — stessa convenzione di `decision_tree.py` in
`decision_making/`: la logica di decisione è codice puro, quindi la stessa,
identica funzione deve valere per entrambe le implementazioni (SDK e API
raw), non una copia per ciascuna. A differenza dei dati di dominio
(JOB_REQUIREMENTS, CANDIDATES — sempre duplicati per convenzione di questo
repository), qui duplicare significherebbe rischiare che le due
implementazioni prendano, silenziosamente, decisioni diverse sullo stesso
input.

Nessuna dipendenza da `claude_agent_sdk` o `anthropic`: puro Python,
testabile offline (vedi `test_optimal.py`).
"""


def aggregate_score(
    required_skills: list[str],
    keyword: dict,
    deep: dict | None = None,
    red_flags: dict | None = None,
) -> dict:
    found = keyword["skills_found"]
    missing = keyword["skills_missing"]
    skills_ratio = len(found) / len(required_skills)

    # Il ROUTING vero e proprio vive nel chiamante (route_and_screen() in
    # optimal.py / optimal_raw_api.py): se questa funzione viene chiamata
    # senza deep/red_flags, è perché il chiamante ha già deciso di non
    # invocare quegli spoke. Qui restiamo comunque in grado di produrre un
    # verdetto solo-skill, per tenere la logica di soglia in un unico posto.
    if skills_ratio < 0.5:
        return {
            "decision": "reject",
            "rationale": (
                f"Solo {len(found)}/{len(required_skills)} skill richieste "
                f"presenti ({', '.join(found) or 'nessuna'}); mancano: "
                f"{', '.join(missing)}. Gap troppo ampio per procedere oltre "
                "lo screening delle skill."
            ),
        }

    assert deep is not None and red_flags is not None
    seniority_match = deep["seniority_match"]
    severity = red_flags["severity"]

    if severity == "high":
        decision = "reject"
    elif seniority_match == "below":
        decision = "reject" if skills_ratio < 1.0 else "interview"
    elif severity == "low":
        decision = "interview"
    elif seniority_match == "exceeds" and skills_ratio == 1.0:
        decision = "strong_match"
    else:
        decision = "interview"

    rationale = (
        f"Skill: {len(found)}/{len(required_skills)} presenti. "
        f"Esperienza/seniority: {seniority_match} ({deep['rationale']}). "
        f"Red flag: {severity}"
        + (f" ({'; '.join(red_flags['red_flags'])})" if red_flags["red_flags"] else "")
        + "."
    )
    return {"decision": decision, "rationale": rationale}
