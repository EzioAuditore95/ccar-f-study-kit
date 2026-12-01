"""Dimostra come funziona stop_reason all'interno del Claude Agent SDK.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella. I commenti nel
codice qui sotto sono numerati (CONCETTO 1, 2, ...) e corrispondono alle
sezioni di quel documento.

A differenza dell'API "grezza" di Anthropic, query() del Claude Agent SDK
esegue l'intero ciclo agentico (chiedi a Claude -> se vuole un tool,
eseguilo -> richiedi a Claude) dentro il motore di Claude Code, senza che
il nostro codice lo scriva a mano.

Richiede che la CLI di Claude Code sia autenticata: riusa le credenziali
già configurate (es. via `claude` / `ant auth login`); non serve
ANTHROPIC_API_KEY se sei già loggato.
"""

import asyncio
import sys
from pathlib import Path

# necessario per trovare shared/ nella root del repo, indipendentemente
# dalla cwd da cui viene lanciato lo script (lo importa lib/sdk_parser.py)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from claude_agent_sdk import ClaudeAgentOptions, create_sdk_mcp_server, query, tool

from lib import sdk_parser

# Dati meteo finti (hardcoded), per non dipendere da una vera API esterna.
WEATHER_DATA = {
    "paris": {"condition": "Partly cloudy", "temp_c": 18},
    "tokyo": {"condition": "Sunny", "temp_c": 27},
    "new york": {"condition": "Rainy", "temp_c": 14},
}


# CONCETTO 2 (CONCETTI.md): definizione di un "tool".
# Il decoratore @tool dice a Claude: "esiste una funzione chiamata get_weather,
# fa questo, e accetta questi parametri (schema JSON qui sotto)". Claude NON
# esegue mai questa funzione direttamente: quando gli serve, produce solo una
# *richiesta* (un blocco tool_use); è il nostro processo Python che la esegue
# davvero, qui sotto.
@tool(
    "get_weather",
    "Get the current weather for a city.",
    {
        "type": "object",
        "properties": {
            "location": {"type": "string", "description": "City name, e.g. 'Paris'."},
            "unit": {
                "type": "string",
                "enum": ["celsius", "fahrenheit"],
                "description": "Temperature unit.",
            },
        },
        "required": ["location"],
    },
)
async def get_weather(args: dict) -> dict:
    # Questo e' il codice che gira DAVVERO quando Claude chiede il tool.
    # Il motore dell'Agent SDK chiama questa funzione al posto nostro e ne
    # inoltra il risultato a Claude (vedi CONCETTO 4 piu' sotto).
    location = args.get("location", "")
    unit = args.get("unit", "celsius")
    data = WEATHER_DATA.get(location.strip().lower())
    if data is None:
        # "is_error": True e' come si segnala un tool fallito: Claude lo vedra'
        # come un tool_result con errore, non come un crash del programma.
        return {
            "content": [{"type": "text", "text": f"No weather data for '{location}'."}],
            "is_error": True,
        }
    temp = round(data["temp_c"] * 9 / 5 + 32, 1) if unit == "fahrenheit" else data["temp_c"]
    unit_symbol = "F" if unit == "fahrenheit" else "C"
    text = f"{temp}°{unit_symbol} and {data['condition']} in {location}"
    return {"content": [{"type": "text", "text": text}]}


# CONCETTO 5 (CONCETTI.md): "impacchettamento" MCP del tool.
# L'Agent SDK non accetta funzioni Python "nude" come strumenti: bisogna
# esporle tramite un mini-server MCP (Model Context Protocol) che gira nello
# stesso processo. Il nome del server ("weather") verra' combinato con il
# nome del tool ("get_weather") per formare mcp__weather__get_weather -- e'
# cosi' che Claude lo identifica (vedi allowed_tools qui sotto).
WEATHER_SERVER = create_sdk_mcp_server(name="weather", tools=[get_weather])

OPTIONS = ClaudeAgentOptions(
    system_prompt="You are a weather assistant. Use the get_weather tool to answer weather questions.",
    tools=[],  # disabilita tutti i tool "built-in" di Claude Code (Bash, Read, ...): vogliamo solo il nostro
    mcp_servers={"weather": WEATHER_SERVER},
    # I tool MCP dell'SDK sono namespaced come mcp__<nome_server>__<nome_tool>.
    allowed_tools=["mcp__weather__get_weather"],
    max_turns=10,
    # CONCETTO 4 (CONCETTI.md): questa opzione aggiunge allo stream gli eventi
    # grezzi (StreamEvent) da cui nasce stop_reason ("tool_use" / "end_turn").
    # Non serve per leggerlo: ogni AssistantMessage ha gia' il proprio
    # stop_reason (correzione del 04/11/2026, SDK 0.2.145).
    include_partial_messages=True,
)


async def run(user_prompt: str) -> str:
    final_result = ""
    # CONCETTO 3 + 4 (CONCETTI.md): questo "async for" e' l'intero ciclo
    # agentico. Con l'API grezza scriveremmo noi un while che controlla
    # stop_reason ed esegue il tool a mano; qui il motore fa tutto quel
    # lavoro internamente e ci consegna via via i messaggi gia' pronti,
    # inclusi i risultati del tool gia' "appesi" alla conversazione
    # (vedi il ramo UserMessage in shared/message_logger.py::log_message).
    async for message in query(prompt=user_prompt, options=OPTIONS):
        name = type(message).__name__
        if name == "StreamEvent":
            # Qui, e solo qui, si osserva il vero stop_reason grezzo.
            sdk_parser.log_stream_event(message.event)
        else:
            sdk_parser.log_message(message)
            if name == "ResultMessage":
                # CONCETTO 1 (CONCETTI.md): stop_reason finale dell'intera
                # sessione (tipicamente "end_turn" quando tutto va bene).
                final_result = message.result or ""
    return final_result


if __name__ == "__main__":
    sdk_parser.configure_logging()
    # Il prompt include volutamente una citta' inesistente ("Atlantis") per
    # mostrare anche il percorso di errore del tool (is_error=True sopra).
    asyncio.run(
        run("What's the weather in Paris and Tokyo? Also check the weather in 'Atlantis' for fun.")
    )
