"""Screener di job application, architettura Hub & Spoke — versione OTTIMALE.

Confronto diretto con `too_narrow.py`: stesso scenario (screening di un
candidato contro un annuncio di lavoro), stessi 4 candidati di esempio,
stesso Hub concettuale (routing + aggregazione) — ma con una decomposizione
in spoke calibrata sulla vera unità di giudizio, invece che sulla lista di
"cose da controllare" presa alla lettera. Guida ai concetti: vedi
CONCETTI.md nella stessa cartella. I commenti qui sotto sono numerati
(CONCETTO 1, 2, ...) e sono locali a questo task.

Tre spoke, ciascuno un singolo giudizio che richiede davvero un modello
(non un controllo meccanico):
- `keyword_scanner` — le skill richieste sono presenti, anche quando non
  compaiono con le stesse parole del curriculum (equivalenza semantica,
  non solo substring match)
- `deep_evaluator` — fit di esperienza E seniority, come UN SOLO giudizio
  (le due cose si leggono insieme, non in isolamento — vedi CONCETTI.md,
  sezione 3)
- `red_flag_detector` — segnali preoccupanti, letti sull'intera timeline
  del candidato (correlazione tra eventi, non singoli fatti isolati)

L'Hub fa due cose, ed entrambe sono CODICE, non un'altra chiamata a
Claude:
- `route_and_screen()` decide QUANTI spoke servono davvero (short-circuit
  su un gap di skill già decisivo — CONCETTO 3)
- `aggregate_score()` combina i risultati strutturati in una decisione
  finale, in modo deterministico e testabile offline (CONCETTO 7)

Richiede che la CLI di Claude Code sia autenticata: riusa le credenziali
già configurate; non serve ANTHROPIC_API_KEY se sei già loggato.
"""

import asyncio
import sys
from pathlib import Path

# necessario per trovare shared/ nella root del repo, indipendentemente
# dalla cwd da cui viene lanciato lo script
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from claude_agent_sdk import ClaudeAgentOptions, query

from shared.message_logger import configure_logging, log_message
from scoring import aggregate_score

MODEL = "claude-haiku-4-5"

# CONCETTO 1 (CONCETTI.md): lo scenario e i dati di dominio. Quattro
# candidati scelti per illustrare quattro esiti diversi del pipeline:
# Elena (match forte, nessun problema), Marco (skill mancanti -> reject
# immediato in fase di routing), Giulia (titolo di lavoro fuorviante:
# serve UN giudizio unico che legga esperienza e seniority insieme),
# Luca (skill e anni a posto, ma segnali preoccupanti correlati sulla
# timeline). Duplicati byte-per-byte in tutti e 4 gli script di questo
# task (anche in too_narrow*.py): è l'unico modo per rendere il
# confronto ottimale/troppo-granulare significativo — vedi CONCETTI.md,
# nota sulla convenzione dei dati di dominio.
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

# CONCETTO 2 (CONCETTI.md): keyword_scanner resta uno SPOKE (una chiamata a
# Claude), non una funzione di string-matching, perché il giudizio non è
# meccanico: un curriculum può dimostrare una skill richiesta senza usarne
# la parola esatta ("event-driven architecture on AWS" conta come
# "distributed systems" + "AWS" anche senza quelle due parole letterali).
# È il confine opposto rispetto allo score_aggregator di too_narrow.py
# (CONCETTO 11): lì il giudizio ERA meccanico, e la chiamata a Claude era
# lo spreco.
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


# CONCETTO 4 (CONCETTI.md): deep_evaluator valuta esperienza E seniority
# INSIEME, con UN SOLO giudizio — non due chiamate separate (confronta con
# experience_evaluator/seniority_evaluator in too_narrow.py, CONCETTO 10).
# Il motivo è che le due cose non sono indipendenti: gli anni contano solo
# in relazione a cosa il candidato ha effettivamente fatto in quegli anni.
# Un titolo di lavoro invariato (Giulia Conti) non basta a stabilire la
# seniority da solo — va letto insieme allo scope reale descritto nel
# curriculum, che è esattamente ciò che questo spoke ha a disposizione.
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


# CONCETTO 5 (CONCETTI.md): red_flag_detector vede l'INTERO curriculum in
# un colpo solo, non un fatto alla volta — è così che riesce a correlare
# segnali deboli separati (job-hopping + un gap non spiegato + una data di
# certificazione impossibile, nel caso di Luca Ferri) in un giudizio di
# severità unico. Frammentarlo in "gap_detector"/"job_hopping_detector"
# separati romperebbe esattamente questa correlazione — non è nel codice
# di questo task, ma è discusso in CONCETTI.md, sezione 3, come lo stesso
# principio applicato a un secondo possibile spoke.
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


# CONCETTO 7 (CONCETTI.md): l'aggregazione è CODICE PURO — nessuna
# chiamata a Claude — ed è IMPORTATA da scoring.py, non definita qui: la
# stessa, identica funzione deve valere anche per optimal_raw_api.py (vedi
# scoring.py per il perché di questa scelta, diversa dalla convenzione
# solita di duplicare). È qui, non in un quarto spoke, che vive la
# responsabilità di aggregazione dell'Hub (vedi lo scenario dell'utente:
# "Hub... si occupa delle decisioni di routing e di aggregazione").
# Combinare 2-3 giudizi già strutturati con una soglia non richiede
# comprensione del linguaggio naturale: è lo stesso principio di
# decision_tree.py in decision_making/ e di route_and_execute() in
# multi_agent_orchestration_parallel/ — deterministico, testabile offline,
# senza bisogno di una sessione Claude per verificarlo (vedi test_optimal.py).


# CONCETTO 6 (CONCETTI.md): quando serve procedere oltre lo screening delle
# skill, deep_evaluator e red_flag_detector sono INDIPENDENTI l'uno
# dall'altro (giudicano cose diverse sullo stesso curriculum) — girano in
# PARALLELO con asyncio.gather, stesso principio di run_domain_worker() in
# multi_agent_orchestration_parallel/main.py.
async def route_and_screen(candidate: dict) -> dict:
    keyword_result = await keyword_scanner(candidate)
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

    deep_result, red_flag_result = await asyncio.gather(
        deep_evaluator(candidate), red_flag_detector(candidate)
    )
    return {
        "keyword": keyword_result,
        "deep": deep_result,
        "red_flags": red_flag_result,
        "calls": 3,
        "score": aggregate_score(REQUIRED_SKILLS, keyword_result, deep_result, red_flag_result),
    }


async def run() -> None:
    for candidate in CANDIDATES:
        outcome = await route_and_screen(candidate)
        print(f"\n--- {candidate['name']} ---")
        print(f"chiamate a Claude: {outcome['calls']}")
        print(f"keyword_scanner: {outcome['keyword']}")
        if outcome["deep"] is not None:
            print(f"deep_evaluator: {outcome['deep']}")
            print(f"red_flag_detector: {outcome['red_flags']}")
        print(f"decisione (Hub, codice puro): {outcome['score']}")


if __name__ == "__main__":
    configure_logging()
    asyncio.run(run())
