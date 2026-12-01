"""Dynamic selection — versione Claude Agent SDK.

Stesso use case di `narrow_task_decomposition/` (screener di candidature,
Hub & Spoke, stessi 4 candidati), ma la domanda è un'altra: NON "come
spezzo il lavoro", bensì "QUALE pipeline, tra quelle che già ho, conviene
lanciare per QUESTO input?". Un selector (una chiamata a Claude) legge il
curriculum, sceglie una pipeline dal catalogo (`pipelines.py`) e solo
quella viene eseguita. Guida ai concetti: CONCETTI.md, stessa cartella.
I commenti numerati (CONCETTO 1, 2, ...) sono locali a questo task.

Richiede che la CLI di Claude Code sia autenticata: riusa le credenziali
già configurate; non serve ANTHROPIC_API_KEY se sei già loggato.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from claude_agent_sdk import ClaudeAgentOptions, query

from shared.message_logger import configure_logging, log_message
from pipelines import (
    DEFAULT_PIPELINE,
    SELECTOR_SCHEMA,
    resolve_pipeline,
    run_pipeline,
    selector_system_prompt,
)
from scoring import aggregate_selected

MODEL = "claude-haiku-4-5"

# CONCETTO 1 (CONCETTI.md): stesso use case di narrow_task_decomposition.
# Dati di dominio duplicati byte-per-byte da optimal.py (convenzione del
# repository): è ciò che rende confrontabili le chiamate e gli esiti.
JOB_REQUIREMENTS = {
    "title": "Senior Backend Engineer",
    "required_skills": ["Python", "distributed systems", "PostgreSQL", "AWS"],
    "min_years_experience": 5,
}

CANDIDATES = [
    {
        "name": "Elena Rossi",
        "resume": (
            "8 years of backend engineering experience. Senior Software Engineer "
            "at Northwind Logistics (2021-present): designed and led the migration "
            "of the order-processing platform to a distributed, event-driven "
            "architecture on AWS, using Python and PostgreSQL for the core "
            "services; mentored two engineers. Previously Software Engineer at "
            "Vela Systems (2017-2021), Python/PostgreSQL backend work. No gaps, "
            "one employer transition."
        ),
    },
    {
        "name": "Marco Bianchi",
        "resume": (
            "6 years building Django web applications in Python for an "
            "e-commerce agency, using MySQL (not PostgreSQL) as the database. "
            "No experience with distributed systems (always worked on a single "
            "monolithic app) and no AWS experience (the agency self-hosts "
            "on-premise, on bare-metal servers). Steady single employer, no "
            "gaps."
        ),
    },
    {
        "name": "Giulia Conti",
        "resume": (
            "Software Engineer at Orbital Data (2016-present, 8 years); job "
            "title never changed from 'Software Engineer' despite growing "
            "scope. Sole architect of the company's move to a distributed "
            "microservices setup on AWS; owns the PostgreSQL data layer end to "
            "end; leads a 3-person on-call rotation and has mentored 2 junior "
            "engineers for the last 2 years. Skills: Python, distributed "
            "systems, AWS, PostgreSQL."
        ),
    },
    {
        "name": "Luca Ferri",
        "resume": (
            "7 years of experience with Python, distributed systems, AWS and "
            "PostgreSQL across five different companies in four years (each "
            "stay 6-10 months), most recently preceded by a 14-month gap with "
            "no explanation given. Lists a 'Certified AWS Distributed Systems "
            "Architect (2015)' certification from a training provider that, "
            "per its own website, was founded in 2018."
        ),
    },
]

REQUIRED_SKILLS = JOB_REQUIREMENTS["required_skills"]

KEYWORD_SCHEMA = {
    "type": "object",
    "properties": {
        "skills_found": {
            "type": "array",
            "items": {"type": "string", "enum": REQUIRED_SKILLS},
            "description": "Required skills genuinely demonstrated by the resume, even if not phrased with the exact keyword.",
        },
        "skills_missing": {
            "type": "array",
            "items": {"type": "string", "enum": REQUIRED_SKILLS},
            "description": "Required skills with no real evidence in the resume.",
        },
    },
    "required": ["skills_found", "skills_missing"],
    "additionalProperties": False,
}

KEYWORD_SYSTEM_PROMPT = (
    "You are a resume skill-matching specialist. Given a resume and a list "
    "of required skills, decide which required skills the candidate "
    "genuinely demonstrates — look at what they actually did, not just "
    "literal keyword matches (e.g. 'led migration to a distributed, "
    "event-driven architecture on AWS' counts as evidence for both "
    "'distributed systems' and 'AWS'). Do not evaluate experience level, "
    "seniority, or anything else — only which required skills are present "
    "or missing."
)

KEYWORD_OPTIONS = ClaudeAgentOptions(
    system_prompt=KEYWORD_SYSTEM_PROMPT,
    model=MODEL,
    max_turns=2,
    output_format={"type": "json_schema", "schema": KEYWORD_SCHEMA},
)


async def keyword_scanner(candidate: dict) -> dict:
    prompt = (
        f"Required skills: {', '.join(REQUIRED_SKILLS)}\n\n"
        f"Resume:\n{candidate['resume']}"
    )
    result = None
    async for message in query(prompt=prompt, options=KEYWORD_OPTIONS):
        log_message(message)
        if type(message).__name__ == "ResultMessage":
            result = message.structured_output
    if result is None:
        raise RuntimeError("keyword_scanner: nessun ResultMessage ricevuto.")
    return result



DEEP_EVAL_SCHEMA = {
    "type": "object",
    "properties": {
        "years_experience": {"type": "number"},
        "seniority_match": {
            "type": "string",
            "enum": ["below", "meets", "exceeds"],
            "description": "Seniority relative to the role, judged from years AND actual scope/responsibilities described — not from job title alone.",
        },
        "rationale": {"type": "string", "description": "One short sentence."},
    },
    "required": ["years_experience", "seniority_match", "rationale"],
    "additionalProperties": False,
}

DEEP_EVAL_SYSTEM_PROMPT = (
    f"You are a seniority-fit specialist for a '{JOB_REQUIREMENTS['title']}' "
    f"role (minimum {JOB_REQUIREMENTS['min_years_experience']} years "
    "experience expected). Given a resume, judge years of experience AND "
    "seniority fit TOGETHER, as one judgment: job titles alone are not "
    "reliable evidence of seniority — weigh the actual scope and "
    "responsibilities described (architecting systems, owning a data "
    "layer end to end, leading or mentoring others) at least as much as "
    "the title. Do not evaluate skills or red flags — only experience and "
    "seniority fit."
)

DEEP_EVAL_OPTIONS = ClaudeAgentOptions(
    system_prompt=DEEP_EVAL_SYSTEM_PROMPT,
    model=MODEL,
    max_turns=2,
    output_format={"type": "json_schema", "schema": DEEP_EVAL_SCHEMA},
)


async def deep_evaluator(candidate: dict) -> dict:
    prompt = f"Resume:\n{candidate['resume']}"
    result = None
    async for message in query(prompt=prompt, options=DEEP_EVAL_OPTIONS):
        log_message(message)
        if type(message).__name__ == "ResultMessage":
            result = message.structured_output
    if result is None:
        raise RuntimeError("deep_evaluator: nessun ResultMessage ricevuto.")
    return result



RED_FLAG_SCHEMA = {
    "type": "object",
    "properties": {
        "red_flags": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Short descriptions of concerning signals found, empty if none.",
        },
        "severity": {"type": "string", "enum": ["none", "low", "high"]},
    },
    "required": ["red_flags", "severity"],
    "additionalProperties": False,
}

RED_FLAG_SYSTEM_PROMPT = (
    "You are a red-flag detection specialist reviewing a candidate's full "
    "resume timeline. Identify concerning signals — job-hopping, "
    "unexplained employment gaps, inconsistent or implausible dates "
    "(e.g. a certification dated before the issuing institution existed), "
    "vague or unverifiable claims — and, importantly, how they correlate "
    "with each other across the whole timeline, not just as isolated "
    "facts. Do not evaluate skills or seniority — only concerning "
    "signals."
)

RED_FLAG_OPTIONS = ClaudeAgentOptions(
    system_prompt=RED_FLAG_SYSTEM_PROMPT,
    model=MODEL,
    max_turns=2,
    output_format={"type": "json_schema", "schema": RED_FLAG_SCHEMA},
)


async def red_flag_detector(candidate: dict) -> dict:
    prompt = f"Resume:\n{candidate['resume']}"
    result = None
    async for message in query(prompt=prompt, options=RED_FLAG_OPTIONS):
        log_message(message)
        if type(message).__name__ == "ResultMessage":
            result = message.structured_output
    if result is None:
        raise RuntimeError("red_flag_detector: nessun ResultMessage ricevuto.")
    return result


# CONCETTO 3 (CONCETTI.md): il SELECTOR. Una sola chiamata a output
# strutturato: legge il curriculum e restituisce il NOME di una pipeline
# del catalogo (enum chiuso), con i segnali osservati e una motivazione.
# Non decide mai assunzione/scarto: sceglie solo QUANTO lavoro serve.
SELECTOR_OPTIONS = ClaudeAgentOptions(
    system_prompt=selector_system_prompt(JOB_REQUIREMENTS),
    model=MODEL,
    max_turns=2,
    output_format={"type": "json_schema", "schema": SELECTOR_SCHEMA},
)


async def select_pipeline(candidate: dict) -> dict | None:
    result = None
    async for message in query(prompt=f"Resume:\n{candidate['resume']}", options=SELECTOR_OPTIONS):
        log_message(message)
        if type(message).__name__ == "ResultMessage":
            result = message.structured_output
    return result


# CONCETTO 2 (CONCETTI.md): gli spoke sono GLI STESSI di optimal.py; il
# catalogo in pipelines.py decide solo quali lanciare e in che ordine.
SPOKES = {
    "keyword": keyword_scanner,
    "deep": deep_evaluator,
    "red_flags": red_flag_detector,
}


# CONCETTO 4-6 (CONCETTI.md): selezione -> validazione -> esecuzione della
# pipeline scelta (con arresto anticipato ed eventuale escalation, tutto in
# pipelines.py) -> aggregazione in codice puro (scoring.py).
async def select_and_screen(candidate: dict) -> dict:
    selection = await select_pipeline(candidate)
    name = resolve_pipeline(selection)
    outcome = await run_pipeline(name, candidate, SPOKES, REQUIRED_SKILLS)
    r = outcome["results"]
    return {
        "selection": selection,
        "pipeline": name,
        "fell_back": name == DEFAULT_PIPELINE and (selection or {}).get("pipeline") != DEFAULT_PIPELINE,
        "results": r,
        "escalated": outcome["escalated"],
        "calls": outcome["calls"] + 1,  # +1: la chiamata del selector
        "score": aggregate_selected(REQUIRED_SKILLS, r["keyword"], r["deep"], r["red_flags"]),
    }


async def run() -> None:
    total_calls = 0
    for candidate in CANDIDATES:
        out = await select_and_screen(candidate)
        total_calls += out["calls"]
        sel = out["selection"] or {}
        print(f"\n--- {candidate['name']} ---")
        print(f"segnali osservati: {sel.get('signals')}")
        print(f"pipeline scelta: {out['pipeline']} — {sel.get('rationale')}")
        if out["fell_back"]:
            print("  (scelta non valida: ripiego sul default)")
        if out["escalated"]:
            print("  ESCALATION: la pipeline scelta era troppo leggera, spoke mancanti completati")
        print(f"chiamate a Claude: {out['calls']} (1 selector + {out['calls'] - 1} spoke)")
        print(f"decisione (codice puro): {out['score']}")
    always_full = len(CANDIDATES) * 3
    print(f"\nTOTALE: {total_calls} chiamate (sempre full_screening: {always_full}, senza selector)")


if __name__ == "__main__":
    configure_logging()
    asyncio.run(run())
