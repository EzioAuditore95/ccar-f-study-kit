"""Catalogo di pipeline + esecutore generico — CONCETTO 2, 3 e 4 di
CONCETTI.md (stessa cartella).

Modulo condiviso, IMPORTATO (non duplicato) da `dynamic_selection.py` e
`dynamic_selection_raw_api.py`: stessa convenzione di `scoring.py` in
`narrow_task_decomposition/`. Qui vive TUTTO ciò che non dipende da come si
chiama Claude: quali pipeline esistono, cosa fa ciascuna, come viene
eseguita, quando si fa escalation. Le due implementazioni differiscono solo
negli spoke e nel selector (SDK vs API raw), quindi ogni differenza di
comportamento tra le due è attribuibile a quello e a nient'altro.

Nessuna dipendenza da `claude_agent_sdk` o `anthropic`: puro Python,
testabile offline (vedi `test_pipelines.py`) con spoke finti.
"""

import asyncio
from typing import Awaitable, Callable

# Uno spoke è una coroutine: candidate -> dict strutturato. Chi chiama
# (SDK o raw) decide come è fatta; l'esecutore non lo sa e non gli serve.
Spoke = Callable[[dict], Awaitable[dict]]

SPOKE_NAMES = ("keyword", "deep", "red_flags")

# CONCETTO 2 (CONCETTI.md): il CATALOGO. Ogni pipeline è un dato, non una
# funzione: una lista di "stage"; gli spoke dentro uno stage girano in
# parallelo, gli stage girano in sequenza. `use_when` è il testo che il
# selector legge per scegliere: è l'unica "interfaccia" tra catalogo e
# modello, quindi va scritto come criterio osservabile sul curriculum,
# non come descrizione generica.
PIPELINES: dict[str, dict] = {
    "skills_triage": {
        "stages": [["keyword"]],
        "cost": "1 chiamata",
        "description": "Solo scansione delle skill richieste.",
        "use_when": (
            "Il curriculum mostra in modo evidente che mancano la maggior parte "
            "delle skill richieste: basta una verifica per confermare lo scarto."
        ),
    },
    "skills_seniority": {
        "stages": [["keyword", "deep"]],
        "cost": "2 chiamate (parallele)",
        "description": "Skill + esperienza/seniority. Salta l'analisi dei red flag.",
        "use_when": (
            "Profilo lineare e verificabile: un solo datore o una progressione "
            "chiara, date coerenti, nessun buco o anomalia. Il rischio è "
            "praticamente assente, quindi cercare red flag sarebbe spreco."
        ),
    },
    "risk_first": {
        "stages": [["red_flags"], ["keyword", "deep"]],
        "cost": "1 chiamata se i red flag sono gravi, altrimenti 3",
        "description": "Prima i red flag; se gravi si ferma, altrimenti skill + seniority.",
        "use_when": (
            "Il curriculum mostra già segnali di rischio evidenti (cambi di "
            "lavoro frequentissimi, buchi non spiegati, date o certificazioni "
            "implausibili) mentre le skill dichiarate sembrano a posto: il "
            "rischio è la domanda decisiva, va valutata per prima."
        ),
    },
    "skills_first_gated": {
        "stages": [["keyword"], ["deep", "red_flags"]],
        "cost": "1 chiamata se il gap di skill è netto, altrimenti 3",
        "description": "Prima le skill; solo se passano, seniority + red flag in parallelo.",
        "use_when": (
            "Le skill sono parziali o formulate in modo indiretto, e non ci "
            "sono né segnali di rischio evidenti né un profilo chiaramente "
            "pulito: l'esito dipende da quante skill risultano davvero presenti."
        ),
    },
    "full_screening": {
        "stages": [["keyword", "deep", "red_flags"]],
        "cost": "3 chiamate (parallele)",
        "description": "Tutti e tre gli spoke in parallelo, nessuna scorciatoia.",
        "use_when": (
            "Informazioni insufficienti o contraddittorie per scegliere una "
            "pipeline più mirata. È anche il default sicuro se la scelta fallisce."
        ),
    },
}

DEFAULT_PIPELINE = "full_screening"


