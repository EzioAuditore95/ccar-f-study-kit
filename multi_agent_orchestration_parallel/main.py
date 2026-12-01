"""Quarto pattern di orchestrazione di questo repository, dopo `decision_making/`
(routing puro e model-driven, un solo agente) e `coordinator_agent_basic/`
(coordinator che delega UN ticket a UN subagente). Qui, per la prima volta,
i tre step "analisi/decomposizione -> valutazione della complessità e
routing (0/1/N agenti) -> aggregazione" sono resi ESPLICITI come tre
funzioni distinte e ispezionabili, invece di restare impliciti dentro il
ragionamento di un solo system prompt.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella. I commenti qui
sotto sono numerati (CONCETTO 1, 2, ...) e sono locali a questo task.

Scenario: un assistente di ricerca prodotto. Un cliente fa una domanda in
linguaggio naturale su un prodotto (prezzo, specifiche, recensioni,
spedizione — o niente di tutto ciò, es. un saluto). Il sistema:
1. `decompose()` — capisce QUALI domini informativi indipendenti servono
   (zero, uno o più tra pricing/specs/reviews/shipping), via output
   strutturato — nessun agente ancora coinvolto.
2. `route_and_execute()` — decide, con codice puro (non un altro prompt),
   se rispondere subito (zero domini), usare un solo worker (un dominio) o
   più worker IN PARALLELO (più domini indipendenti) — e li esegue.
3. `aggregate()` — combina le risposte dei worker (se ce ne sono) in
   un'unica risposta coerente per il cliente.

Richiede che la CLI di Claude Code sia autenticata: riusa le credenziali
già configurate; non serve ANTHROPIC_API_KEY se sei già loggato.
"""

import asyncio
import sys
from pathlib import Path

# necessario per trovare shared/ nella root del repo, indipendentemente
# dalla cwd da cui viene lanciato lo script
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from claude_agent_sdk import ClaudeAgentOptions, create_sdk_mcp_server, query, tool

from shared.message_logger import configure_logging, log_message

MODEL = "claude-haiku-4-5"

# CONCETTO 1 (CONCETTI.md): un piccolo catalogo prodotti in memoria, come
# WEATHER_DATA in stop_reason/weather_example.py — nessuna dipendenza
# esterna, dati abbastanza ricchi da rendere osservabile l'aggregazione
# (es. AeroPhone X non si spedisce in Italia: un dettaglio che l'ultimo
# step deve saper riportare, non inventare).
PRODUCT_DB = {
    "UltraBook Pro 14": {
        "pricing": "$1,299, with a 10% student discount available.",
        "specs": "14-inch OLED display, 32GB RAM, 1TB SSD, 18-hour battery life.",
        "reviews": "4.6/5 stars from 2,340 reviews — praised for battery life, some complaints about the trackpad.",
        "shipping": "Ships worldwide in 3-5 business days; free shipping on orders over $500.",
    },
    "AeroPhone X": {
        "pricing": "$899, or $37.50/month over 24 months.",
        "specs": "6.5-inch AMOLED display, 256GB storage, triple camera, 5G.",
        "reviews": "4.2/5 stars from 5,120 reviews — camera praised, battery life criticized.",
        "shipping": "Ships to most countries in 5-7 business days; not currently available in Italy.",
    },
}

DOMAINS = ["pricing", "specs", "reviews", "shipping"]

PRODUCT_TOOL_SCHEMA = {
    "type": "object",
    "properties": {
        "product": {"type": "string", "description": "The exact product name."}
    },
    "required": ["product"],
}


# CONCETTO 2 (CONCETTI.md): un tool per dominio, come le azioni di
# model_driven_example.py — ma qui ogni worker (sotto) ne vedrà UNO SOLO,
# non tutti insieme: ogni worker è competente su un solo dominio.
def _make_domain_tool(domain: str):
    @tool(f"get_{domain}", f"Get {domain} information for a product.", PRODUCT_TOOL_SCHEMA)
    async def _get(args: dict) -> dict:
        product = args.get("product", "")
        info = PRODUCT_DB.get(product, {}).get(domain)
        text = info if info else f"No {domain} information found for '{product}'."
        return {"content": [{"type": "text", "text": text}]}

    return _get


DOMAIN_SERVER = create_sdk_mcp_server(
    name="domain_data", tools=[_make_domain_tool(d) for d in DOMAINS]
)

