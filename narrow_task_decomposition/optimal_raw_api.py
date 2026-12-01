"""Stessa demo di optimal.py (keyword_scanner -> routing -> deep_evaluator +
red_flag_detector in parallelo -> aggregate_score), ma con l'API Anthropic
"raw" (pacchetto `anthropic`) invece del Claude Agent SDK.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella, sezione 7
(confronto SDK vs API raw). I commenti qui sotto sono numerati
(CONCETTO 12, ...) e proseguono la numerazione locale del task
(CONCETTO 1-11, tra optimal.py e too_narrow.py).

Ogni spoke qui è una singola chiamata sincrona nel contenuto (nessun ciclo
tool_use -> tool_result: come classify() in
decision_making/code_driven_example_raw_api.py, il tool forzato serve solo
da contenitore tipizzato per l'output strutturato, non viene mai eseguito
davvero) — ma il CLIENT è `anthropic.AsyncAnthropic`, non quello sincrono,
perché deep_evaluator e red_flag_detector devono girare in parallelo con
asyncio.gather quando il routing lo richiede (stesso motivo di
multi_agent_orchestration_parallel/main_raw_api.py, CONCETTO 10 di
quel task).

Richiede ANTHROPIC_API_KEY nell'ambiente: a differenza del Claude Agent
SDK (che riusa la sessione della CLI `claude` già autenticata), il
pacchetto `anthropic` grezzo non eredita quella sessione.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import anthropic

from shared import raw_api_logger

# CONCETTO 12 (CONCETTI.md): importato, non duplicato — stessa funzione di
# optimal.py, così la stessa identica decisione vale indipendentemente da
# quale dei due script ha prodotto i giudizi dei singoli spoke. Vedi
# scoring.py per il perché questo modulo, a differenza dei dati di
# dominio sotto, non segue la convenzione abituale di duplicazione.
from scoring import aggregate_score

MODEL = "claude-haiku-4-5"

# Duplicati volutamente rispetto a optimal.py (non importati): stessa
# convenzione di dati di dominio vista in tutto il resto del repository.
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


async def route_and_screen(client: anthropic.AsyncAnthropic, candidate: dict) -> dict:
    keyword_result = await keyword_scanner(client, candidate)
    found = keyword_result["skills_found"]
    skills_ratio = len(found) / len(REQUIRED_SKILLS)

    if skills_ratio < 0.5:
        return {
            "keyword": keyword_result,
            "deep": None,
            "red_flags": None,
            "calls": 1,
            "score": aggregate_score(REQUIRED_SKILLS, keyword_result),
        }

    # CONCETTO 12 (CONCETTI.md): stesso principio di asyncio.gather in
    # optimal.py (CONCETTO 6) — qui è l'UNICA via per ottenere concorrenza
    # reale: `anthropic.AsyncAnthropic` è un client HTTP asincrono, quindi
    # le due create() lanciate insieme viaggiano davvero in parallelo sulla
    # rete.
    deep_result, red_flag_result = await asyncio.gather(
        deep_evaluator(client, candidate), red_flag_detector(client, candidate)
    )
    return {
        "keyword": keyword_result,
        "deep": deep_result,
        "red_flags": red_flag_result,
        "calls": 3,
        "score": aggregate_score(REQUIRED_SKILLS, keyword_result, deep_result, red_flag_result),
    }


async def run() -> None:
    client = anthropic.AsyncAnthropic()
    for candidate in CANDIDATES:
        outcome = await route_and_screen(client, candidate)
        print(f"\n--- {candidate['name']} ---")
        print(f"chiamate a Claude: {outcome['calls']}")
        print(f"keyword_scanner: {outcome['keyword']}")
        if outcome["deep"] is not None:
            print(f"deep_evaluator: {outcome['deep']}")
            print(f"red_flag_detector: {outcome['red_flags']}")
        print(f"decisione (Hub, codice puro): {outcome['score']}")


if __name__ == "__main__":
    raw_api_logger.configure_logging()
    asyncio.run(run())
