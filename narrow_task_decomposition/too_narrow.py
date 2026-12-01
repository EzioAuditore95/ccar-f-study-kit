"""Screener di job application, architettura Hub & Spoke — versione TROPPO
GRANULARE (too narrow task decomposition).

Stesso scenario di `optimal.py` (stessi 4 candidati, stesso
JOB_REQUIREMENTS, duplicati byte-per-byte per rendere il confronto
significativo — vedi CONCETTI.md, sezione 6), ma con TRE errori di
decomposizione, uno per ciascun confine di spoke toccato. Guida ai
concetti: vedi CONCETTI.md nella stessa cartella, sezioni 2-4. I commenti
qui sotto sono numerati (CONCETTO 8, ...) e proseguono la numerazione di
`optimal.py` (CONCETTO 1-7).

I tre errori, in sintesi (dettaglio nel CONCETTI.md, sezioni 2-4):
1. L'Hub fa fan-out FISSO: chiama sempre tutti e 4 gli spoke, anche
   quando il primo (`keyword_scanner`) ha già un gap di skill decisivo —
   nessun vero routing (CONCETTO 9, CONCETTI.md sezione 2).
2. `deep_evaluator` è spezzato in due spoke indipendenti
   (`experience_evaluator` e `seniority_evaluator`) che devono giudicare
   la stessa cosa (la seniority) senza vedersi a vicenda — su un
   candidato con titolo di lavoro fuorviante, producono giudizi che
   possono contraddirsi, e l'Hub non ha modo di arbitrarli (CONCETTO 10,
   CONCETTI.md sezione 3).
3. L'aggregazione finale è un QUINTO spoke (`score_aggregator`), una
   chiamata a Claude per un compito puramente meccanico — combinare
   output già strutturati con una soglia — che in `optimal.py` è invece
   codice puro (CONCETTO 11, CONCETTI.md sezione 4).

Richiede che la CLI di Claude Code sia autenticata: riusa le credenziali
già configurate; non serve ANTHROPIC_API_KEY se sei già loggato.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from claude_agent_sdk import ClaudeAgentOptions, query

from shared.message_logger import configure_logging, log_message

MODEL = "claude-haiku-4-5"

# Stessi dati di optimal.py, duplicati (non importati) per la consueta
# convenzione di questo repository sui dati di dominio — vedi optimal.py,
# CONCETTO 1.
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

# CONCETTO 8 (CONCETTI.md): keyword_scanner e red_flag_detector restano
# IDENTICI a optimal.py: non ogni confine di spoke è sbagliato in questa
# versione — è un punto deliberato. "Troppo granulare" descrive tre
# confini specifici (CONCETTO 9, 10, 11), non l'intera architettura: se
# lo fosse, il confronto con optimal.py non isolerebbe nulla.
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
    "literal keyword matches. Do not evaluate experience level, seniority, "
    "or anything else — only which required skills are present or "
    "missing."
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


# CONCETTO 10 (CONCETTI.md): deep_evaluator spezzato in due spoke
# "a singola responsabilità" presi alla lettera — uno per gli anni, uno
# per la seniority. Il problema: seniority_evaluator vede SOLO il
# curriculum, ma è istruito a fidarsi soprattutto dei titoli di lavoro
# (l'euristica più economica, e quindi quella che un prompt "a
# responsabilità stretta" tende a suggerire quando gli si nega il
# contesto per fare di meglio) — su Giulia Conti (titolo invariato,
# scope reale ben oltre il titolo) questo produce un giudizio diverso da
# experience_evaluator, e nessuno dei due spoke lo sa.
EXPERIENCE_SCHEMA = {
    "type": "object",
    "properties": {
        "years_experience": {"type": "number"},
        "years_meets_minimum": {"type": "boolean"},
    },
    "required": ["years_experience", "years_meets_minimum"],
    "additionalProperties": False,
}

EXPERIENCE_SYSTEM_PROMPT = (
    f"You are an experience-length specialist for a "
    f"'{JOB_REQUIREMENTS['title']}' role (minimum "
    f"{JOB_REQUIREMENTS['min_years_experience']} years expected). Given a "
    "resume, extract the total years of relevant experience and whether "
    "it meets the minimum. Only years — not seniority, skills, or red "
    "flags."
)

EXPERIENCE_OPTIONS = ClaudeAgentOptions(
    system_prompt=EXPERIENCE_SYSTEM_PROMPT,
    model=MODEL,
    max_turns=2,
    output_format={"type": "json_schema", "schema": EXPERIENCE_SCHEMA},
)


async def experience_evaluator(candidate: dict) -> dict:
    prompt = f"Resume:\n{candidate['resume']}"
    result = None
    async for message in query(prompt=prompt, options=EXPERIENCE_OPTIONS):
        log_message(message)
        if type(message).__name__ == "ResultMessage":
            result = message.structured_output
    if result is None:
        raise RuntimeError("experience_evaluator: nessun ResultMessage ricevuto.")
    return result


SENIORITY_SCHEMA = {
    "type": "object",
    "properties": {
        "seniority_level": {"type": "string", "enum": ["junior", "mid", "senior"]},
    },
    "required": ["seniority_level"],
    "additionalProperties": False,
}

# Nota il framing: "based primarily on job title" — non per malizia, ma
# perché è la responsabilità più stretta e meccanica che si può dare a
# QUESTO spoke isolato dal resto del giudizio (senza gli anni, senza sapere
# cosa ha già concluso experience_evaluator). È il punto del CONCETTO 10:
# la narrowness del prompt è conseguenza diretta della narrowness del
# confine di responsabilità, non un errore di scrittura a parte.
SENIORITY_SYSTEM_PROMPT = (
    "You are a seniority-level specialist. Given a resume, determine the "
    "candidate's seniority level based primarily on their job titles. "
    "Only seniority level — not years of experience, skills, or red "
    "flags."
)

SENIORITY_OPTIONS = ClaudeAgentOptions(
    system_prompt=SENIORITY_SYSTEM_PROMPT,
    model=MODEL,
    max_turns=2,
    output_format={"type": "json_schema", "schema": SENIORITY_SCHEMA},
)


async def seniority_evaluator(candidate: dict) -> dict:
    prompt = f"Resume:\n{candidate['resume']}"
    result = None
    async for message in query(prompt=prompt, options=SENIORITY_OPTIONS):
        log_message(message)
        if type(message).__name__ == "ResultMessage":
            result = message.structured_output
    if result is None:
        raise RuntimeError("seniority_evaluator: nessun ResultMessage ricevuto.")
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
    "unexplained employment gaps, inconsistent or implausible dates, "
    "vague or unverifiable claims — and how they correlate with each "
    "other across the whole timeline. Do not evaluate skills or "
    "seniority — only concerning signals."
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


# CONCETTO 11 (CONCETTI.md): score_aggregator è un QUINTO spoke — una
# chiamata a Claude che riceve i tre risultati già strutturati come testo
# e deve "combinarli" in una decisione finale. Confronta con
# aggregate_score() in optimal.py (CONCETTO 7): stesso identico problema
# logico (soglie su valori già noti), risolto lì con codice puro e qui
# con un'inferenza del modello — più lenta, più costosa, e non garantita
# a produrre la STESSA decisione a parità di input tra un'esecuzione e
# l'altra (non testabile offline: vedi CONCETTI.md, sezione 4, e il
# confronto con test_optimal.py).
SCORE_SCHEMA = {
    "type": "object",
    "properties": {
        "decision": {"type": "string", "enum": ["reject", "interview", "strong_match"]},
        "rationale": {"type": "string"},
    },
    "required": ["decision", "rationale"],
    "additionalProperties": False,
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

SCORE_OPTIONS = ClaudeAgentOptions(
    system_prompt=SCORE_SYSTEM_PROMPT,
    model=MODEL,
    max_turns=2,
    output_format={"type": "json_schema", "schema": SCORE_SCHEMA},
)


async def score_aggregator(
    keyword: dict, experience: dict, seniority: dict, red_flags: dict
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
    result = None
    async for message in query(prompt=prompt, options=SCORE_OPTIONS):
        log_message(message)
        if type(message).__name__ == "ResultMessage":
            result = message.structured_output
    if result is None:
        raise RuntimeError("score_aggregator: nessun ResultMessage ricevuto.")
    return result


# CONCETTO 9 (CONCETTI.md): l'Hub qui NON fa routing — chiama sempre tutti
# e quattro gli spoke, nello stesso ordine, indipendentemente da quanto sia
# già chiaro il risultato dopo keyword_scanner. Confronta con
# route_and_screen() in optimal.py (CONCETTO 3): lì, su Marco Bianchi (che
# manca di 3 skill su 4), la funzione ritorna dopo UNA sola chiamata; qui
# ne fa comunque quattro. "Hub" nel nome, ma senza una vera decisione di
# routing a giustificarlo.
async def screen_candidate(candidate: dict) -> dict:
    keyword_result, experience_result, seniority_result, red_flag_result = (
        await asyncio.gather(
            keyword_scanner(candidate),
            experience_evaluator(candidate),
            seniority_evaluator(candidate),
            red_flag_detector(candidate),
        )
    )
    score = await score_aggregator(
        keyword_result, experience_result, seniority_result, red_flag_result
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
    for candidate in CANDIDATES:
        outcome = await screen_candidate(candidate)
        print(f"\n--- {candidate['name']} ---")
        print(f"chiamate a Claude: {outcome['calls']}")
        print(f"keyword_scanner: {outcome['keyword']}")
        print(f"experience_evaluator: {outcome['experience']}")
        print(f"seniority_evaluator: {outcome['seniority']}")
        print(f"red_flag_detector: {outcome['red_flags']}")
        print(f"decisione (score_aggregator, quinto spoke): {outcome['score']}")


if __name__ == "__main__":
    configure_logging()
    asyncio.run(run())