# CONCETTO 3 (CONCETTI.md): output strutturato per la DECOMPOSIZIONE dello
# step 1 — stessa tecnica di code_driven_example.py (CONCETTO 3 di quel
# task), applicata non a una classificazione ma a "quali sotto-problemi
# indipendenti contiene questa richiesta". `domains` può essere vuoto:
# è la differenza cruciale rispetto a coordinator_agent_basic, dove il
# coordinator delegava SEMPRE a esattamente un subagente.
DECOMPOSITION_SCHEMA = {
    "type": "object",
    "properties": {
        "product": {
            "type": "string",
            "description": "The exact product name mentioned by the customer, if any (empty string otherwise).",
        },
        "domains": {
            "type": "array",
            "items": {"type": "string", "enum": DOMAINS},
            "description": (
                "Which of pricing/specs/reviews/shipping this request actually "
                "needs. Can be empty (e.g. a greeting or an unrelated message), "
                "contain one domain, or contain several independent domains at once."
            ),
        },
    },
    "required": ["domains"],
    "additionalProperties": False,
}

DECOMPOSE_SYSTEM_PROMPT = (
    "You are the first stage of a product-research assistant. Read the "
    "customer's request and identify which independent information "
    "domains it actually needs. Do not answer the request yourself, and "
    "do not look anything up — only decompose it."
)

DECOMPOSE_OPTIONS = ClaudeAgentOptions(
    system_prompt=DECOMPOSE_SYSTEM_PROMPT,
    model=MODEL,
    # CONCETTO 3bis (CONCETTI.md): NON 1. Verificato empiricamente: con
    # output_format il motore implementa la risposta strutturata con un
    # tool interno automatico ("StructuredOutput", vedi decision_making/
    # CONCETTI.md sezione 8) che a volte richiede due turni, non uno —
    # osservato proprio sulla richiesta con domains=[] (nessun dominio),
    # dove il modello ha bisogno di un turno in più per "decidersi".
    # Con max_turns=1 questo fa fallire query() con un ResultError
    # ("Reached maximum number of turns"), non un semplice ResultMessage
    # vuoto da gestire — un fallimento duro, non silenzioso.
    max_turns=2,
    output_format={"type": "json_schema", "schema": DECOMPOSITION_SCHEMA},
)


async def decompose(request: str) -> dict:
    # CONCETTO 3 (CONCETTI.md): un'unica chiamata, nessun tool, nessun
    # agente ancora coinvolto — esattamente come classify() in
    # code_driven_example.py.
    decomposition = None
    async for message in query(prompt=request, options=DECOMPOSE_OPTIONS):
        log_message(message)
        if type(message).__name__ == "ResultMessage":
            decomposition = message.structured_output
    if decomposition is None:
        raise RuntimeError("Nessun ResultMessage ricevuto durante la decomposizione.")
    return decomposition


def _worker_options(domain: str) -> ClaudeAgentOptions:
    system_prompt = (
        f"You are a {domain} specialist for a product-research assistant. "
        f"Read the product name and the customer's request, call "
        f"get_{domain} for that product, then answer in 1-2 short "
        f"sentences using the tool result. Do not discuss anything "
        f"outside {domain}."
    )
    return ClaudeAgentOptions(
        system_prompt=system_prompt,
        model=MODEL,
        tools=[],
        mcp_servers={"domain_data": DOMAIN_SERVER},
        # CONCETTO 4 (CONCETTI.md): a differenza di coordinator_agent_basic
        # (dove tutti i tool azione vivevano su UNA sessione condivisa tra
        # coordinator e subagenti, il vero motivo per cui serviva
        # can_use_tool), qui ogni worker è una sessione query() a SÉ
        # STANTE, con le proprie OPTIONS: allowed_tools contiene solo il
        # tool del proprio dominio. Non c'è nessun'altra sessione da cui
        # quel tool potrebbe restare visibile per sbaglio.
        allowed_tools=[f"mcp__domain_data__get_{domain}"],
        max_turns=3,
    )


async def run_domain_worker(domain: str, product: str, request: str) -> dict:
    prompt = f"Product: {product}\nCustomer request: {request}"
    answer_text = None
    async for message in query(prompt=prompt, options=_worker_options(domain)):
        log_message(message)
        if type(message).__name__ == "ResultMessage":
            answer_text = message.result
    if answer_text is None:
        raise RuntimeError(f"Il worker '{domain}' non ha prodotto una risposta.")
    return {"domain": domain, "answer": answer_text}


