"""Meccanica condivisa della TERZA variante di questo task: decomposizione
DINAMICA, non più decisa dal nostro codice (`optimal.py`/`too_narrow.py`)
ma dal coordinator stesso, guidato dal proprio system prompt.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella, sezioni 10+. I
commenti qui sotto sono numerati (CONCETTO 14, ...) e proseguono la
numerazione del task (CONCETTO 1-13, tra optimal*.py e too_narrow*.py).

Qui non ci sono più `keyword_scanner`/`deep_evaluator`/`red_flag_detector`
come funzioni Python fisse: il coordinator ha UN SOLO tool generico,
`delegate_to_specialist(focus)`, e decide LUI, in base al proprio prompt,
quante volte usarlo e con quale `focus`. L'"architettura" — l'insieme di
strumenti disponibili — è identica in entrambe le varianti
(`coordinator_weak_prompt.py` / `coordinator_strong_prompt.py`); cambia
SOLO il testo del system prompt del coordinator, importato da questo
modulo tramite `run_all()`.

CONCETTO 14 (CONCETTI.md): perché questo modulo è condiviso (importato,
non duplicato) da entrambe le varianti — a differenza dei dati di dominio
(`JOB_REQUIREMENTS`/`CANDIDATES`, qui sotto, SÌ duplicati per la solita
convenzione di questo repository). Se anche uno solo di questi schemi o
della logica di esecuzione differisse impercettibilmente tra le due
varianti, il confronto "unica variabile: il prompt" smetterebbe di essere
vero — esattamente lo stesso motivo per cui `scoring.py` è condiviso tra
`optimal.py` e `optimal_raw_api.py`.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from claude_agent_sdk import ClaudeAgentOptions, create_sdk_mcp_server, query, tool

from shared.message_logger import log_message

MODEL = "claude-haiku-4-5"

# Backstop di sicurezza, non meccanismo primario di terminazione (stesso
# principio di stop_reason/CONCETTI.md): con il prompt debole il
# coordinator può delegare molto più a lungo del previsto prima di
# chiamare record_final_decision, e vogliamo osservare quel comportamento
# invece di farlo fallire con un ResultError a metà.
COORDINATOR_MAX_TURNS = 20

# Stessi 4 candidati e stesso annuncio di lavoro di optimal.py/too_narrow.py
# — duplicati qui (non importati) per la convenzione abituale sui dati di
# dominio, ma questa volta il coordinator non riceve MAI la lista
# REQUIRED_SKILLS esplicitamente come facevano keyword_scanner/deep_evaluator:
# deve capire da solo, leggendo il curriculum e l'annuncio, quali dimensioni
# valutare.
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


# CONCETTO 15 (CONCETTI.md): delegate_to_specialist è un tool GENERICO —
# un solo parametro libero, `focus`, scritto dal coordinator stesso, non
# un catalogo di tool specifici (get_pricing/get_specs.../keyword_scanner/
# deep_evaluator...) come nei task precedenti. È questo che rende la
# decomposizione DAVVERO dinamica: il numero e il contenuto delle
# "sotto-valutazioni" non sono decisi in anticipo da noi in Python, ma
# emergono dalle scelte del modello, guidate solo dal system prompt.
DELEGATE_DESCRIPTION = (
    "Delegate evaluation of one aspect of the candidate to a specialist. "
    "The specialist reads the full resume and returns findings on the "
    "focus you give it."
)
DELEGATE_SCHEMA = {
    "type": "object",
    "properties": {
        "focus": {
            "type": "string",
            "description": "What the specialist should evaluate.",
        },
    },
    "required": ["focus"],
    "additionalProperties": False,
}

RECORD_DESCRIPTION = (
    "Record your final hiring decision for this candidate, once you have "
    "gathered enough specialist findings."
)
RECORD_SCHEMA = {
    "type": "object",
    "properties": {
        "decision": {"type": "string", "enum": ["reject", "interview", "strong_match"]},
        "rationale": {"type": "string"},
    },
    "required": ["decision", "rationale"],
    "additionalProperties": False,
}

# Il "generic specialist" NON sa nulla del criterio decision-dimension: fa
# solo quello che gli viene chiesto nel focus, competente e onesto, senza
# opinioni su quanto ampio o stretto dovrebbe essere il focus stesso. Se il
# coordinator gli chiede qualcosa di troppo stretto ("controlla solo se
# compare la parola AWS"), lo specialist lo esegue alla lettera — la
# responsabilità di un buon focus è SOLO del coordinator, non sua.
SPECIALIST_SYSTEM_PROMPT = (
    "You are a resume-evaluation specialist. You will be given a specific "
    "focus area and a candidate's resume. Evaluate ONLY that focus, using "
    "the full resume as context, and reply with a short, concrete finding "
    "(2-3 sentences)."
)

SPECIALIST_OPTIONS = ClaudeAgentOptions(
    system_prompt=SPECIALIST_SYSTEM_PROMPT,
    model=MODEL,
    max_turns=1,
)


def _make_delegate_tool(candidate: dict, delegations: list):
    @tool("delegate_to_specialist", DELEGATE_DESCRIPTION, DELEGATE_SCHEMA)
    async def _delegate(args: dict) -> dict:
        focus = args.get("focus", "")
        prompt = f"Focus: {focus}\n\nResume:\n{candidate['resume']}"
        finding = None
        async for message in query(prompt=prompt, options=SPECIALIST_OPTIONS):
            log_message(message)
            if type(message).__name__ == "ResultMessage":
                finding = message.result
        if finding is None:
            finding = "(the specialist produced no finding)"
        # Registriamo qui, non solo nel log: è il modo più diretto per
        # OSSERVARE la granularità scelta dal coordinator — la lista
        # `delegations` è esattamente la sua decomposizione, in chiaro.
        delegations.append({"focus": focus, "finding": finding})
        return {"content": [{"type": "text", "text": finding}]}

    return _delegate


def _make_record_tool():
    # CONCETTO 16 (CONCETTI.md): la decisione finale è un TOOL esplicito
    # che il coordinator sceglie di chiamare quando ritiene di avere
    # abbastanza risultati — non `output_format` (il meccanismo "a
    # tempo fisso" usato in decompose()/classify() altrove in questo
    # repository). Qui il numero di turni non è noto in anticipo (dipende
    # da quante deleghe il coordinator decide di fare), quindi ha più
    # senso un secondo tool a scelta libera, coerente con
    # `delegate_to_specialist` e simmetrico con la versione API raw
    # (dove `output_format` non esiste comunque).
    @tool("record_final_decision", RECORD_DESCRIPTION, RECORD_SCHEMA)
    async def _record(args: dict) -> dict:
        return {"content": [{"type": "text", "text": "Decision recorded."}]}

    return _record


# CONCETTO 17 (CONCETTI.md): come si intercetta la decisione finale.
# Non c'è un ResultMessage.structured_output da leggere (nessun
# output_format), quindi si scorre lo stream cercando, tra i blocchi di
# ogni AssistantMessage, un ToolUseBlock con nome
# "mcp__coordination__record_final_decision" — il suo `.input` è la
# decisione. La sessione comunque prosegue fino in fondo da sola (la
# gestisce query(), come sempre): non serve "fermarla" a mano quando si
# trova il blocco, solo continuare a leggere lo stream fino alla fine.
async def run_candidate(candidate: dict, coordinator_system_prompt: str) -> dict:
    delegations: list[dict] = []
    server = create_sdk_mcp_server(
        name="coordination",
        tools=[_make_delegate_tool(candidate, delegations), _make_record_tool()],
    )
    options = ClaudeAgentOptions(
        system_prompt=coordinator_system_prompt,
        model=MODEL,
        tools=[],
        mcp_servers={"coordination": server},
        allowed_tools=[
            "mcp__coordination__delegate_to_specialist",
            "mcp__coordination__record_final_decision",
        ],
        max_turns=COORDINATOR_MAX_TURNS,
    )

    decision = None
    coordinator_turns = None
    prompt = f"Resume:\n{candidate['resume']}"
    async for message in query(prompt=prompt, options=options):
        log_message(message)
        name = type(message).__name__
        if name == "AssistantMessage":
            for block in message.content:
                if (
                    type(block).__name__ == "ToolUseBlock"
                    and block.name.endswith("record_final_decision")
                ):
                    decision = block.input
        elif name == "ResultMessage":
            coordinator_turns = message.num_turns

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
        "total_calls": (coordinator_turns or 0) + len(delegations),
    }


async def run_all(coordinator_system_prompt: str, label: str) -> None:
    for candidate in CANDIDATES:
        outcome = await run_candidate(candidate, coordinator_system_prompt)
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
