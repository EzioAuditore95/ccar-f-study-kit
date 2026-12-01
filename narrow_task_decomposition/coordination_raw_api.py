"""Meccanica condivisa della TERZA variante di questo task, lato API
Anthropic "raw" — gemello di `coordination_sdk.py`. Guida ai concetti:
vedi CONCETTI.md nella stessa cartella, sezione 12 (confronto SDK vs API
raw) e sezione 10+ per il design della variante. I commenti qui sotto
proseguono la numerazione locale (CONCETTO 16, ...).

CONCETTO 16 (CONCETTI.md): qui il ciclo agentico del coordinator va
scritto a mano, un turno alla volta — non c'è query() a gestirlo. Il
coordinator ha DUE tool disponibili con tool_choice="auto" (non forzato:
a ogni turno può scegliere `delegate_to_specialist`, `record_final_decision`,
o teoricamente nessuno dei due), e il ciclo continua finché non arriva un
tool_use su record_final_decision — non finché stop_reason smette di
essere "tool_use" come negli altri task raw di questo repository, perché
qui il modello potrebbe chiamare più tool nello stesso turno o continuare
a delegare per molti turni: il segnale di arresto è quel tool specifico,
non la semplice presenza di tool_use.

Richiede ANTHROPIC_API_KEY nell'ambiente: a differenza del Claude Agent
SDK, il pacchetto `anthropic` grezzo non eredita la sessione della CLI
`claude`.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import anthropic

from shared import raw_api_logger

MODEL = "claude-haiku-4-5"

# Stesso backstop di optimal.py e too_narrow.py — meccanismo di sicurezza,
# non condizione di uscita primaria (quella è la chiamata a
# record_final_decision, vedi run_candidate() sotto).
COORDINATOR_MAX_TURNS = 20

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

DELEGATE_TOOL = {
    "name": "delegate_to_specialist",
    "description": (
        "Delegate evaluation of one aspect of the candidate to a specialist. "
        "The specialist reads the full resume and returns findings on the "
        "focus you give it."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "focus": {"type": "string", "description": "What the specialist should evaluate."},
        },
        "required": ["focus"],
    },
}

RECORD_DECISION_TOOL = {
    "name": "record_final_decision",
    "description": (
        "Record your final hiring decision for this candidate, once you "
        "have gathered enough specialist findings."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "decision": {"type": "string", "enum": ["reject", "interview", "strong_match"]},
            "rationale": {"type": "string"},
        },
        "required": ["decision", "rationale"],
    },
}

SPECIALIST_SYSTEM_PROMPT = (
    "You are a resume-evaluation specialist. You will be given a specific "
    "focus area and a candidate's resume. Evaluate ONLY that focus, using "
    "the full resume as context, and reply with a short, concrete finding "
    "(2-3 sentences)."
)


async def run_specialist(client: anthropic.AsyncAnthropic, focus: str, resume: str) -> str:
    response = await client.messages.create(
        model=MODEL,
        max_tokens=300,
        system=SPECIALIST_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"Focus: {focus}\n\nResume:\n{resume}"}],
    )
    raw_api_logger.log_response(response, turn=1)
    text_block = next((b for b in response.content if b.type == "text"), None)
    return text_block.text if text_block else "(the specialist produced no finding)"


async def run_candidate(
    client: anthropic.AsyncAnthropic, candidate: dict, coordinator_system_prompt: str
) -> dict:
    messages = [{"role": "user", "content": f"Resume:\n{candidate['resume']}"}]
    delegations: list[dict] = []
    decision = None
    coordinator_turns = 0

    for turn in range(1, COORDINATOR_MAX_TURNS + 1):
        response = await client.messages.create(
            model=MODEL,
            max_tokens=500,
            system=coordinator_system_prompt,
            tools=[DELEGATE_TOOL, RECORD_DECISION_TOOL],
            tool_choice={"type": "auto"},
            messages=messages,
        )
        raw_api_logger.log_response(response, turn)
        coordinator_turns = turn

        tool_use_blocks = [b for b in response.content if b.type == "tool_use"]
        if not tool_use_blocks:
            # Il coordinator ha risposto solo testo, senza chiamare
            # record_final_decision: non dovrebbe succedere (il prompt lo
            # istruisce sempre a chiamarlo), ma se succede il ciclo si
            # ferma qui invece di continuare all'infinito.
            break

        messages.append({"role": "assistant", "content": response.content})
        tool_results = []
        for block in tool_use_blocks:
            if block.name == "record_final_decision":
                decision = block.input
                tool_results.append(
                    {"type": "tool_result", "tool_use_id": block.id, "content": "Decision recorded."}
                )
            elif block.name == "delegate_to_specialist":
                focus = block.input.get("focus", "")
                finding = await run_specialist(client, focus, candidate["resume"])
                delegations.append({"focus": focus, "finding": finding})
                tool_results.append(
                    {"type": "tool_result", "tool_use_id": block.id, "content": finding}
                )
        messages.append({"role": "user", "content": tool_results})
        raw_api_logger.log_tool_results(tool_results)

        if decision is not None:
            break

    if decision is None:
        raise RuntimeError(
            f"Il coordinator non ha mai chiamato record_final_decision per "
            f"{candidate['name']!r} entro {COORDINATOR_MAX_TURNS} turni. "
            f"Con il prompt debole puo' succedere davvero: troppe deleghe, "
            f"nessun margine rimasto per concludere — non e' un bug dello "
            f"script, e' il sintomo che questo task vuole rendere visibile."
        )

    return {
        "delegations": delegations,
        "decision": decision,
        "coordinator_turns": coordinator_turns,
        "total_calls": coordinator_turns + len(delegations),
    }


async def run_all(coordinator_system_prompt: str, label: str) -> None:
    client = anthropic.AsyncAnthropic()
    for candidate in CANDIDATES:
        outcome = await run_candidate(client, candidate, coordinator_system_prompt)
        print(f"\n--- {candidate['name']} ({label}) ---")
        print(
            f"chiamate totali: {outcome['total_calls']} "
            f"(coordinator: {outcome['coordinator_turns']} turni, "
            f"{len(outcome['delegations'])} deleghe)"
        )
        for d in outcome["delegations"]:
            print(f"  delega -> focus={d['focus']!r}")
            print(f"           finding={d['finding']!r}")
        print(f"decisione: {outcome['decision']}")
