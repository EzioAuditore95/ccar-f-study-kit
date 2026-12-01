"""Dynamic selection — versione API Anthropic raw (pacchetto `anthropic`).

Gemello di `dynamic_selection.py`: stesso selector, stesso catalogo di
pipeline (`pipelines.py`, importato), stessa aggregazione (`scoring.py`).
Cambia solo il meccanismo con cui si chiama Claude: ogni chiamata è un
`client.messages.create()` con tool forzato (`tool_choice`) usato come
contenitore dell'output strutturato — il tool non viene mai eseguito, quindi
non esiste alcun ciclo `tool_use` -> `tool_result`. Guida ai concetti:
CONCETTI.md, sezione 8 (confronto SDK vs API raw).

Richiede ANTHROPIC_API_KEY nell'ambiente: a differenza del Claude Agent SDK
(che riusa la sessione della CLI `claude`), il pacchetto `anthropic` non
eredita quella sessione.
"""

import asyncio
import sys
from functools import partial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import anthropic

from shared import raw_api_logger
from pipelines import (
    DEFAULT_PIPELINE,
    SELECTOR_SCHEMA,
    resolve_pipeline,
    run_pipeline,
    selector_system_prompt,
)
from scoring import aggregate_selected

MODEL = "claude-haiku-4-5"

# Duplicati volutamente rispetto a dynamic_selection.py (convenzione dei
# dati di dominio): stessi 4 candidati, stesso annuncio.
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

KEYWORD_TOOL = {
    "name": "record_skill_match",
    "description": "Record which required skills the candidate genuinely demonstrates.",
    "input_schema": {
        "type": "object",
        "properties": {
            "skills_found": {"type": "array", "items": {"type": "string", "enum": REQUIRED_SKILLS}},
            "skills_missing": {"type": "array", "items": {"type": "string", "enum": REQUIRED_SKILLS}},
        },
        "required": ["skills_found", "skills_missing"],
    },
}

KEYWORD_SYSTEM_PROMPT = (
    "You are a resume skill-matching specialist. Given a resume and a list "
    "of required skills, decide which required skills the candidate "
    "genuinely demonstrates — look at what they actually did, not just "
    "literal keyword matches. Do not evaluate experience level, seniority, "
    "or anything else — only which required skills are present or "
    "missing."
)


async def keyword_scanner(client: anthropic.AsyncAnthropic, candidate: dict) -> dict:
    response = await client.messages.create(
        model=MODEL,
        max_tokens=300,
        system=KEYWORD_SYSTEM_PROMPT,
        tools=[KEYWORD_TOOL],
        tool_choice={"type": "tool", "name": "record_skill_match"},
        messages=[{
            "role": "user",
            "content": f"Required skills: {', '.join(REQUIRED_SKILLS)}\n\nResume:\n{candidate['resume']}",
        }],
    )
    raw_api_logger.log_response(response, turn=1)
    tool_use_block = next(block for block in response.content if block.type == "tool_use")
    return tool_use_block.input


DEEP_EVAL_TOOL = {
    "name": "record_seniority_fit",
    "description": "Record the candidate's experience and seniority fit for the role.",
    "input_schema": {
        "type": "object",
        "properties": {
            "years_experience": {"type": "number"},
            "seniority_match": {"type": "string", "enum": ["below", "meets", "exceeds"]},
            "rationale": {"type": "string"},
        },
        "required": ["years_experience", "seniority_match", "rationale"],
    },
}

DEEP_EVAL_SYSTEM_PROMPT = (
    f"You are a seniority-fit specialist for a '{JOB_REQUIREMENTS['title']}' "
    f"role (minimum {JOB_REQUIREMENTS['min_years_experience']} years "
    "experience expected). Given a resume, judge years of experience AND "
    "seniority fit TOGETHER, as one judgment: job titles alone are not "
    "reliable evidence of seniority — weigh the actual scope and "
    "responsibilities described at least as much as the title. Do not "
    "evaluate skills or red flags — only experience and seniority fit."
)