def pipeline_catalog_text() -> str:
    """Il catalogo come testo per il prompt del selector."""
    return "\n".join(
        f"- {name} [{p['cost']}]: {p['description']} Scegli quando: {p['use_when']}"
        for name, p in PIPELINES.items()
    )


# CONCETTO 3 (CONCETTI.md): il SELECTOR è una chiamata a output
# strutturato. L'enum sui nomi delle pipeline impedisce che il modello
# inventi una pipeline inesistente; `signals` e `rationale` rendono la
# scelta ispezionabile (si vede PERCHÉ ha scelto, non solo cosa).
SELECTOR_SCHEMA = {
    "type": "object",
    "properties": {
        "signals": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Fatti osservabili nel curriculum che guidano la scelta (max 3).",
        },
        "pipeline": {"type": "string", "enum": list(PIPELINES)},
        "rationale": {"type": "string", "description": "Una frase: perché questa pipeline e non le altre."},
    },
    "required": ["signals", "pipeline", "rationale"],
    "additionalProperties": False,
}


def selector_system_prompt(job: dict) -> str:
    return (
        "You are the pipeline selector of a candidate-screening system for a "
        f"'{job['title']}' role (required skills: {', '.join(job['required_skills'])}; "
        f"minimum {job['min_years_experience']} years experience).\n\n"
        "You do NOT screen the candidate. You only read the resume ONCE, spot "
        "the observable signals, and choose the cheapest screening pipeline "
        "that is still safe for THIS resume. A pipeline that skips a check is "
        "only acceptable when the resume gives no reason to need that check.\n\n"
        "Available pipelines:\n"
        f"{pipeline_catalog_text()}\n\n"
        "If signals are mixed or you are unsure, choose "
        f"'{DEFAULT_PIPELINE}'. Never judge the final hire/reject decision "
        "yourself — the pipeline's specialists and the code do that."
    )


def resolve_pipeline(selection: dict | None) -> str:
    """Valida la scelta del selector: nome sconosciuto o assente -> default."""
    name = (selection or {}).get("pipeline")
    return name if name in PIPELINES else DEFAULT_PIPELINE


# CONCETTO 4 (CONCETTI.md): arresto anticipato. Dopo OGNI stage, se
# l'esito è già deciso (gap di skill netto o red flag gravi) non ha senso
# lanciare gli stage successivi. È codice, non un'altra chiamata al modello.
def is_terminal(results: dict, required_skills: list[str]) -> bool:
    keyword = results.get("keyword")
    red_flags = results.get("red_flags")
    if red_flags is not None and red_flags["severity"] == "high":
        return True
    if keyword is not None and len(keyword["skills_found"]) / len(required_skills) < 0.5:
        return True
    return False


async def run_pipeline(
    name: str,
    candidate: dict,
    spokes: dict[str, Spoke],
    required_skills: list[str],
) -> dict:
    results: dict = {key: None for key in SPOKE_NAMES}
    calls = 0
    for stage in PIPELINES[name]["stages"]:
        outputs = await asyncio.gather(*(spokes[s](candidate) for s in stage))
        for spoke_name, output in zip(stage, outputs):
            results[spoke_name] = output
        calls += len(stage)
        if is_terminal(results, required_skills):
            break

    # CONCETTO 5 (CONCETTI.md): ESCALATION. Se la pipeline scelta era troppo
    # leggera (es. skills_triage su un curriculum che poi risulta con skill
    # a posto) manca l'unico giudizio indispensabile: la seniority. Non si
    # decide al buio: si completano gli spoke mancanti. Una scelta sbagliata
    # del selector costa chiamate in più, non una decisione sbagliata.
    escalated = False
    if not is_terminal(results, required_skills) and results["deep"] is None:
        missing = [s for s in ("deep", "red_flags") if results[s] is None]
        outputs = await asyncio.gather(*(spokes[s](candidate) for s in missing))
        for spoke_name, output in zip(missing, outputs):
            results[spoke_name] = output
        calls += len(missing)
        escalated = True

    return {"pipeline": name, "results": results, "calls": calls, "escalated": escalated}
