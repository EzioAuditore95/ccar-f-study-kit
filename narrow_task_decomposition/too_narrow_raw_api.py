"""Stessa demo di too_narrow.py (fan-out fisso su 4 spoke + score_aggregator
come quinto spoke), ma con l'API Anthropic "raw" invece del Claude Agent
SDK.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella, sezione 7
(confronto SDK vs API raw). I commenti qui sotto proseguono la
numerazione locale del task (CONCETTO 1-12, tra optimal.py, too_narrow.py
e optimal_raw_api.py).

Richiede ANTHROPIC_API_KEY nell'ambiente: a differenza del Claude Agent
SDK, il pacchetto `anthropic` grezzo non eredita la sessione della CLI
`claude`.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import anthropic

from shared import raw_api_logger

MODEL = "claude-haiku-4-5"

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


EXPERIENCE_TOOL = {
    "name": "record_experience",
    "description": "Record years of relevant experience.",
    "input_schema": {
        "type": "object",
        "properties": {
            "years_experience": {"type": "number"},
            "years_meets_minimum": {"type": "boolean"},
        },
        "required": ["years_experience", "years_meets_minimum"],
    },
}

EXPERIENCE_SYSTEM_PROMPT = (
    f"You are an experience-length specialist for a "
    f"'{JOB_REQUIREMENTS['title']}' role (minimum "
    f"{JOB_REQUIREMENTS['min_years_experience']} years expected). Given a "
    "resume, extract the total years of relevant experience and whether "
    "it meets the minimum. Only years — not seniority, skills, or red "
    "flags."
)


async def experience_evaluator(client: anthropic.AsyncAnthropic, candidate: dict) -> dict:
    response = await client.messages.create(
        model=MODEL,
        max_tokens=200,
        system=EXPERIENCE_SYSTEM_PROMPT,
        tools=[EXPERIENCE_TOOL],
        tool_choice={"type": "tool", "name": "record_experience"},
        messages=[{"role": "user", "content": f"Resume:\n{candidate['resume']}"}],
    )
    raw_api_logger.log_response(response, turn=1)
    tool_use_block = next(block for block in response.content if block.type == "tool_use")
    return tool_use_block.input


SENIORITY_TOOL = {
    "name": "record_seniority_level",
    "description": "Record the candidate's seniority level.",
    "input_schema": {
        "type": "object",
        "properties": {
            "seniority_level": {"type": "string", "enum": ["junior", "mid", "senior"]},
        },
        "required": ["seniority_level"],
    },
}

# CONCETTO 13 (CONCETTI.md): stesso framing "based primarily on job title"
# di too_narrow.py (CONCETTO 10) — conseguenza diretta di aver spezzato il
# giudizio di seniority da quello di esperienza, non un dettaglio a parte
# di questo script gemello.
SENIORITY_SYSTEM_PROMPT = (
    "You are a seniority-level specialist. Given a resume, determine the "
    "candidate's seniority level based primarily on their job titles. "
    "Only seniority level — not years of experience, skills, or red "
    "flags."
)


async def seniority_evaluator(client: anthropic.AsyncAnthropic, candidate: dict) -> dict:
    response = await client.messages.create(
        model=MODEL,
        max_tokens=200,
        system=SENIORITY_SYSTEM_PROMPT,
        tools=[SENIORITY_TOOL],
        tool_choice={"type": "tool", "name": "record_seniority_level"},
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


SCORE_TOOL = {
    "name": "record_final_decision",
    "description": "Combine the four findings into one final hiring decision.",
    "input_schema": {
        "type": "object",
        "properties": {
            "decision": {"type": "string", "enum": ["reject", "interview", "strong_match"]},
            "rationale": {"type": "string"},
        },
        "required": ["decision", "rationale"],
    },
}

SCORE_SYSTEM_PROMPT = (
    "You are the final decision specialist for a job application "
    "screener. You receive four already-computed findings about a "
    "candidate (skills found/missing, years of experience, seniority "
    "level, and red flags with severity). Combine them into one final "
    "decision — reject / interview / strong_match — with a short "
    "rationale. Treat a high-severity red flag or a large skill gap as "
    "disqualifying."
)


# CONCETTO 13 (CONCETTI.md): score_aggregator qui, come in too_narrow.py
# (CONCETTO 11), è una chiamata a Claude — non una funzione importata da
# scoring.py. Confronta con optimal_raw_api.py, che invece IMPORTA
# aggregate_score(): stesso confronto ottimale/troppo-granulare del task,
# riprodotto identico sul lato API raw.
async def score_aggregator(
    client: anthropic.AsyncAnthropic,
    keyword: dict,
    experience: dict,
    seniority: dict,
    red_flags: dict,
) -> dict:
    prompt = (
        f"skills_found: {keyword['skills_found']}\n"
        f"skills_missing: {keyword['skills_missing']}\n"
        f"years_experience: {experience['years_experience']}\n"
        f"years_meets_minimum: {experience['years_meets_minimum']}\n"
        f"seniority_level: {seniority['seniority_level']}\n"
        f"red_flags: {red_flags['red_flags']}\n"
        f"severity: {red_flags['severity']}"
    )
    response = await client.messages.create(
        model=MODEL,
        max_tokens=300,
        system=SCORE_SYSTEM_PROMPT,
        tools=[SCORE_TOOL],
        tool_choice={"type": "tool", "name": "record_final_decision"},
        messages=[{"role": "user", "content": prompt}],
    )
    raw_api_logger.log_response(response, turn=1)
    tool_use_block = next(block for block in response.content if block.type == "tool_use")
    return tool_use_block.input


async def screen_candidate(client: anthropic.AsyncAnthropic, candidate: dict) -> dict:
    keyword_result, experience_result, seniority_result, red_flag_result = (
        await asyncio.gather(
            keyword_scanner(client, candidate),
            experience_evaluator(client, candidate),
            seniority_evaluator(client, candidate),
            red_flag_detector(client, candidate),
        )
    )
    score = await score_aggregator(
        client, keyword_result, experience_result, seniority_result, red_flag_result
    )
    return {
        "keyword": keyword_result,
        "experience": experience_result,
        "seniority": seniority_result,
        "red_flags": red_flag_result,
        "calls": 5,
        "score": score,
    }


async def run() -> None:
    client = anthropic.AsyncAnthropic()
    for candidate in CANDIDATES:
        outcome = await screen_candidate(client, candidate)
        print(f"\n--- {candidate['name']} ---")
        print(f"chiamate a Claude: {outcome['calls']}")
        print(f"keyword_scanner: {outcome['keyword']}")
        print(f"experience_evaluator: {outcome['experience']}")
        print(f"seniority_evaluator: {outcome['seniority']}")
        print(f"red_flag_detector: {outcome['red_flags']}")
        print(f"decisione (score_aggregator, quinto spoke): {outcome['score']}")


if __name__ == "__main__":
    raw_api_logger.configure_logging()
    asyncio.run(run())