# CONCETTO 5 (CONCETTI.md): lo step di ROUTING vero e proprio — e qui è
# CODICE PURO, non un altro prompt: la scelta tra "rispondi direttamente"
# (0 domini), "un solo worker" (1 dominio) e "più worker in parallelo" (2+
# domini indipendenti) dipende solo da len(domains). Stesso principio del
# decision_tree.py di decision_making/ (una decisione deterministica,
# testabile senza chiamare Claude), applicato però alla TOPOLOGIA di
# esecuzione (quanti agenti, sequenziali o paralleli) invece che a
# un'azione applicativa.
async def route_and_execute(decomposition: dict, request: str) -> list[dict]:
    domains = decomposition.get("domains") or []
    product = decomposition.get("product") or ""

    if not domains:
        return []
    if len(domains) == 1:
        return [await run_domain_worker(domains[0], product, request)]

    # CONCETTO 6 (CONCETTI.md): PARALLELO reale — asyncio.gather avvia le N
    # sessioni query() indipendenti (una per dominio) concorrentemente,
    # invece di eseguirle una dopo l'altra con N await in sequenza. Non è
    # il tool built-in "Agent" dell'SDK (coordinator_agent_basic/main.py):
    # sono N chiamate a query() ordinarie, orchestrate dal NOSTRO codice
    # Python con la concorrenza standard di asyncio — nessun AgentDefinition,
    # nessuna esecuzione asincrona gestita dal motore, nessuna notifica.
    workers = [run_domain_worker(d, product, request) for d in domains]
    results = await asyncio.gather(*workers)
    return list(results)


AGGREGATE_SYSTEM_PROMPT = (
    "You are the final stage of a product-research assistant. You "
    "receive the customer's original request and short answers already "
    "gathered from independent specialists (pricing/specs/reviews/"
    "shipping) — or none, if no specialist was needed. Compose ONE "
    "short, natural reply for the customer that uses all the findings "
    "given. If no specialist findings are given, just reply politely and "
    "briefly to the request yourself (e.g. a greeting)."
)


async def aggregate(request: str, results: list[dict]) -> str:
    # CONCETTO 7 (CONCETTI.md): lo step di COMPOSIZIONE — un'unica
    # chiamata di sintesi, senza alcun tool: prende in input solo testo
    # (la richiesta originale + i risultati già raccolti) e produce
    # un'unica risposta coerente. Funziona identicamente con 0, 1 o N
    # risultati: la stessa funzione gestisce tutti e tre i rami dello
    # step precedente, senza bisogno di casi speciali.
    if results:
        findings = "\n".join(f"- {r['domain']}: {r['answer']}" for r in results)
    else:
        findings = "(none)"
    prompt = f"Customer request: {request}\n\nSpecialist findings:\n{findings}"

    options = ClaudeAgentOptions(
        system_prompt=AGGREGATE_SYSTEM_PROMPT, model=MODEL, max_turns=1
    )
    final_text = None
    async for message in query(prompt=prompt, options=options):
        log_message(message)
        if type(message).__name__ == "ResultMessage":
            final_text = message.result
    if final_text is None:
        raise RuntimeError("Nessun ResultMessage ricevuto durante l'aggregazione.")
    return final_text


SAMPLE_REQUESTS = [
    "What's the price of the UltraBook Pro 14?",
    "Tell me the specs and reviews for the AeroPhone X.",
    "I want to know everything about the UltraBook Pro 14 -- price, specs, reviews, and shipping.",
    "Hi, just wanted to say thanks for your help yesterday!",
]


async def run() -> None:
    for i, request in enumerate(SAMPLE_REQUESTS, start=1):
        decomposition = await decompose(request)
        results = await route_and_execute(decomposition, request)
        final_answer = await aggregate(request, results)

        if not results:
            shape = "0 worker (risposta diretta)"
        elif len(results) == 1:
            shape = "1 worker (sequenziale)"
        else:
            shape = f"{len(results)} worker (paralleli)"

        print(f"\n--- Richiesta {i} ---")
        print(f"testo: {request!r}")
        print(f"decomposizione: {decomposition}")
        print(f"esecuzione: {shape}")
        for r in results:
            print(f"  - {r['domain']}: {r['answer']}")
        print(f"risposta finale (aggregata): {final_answer}")


if __name__ == "__main__":
    configure_logging()
    asyncio.run(run())
