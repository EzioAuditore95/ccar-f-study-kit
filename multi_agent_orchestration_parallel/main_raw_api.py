"""Stessa demo di main.py (decompose -> route_and_execute -> aggregate, con
worker paralleli), ma con l'API Anthropic "raw" (pacchetto `anthropic`)
invece del Claude Agent SDK.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella, sezione 9. I
commenti qui sotto sono numerati (CONCETTO 8, ...) e proseguono la
numerazione locale di main.py (CONCETTO 1-7).

Prima differenza pratica rispetto agli altri script "_raw_api" del
repository: qui usiamo `anthropic.AsyncAnthropic` e `asyncio`, non il
client sincrono. Non è una scelta stilistica — senza un client asincrono
non c'è modo di eseguire davvero più chiamate in parallelo con
`asyncio.gather` (CONCETTO 6 di main.py): con il client sincrono le
chiamate ai worker sarebbero comunque una dopo l'altra, per quanto le si
provi a orchestrare.

Richiede ANTHROPIC_API_KEY nell'ambiente: a differenza del Claude Agent
SDK (che riusa la sessione della CLI `claude` già autenticata), il
pacchetto `anthropic` grezzo non eredita quella sessione.
"""

import asyncio
import sys
from pathlib import Path

# necessario per trovare shared/ nella root del repo, indipendentemente
# dalla cwd da cui viene lanciato lo script
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import anthropic

from shared import raw_api_logger

MODEL = "claude-haiku-4-5"

# Un giro basta quasi sempre per un worker (tool_use -> tool_result ->
# testo finale = 2 turni); backstop di sicurezza, non meccanismo primario
# di terminazione (stesso principio di model_driven_example_raw_api.py).
MAX_WORKER_TURNS = 3

# Stesso catalogo di main.py, duplicato (non importato) per la consueta
# convenzione dei dati di dominio di questo repository.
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

DOMAIN_TOOLS = {
    domain: {
        "name": f"get_{domain}",
        "description": f"Get {domain} information for a product.",
        "input_schema": PRODUCT_TOOL_SCHEMA,
    }
    for domain in DOMAINS
}


def execute_domain_tool(domain: str, product: str) -> str:
    info = PRODUCT_DB.get(product, {}).get(domain)
    return info if info else f"No {domain} information found for '{product}'."


# CONCETTO 8 (CONCETTI.md): la decomposizione, qui con un tool FORZATO —
# stessa tecnica di code_driven_example_raw_api.py (`tool_choice={"type":
# "tool", "name": ...}`), non con `tool_choice="auto"` come i worker
# sotto: la decomposizione deve SEMPRE produrre l'oggetto {product,
# domains}, non è mai opzionale che Claude risponda solo testo.
DECOMPOSITION_TOOL = {
    "name": "decompose_request",
    "description": "Identify which independent information domains this request needs.",
    "input_schema": {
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
                    "Which of pricing/specs/reviews/shipping this request "
                    "actually needs. Can be empty, contain one domain, or "
                    "contain several independent domains at once."
                ),
            },
        },
        "required": ["domains"],
    },
}

DECOMPOSE_SYSTEM_PROMPT = (
    "You are the first stage of a product-research assistant. Read the "
    "customer's request and identify which independent information "
    "domains it actually needs. Do not answer the request yourself, and "
    "do not look anything up — only decompose it."
)

AGGREGATE_SYSTEM_PROMPT = (
    "You are the final stage of a product-research assistant. You "
    "receive the customer's original request and short answers already "
    "gathered from independent specialists (pricing/specs/reviews/"
    "shipping) — or none, if no specialist was needed. Compose ONE "
    "short, natural reply for the customer that uses all the findings "
    "given. If no specialist findings are given, just reply politely and "
    "briefly to the request yourself (e.g. a greeting)."
)

SAMPLE_REQUESTS = [
    "What's the price of the UltraBook Pro 14?",
    "Tell me the specs and reviews for the AeroPhone X.",
    "I want to know everything about the UltraBook Pro 14 -- price, specs, reviews, and shipping.",
    "Hi, just wanted to say thanks for your help yesterday!",
]


async def decompose(client: anthropic.AsyncAnthropic, request: str) -> dict:
    response = await client.messages.create(
        model=MODEL,
        max_tokens=300,
        system=DECOMPOSE_SYSTEM_PROMPT,
        tools=[DECOMPOSITION_TOOL],
        tool_choice={"type": "tool", "name": "decompose_request"},
        messages=[{"role": "user", "content": request}],
    )
    raw_api_logger.log_response(response, turn=1)
    tool_use_block = next(block for block in response.content if block.type == "tool_use")
    return tool_use_block.input