async def deep_evaluator(client: anthropic.AsyncAnthropic, candidate: dict) -> dict:
    response = await client.messages.create(
        model=MODEL,
        max_tokens=300,
        system=DEEP_EVAL_SYSTEM_PROMPT,
        tools=[DEEP_EVAL_TOOL],
        tool_choice={"type": "tool", "name": "record_seniority_fit"},
        messages=[{"role": "user", "content": f"Resume:\n{candidate['resume']}"}],
    )
    raw_api_logger.log_response(response, turn=1)
    tool_use_block = next(block for block in response.content if block.type == "tool_use")
    return tool_use_block.input


RED_FLAG_TOOL = {
    "name": "record_red_flags",
    "description": "Record concerning signals found in the candidate's resume timeline.",
    "input_schema": {
        "type": "object",
        "properties": {
            "red_flags": {"type": "array", "items": {"type": "string"}},
            "severity": {"type": "string", "enum": ["none", "low", "high"]},
        },
        "required": ["red_flags", "severity"],
    },
}

RED_FLAG_SYSTEM_PROMPT = (
    "You are a red-flag detection specialist reviewing a candidate's full "
    "resume timeline. Identify concerning signals — job-hopping, "
    "unexplained employment gaps, inconsistent or implausible dates, "
    "vague or unverifiable claims — and how they correlate with each "
    "other across the whole timeline. Do not evaluate skills or "
    "seniority — only concerning signals."
)


async def red_flag_detector(client: anthropic.AsyncAnthropic, candidate: dict) -> dict:
    response = await client.messages.create(
        model=MODEL,
        max_tokens=400,
        system=RED_FLAG_SYSTEM_PROMPT,
        tools=[RED_FLAG_TOOL],
        tool_choice={"type": "tool", "name": "record_red_flags"},
        messages=[{"role": "user", "content": f"Resume:\n{candidate['resume']}"}],
    )
    raw_api_logger.log_response(response, turn=1)
    tool_use_block = next(block for block in response.content if block.type == "tool_use")
    return tool_use_block.input


# CONCETTO 3 (CONCETTI.md): il SELECTOR, versione raw. Lo schema condiviso
# (`SELECTOR_SCHEMA`, con l'enum chiuso sui nomi delle pipeline) diventa
# l'`input_schema` di un tool forzato: Claude è obbligato a "chiamarlo",
# quindi la risposta è sempre un JSON conforme.
SELECTOR_TOOL = {
    "name": "select_pipeline",
    "description": "Record which screening pipeline to run for this resume.",
    "input_schema": SELECTOR_SCHEMA,
}


async def select_pipeline(client: anthropic.AsyncAnthropic, candidate: dict) -> dict | None:
    response = await client.messages.create(
        model=MODEL,
        max_tokens=500,
        system=selector_system_prompt(JOB_REQUIREMENTS),
        tools=[SELECTOR_TOOL],
        tool_choice={"type": "tool", "name": "select_pipeline"},
        messages=[{"role": "user", "content": f"Resume:\n{candidate['resume']}"}],
    )
    raw_api_logger.log_response(response, turn=1)
    block = next((b for b in response.content if b.type == "tool_use"), None)
    return block.input if block else None


# CONCETTO 4-6 (CONCETTI.md): identico a dynamic_selection.py. Gli spoke
# raw prendono `client` come primo argomento: `partial` lo lega, così
# l'esecutore condiviso vede la stessa firma `candidate -> dict`.
async def select_and_screen(client: anthropic.AsyncAnthropic, candidate: dict) -> dict:
    spokes = {
        "keyword": partial(keyword_scanner, client),
        "deep": partial(deep_evaluator, client),
        "red_flags": partial(red_flag_detector, client),
    }
    selection = await select_pipeline(client, candidate)
    name = resolve_pipeline(selection)
    outcome = await run_pipeline(name, candidate, spokes, REQUIRED_SKILLS)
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
    client = anthropic.AsyncAnthropic()
    total_calls = 0
    for candidate in CANDIDATES:
        out = await select_and_screen(client, candidate)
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
    raw_api_logger.configure_logging()
    asyncio.run(run())
