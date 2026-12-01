"""Verifica offline di `pipelines.py` e `scoring.py` — CONCETTO 7 di
CONCETTI.md. Nessuna chiamata a Claude, nessuna dipendenza installata:
gli spoke sono finti e restituiscono output fissi, e contano le chiamate.

Esegui con: python3 test_pipelines.py
"""

import asyncio

from pipelines import DEFAULT_PIPELINE, PIPELINES, SELECTOR_SCHEMA, resolve_pipeline, run_pipeline
from scoring import aggregate_selected

REQUIRED = ["Python", "distributed systems", "PostgreSQL", "AWS"]
CHECKS = 0


def check(label, actual, expected):
    global CHECKS
    assert actual == expected, f"{label}: atteso {expected!r}, ottenuto {actual!r}"
    CHECKS += 1
    print(f"  ok — {label}")


def fake_spokes(found, seniority="meets", severity="none"):
    called = []

    async def keyword(_):
        called.append("keyword")
        return {"skills_found": found, "skills_missing": [s for s in REQUIRED if s not in found]}

    async def deep(_):
        called.append("deep")
        return {"years_experience": 8, "seniority_match": seniority, "rationale": "x"}

    async def red_flags(_):
        called.append("red_flags")
        return {"red_flags": ["gap"] if severity != "none" else [], "severity": severity}

    return {"keyword": keyword, "deep": deep, "red_flags": red_flags}, called


def run(name, found, **kw):
    spokes, called = fake_spokes(found, **kw)
    out = asyncio.run(run_pipeline(name, {}, spokes, REQUIRED))
    return out, called


print("catalogo")
check("enum del selector = nomi del catalogo", SELECTOR_SCHEMA["properties"]["pipeline"]["enum"], list(PIPELINES))
check("default esiste nel catalogo", DEFAULT_PIPELINE in PIPELINES, True)
check("scelta sconosciuta -> default", resolve_pipeline({"pipeline": "inventata"}), DEFAULT_PIPELINE)
check("scelta assente -> default", resolve_pipeline(None), DEFAULT_PIPELINE)

print("esecutore")
out, called = run("skills_triage", ["Python"])
check("triage con gap netto: 1 chiamata, nessuna escalation", (out["calls"], out["escalated"]), (1, False))

out, called = run("skills_triage", REQUIRED)
check("triage con skill a posto: escalation sugli spoke mancanti", (out["calls"], out["escalated"]), (3, True))
check("... e tutti e tre gli spoke risultano eseguiti", sorted(called), ["deep", "keyword", "red_flags"])

out, called = run("risk_first", REQUIRED, severity="high")
check("risk_first con red flag gravi: si ferma a 1 chiamata", (out["calls"], called), (1, ["red_flags"]))

out, called = run("risk_first", REQUIRED)
check("risk_first senza red flag gravi: 3 chiamate", out["calls"], 3)

out, called = run("skills_seniority", REQUIRED)
check("skills_seniority salta i red flag", (out["calls"], out["results"]["red_flags"]), (2, None))

out, called = run("skills_first_gated", ["Python"])
check("skills_first_gated con gap netto: 1 chiamata", out["calls"], 1)

out, called = run("full_screening", ["Python"])
check("full_screening non ha scorciatoie: 3 chiamate anche con gap", out["calls"], 3)

print("aggregazione")
kw_full = {"skills_found": REQUIRED, "skills_missing": []}
kw_gap = {"skills_found": ["Python"], "skills_missing": REQUIRED[1:]}
deep = lambda s: {"seniority_match": s, "rationale": "x", "years_experience": 8}
flags = lambda s: {"red_flags": ["x"] if s != "none" else [], "severity": s}

check("gap di skill -> reject", aggregate_selected(REQUIRED, kw_gap, None, None)["decision"], "reject")
check("red flag gravi senza skill -> reject", aggregate_selected(REQUIRED, None, None, flags("high"))["decision"], "reject")
check("exceeds + skill complete + rischio verificato -> strong_match",
      aggregate_selected(REQUIRED, kw_full, deep("exceeds"), flags("none"))["decision"], "strong_match")
check("exceeds ma rischio NON verificato -> interview, non strong_match",
      aggregate_selected(REQUIRED, kw_full, deep("exceeds"), None)["decision"], "interview")
check("not_assessed dichiara cosa è stato saltato",
      aggregate_selected(REQUIRED, kw_full, deep("meets"), None)["not_assessed"], ["red_flags"])
check("seniority below con skill complete -> interview",
      aggregate_selected(REQUIRED, kw_full, deep("below"), flags("none"))["decision"], "interview")

print(f"\n{CHECKS}/{CHECKS} verifiche passate")