def _worker_system_prompt(domain: str) -> str:
    return (
        f"You are a {domain} specialist for a product-research assistant. "
        f"Read the product name and the customer's request, call "
        f"get_{domain} for that product, then answer in 1-2 short "
        f"sentences using the tool result. Do not discuss anything "
        f"outside {domain}."
    )


# CONCETTO 9 (CONCETTI.md): un worker come ciclo agentico manuale a sé
# stante — stessa meccanica di run_subagent() in
# coordinator_agent_basic/main_raw_api.py: tool_choice "auto" (non
# forzato, a differenza di decompose()), il tool va davvero eseguito dal
# nostro codice, e serve un turno IN PIÙ dopo il tool_result per ottenere
# il testo finale (a differenza del worker "action" di
# coordinator_agent_basic, che si fermava subito dopo l'azione: lì non
# serviva un messaggio di cortesia, qui invece aggregate() ha bisogno di
# una risposta testuale da ogni dominio).
async def run_domain_worker(
    client: anthropic.AsyncAnthropic, domain: str, product: str, request: str
) -> dict:
    system_prompt = _worker_system_prompt(domain)
    tools = [DOMAIN_TOOLS[domain]]
    messages = [
        {"role": "user", "content": f"Product: {product}\nCustomer request: {request}"}
    ]
    answer_text = None

    for turn in range(1, MAX_WORKER_TURNS + 1):
        response = await client.messages.create(
            model=MODEL,
            max_tokens=300,
            system=system_prompt,
            tools=tools,
            tool_choice={"type": "auto"},
            messages=messages,
        )
        raw_api_logger.log_response(response, turn)

        tool_use_block = next(
            (block for block in response.content if block.type == "tool_use"), None
        )
        if tool_use_block is None:
            text_block = next((b for b in response.content if b.type == "text"), None)
            answer_text = text_block.text if text_block else None
            break

        messages.append({"role": "assistant", "content": response.content})
        result_text = execute_domain_tool(
            domain, tool_use_block.input.get("product") or product
        )
        tool_results = [
            {"type": "tool_result", "tool_use_id": tool_use_block.id, "content": result_text}
        ]
        messages.append({"role": "user", "content": tool_results})
        raw_api_logger.log_tool_results(tool_results)

    if answer_text is None:
        raise RuntimeError(f"Il worker '{domain}' non ha prodotto una risposta testuale.")
    return {"domain": domain, "answer": answer_text}


async def route_and_execute(
    client: anthropic.AsyncAnthropic, decomposition: dict, request: str
) -> list[dict]:
    domains = decomposition.get("domains") or []
    product = decomposition.get("product") or ""

    if not domains:
        return []
    if len(domains) == 1:
        return [await run_domain_worker(client, domains[0], product, request)]

    # CONCETTO 10 (CONCETTI.md): stesso principio di asyncio.gather in
    # main.py (CONCETTO 6), ma qui è l'UNICA via per ottenere concorrenza
    # reale: `anthropic.AsyncAnthropic` è un client HTTP asincrono, quindi
    # N `create()` lanciate insieme viaggiano davvero in parallelo sulla
    # rete — non N sessioni CLI separate come nell'SDK, ma N richieste
    # HTTP concorrenti nello stesso processo Python.
    workers = [run_domain_worker(client, d, product, request) for d in domains]
    results = await asyncio.gather(*workers)
    return list(results)


async def aggregate(client: anthropic.AsyncAnthropic, request: str, results: list[dict]) -> str:
    if results:
        findings = "\n".join(f"- {r['domain']}: {r['answer']}" for r in results)
    else:
        findings = "(none)"
    user_content = f"Customer request: {request}\n\nSpecialist findings:\n{findings}"

    response = await client.messages.create(
        model=MODEL,
        max_tokens=400,
        system=AGGREGATE_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_content}],
    )
    raw_api_logger.log_response(response, turn=1)

    text_block = next((b for b in response.content if b.type == "text"), None)
    if text_block is None:
        raise RuntimeError("Nessuna risposta testuale ricevuta durante l'aggregazione.")
    return text_block.text


async def run() -> None:
    client = anthropic.AsyncAnthropic()
    for i, request in enumerate(SAMPLE_REQUESTS, start=1):
        decomposition = await decompose(client, request)
        results = await route_and_execute(client, decomposition, request)
        final_answer = await aggregate(client, request, results)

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
    raw_api_logger.configure_logging()
    asyncio.run(run())
