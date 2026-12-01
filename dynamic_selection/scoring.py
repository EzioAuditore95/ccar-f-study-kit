"""Aggregazione deterministica per pipeline PARZIALI — CONCETTO 6 di
CONCETTI.md. Codice puro, nessuna chiamata a Claude, testabile offline.

Stessa logica di soglia di `narrow_task_decomposition/scoring.py`
(`aggregate_score`), estesa su un punto: con la selezione dinamica uno o
più spoke possono NON essere stati eseguiti per scelta. Un giudizio mai
fatto non è un giudizio "neutro": va dichiarato in `not_assessed`, così
chi legge la decisione sa cosa è stato verificato e cosa no.
"""


def aggregate_selected(
    required_skills: list[str],
    keyword: dict | None,
    deep: dict | None,
    red_flags: dict | None,
) -> dict:
    not_assessed = [
        label
        for label, value in (("skill", keyword), ("seniority", deep), ("red_flags", red_flags))
        if value is None
    ]
    severity = red_flags["severity"] if red_flags else None
    ratio = len(keyword["skills_found"]) / len(required_skills) if keyword else None

    if severity == "high":
        decision = "reject"
        reason = f"red flag gravi: {'; '.join(red_flags['red_flags'])}"
    elif ratio is not None and ratio < 0.5:
        decision = "reject"
        reason = (
            f"solo {len(keyword['skills_found'])}/{len(required_skills)} skill presenti, "
            f"mancano: {', '.join(keyword['skills_missing'])}"
        )
    else:
        assert deep is not None and keyword is not None, (
            "pipeline non terminale senza skill+seniority: l'esecutore doveva fare escalation"
        )
        seniority = deep["seniority_match"]
        if seniority == "below":
            decision = "reject" if ratio < 1.0 else "interview"
        elif severity == "low":
            decision = "interview"
        elif seniority == "exceeds" and ratio == 1.0 and severity == "none":
            # "strong_match" richiede che il rischio sia stato VERIFICATO:
            # con red_flags None, severity è None e si ricade in "interview".
            decision = "strong_match"
        else:
            decision = "interview"
        reason = f"skill {len(keyword['skills_found'])}/{len(required_skills)}, seniority {seniority} ({deep['rationale']})"

    return {"decision": decision, "rationale": reason, "not_assessed": not_assessed}
