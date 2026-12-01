"""Stessa demo di weather_example.py (tool_use per il meteo), ma con l'API
Anthropic "raw" (pacchetto `anthropic`) invece del Claude Agent SDK: il
ciclo agentico che li' era gestito dal motore qui va scritto a mano.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella, sezioni 7-10.
I commenti qui sotto sono numerati (CONCETTO 7, ...) e proseguono la
numerazione di weather_example.py.

Richiede ANTHROPIC_API_KEY nell'ambiente: a differenza del Claude Agent
SDK (che riusa la sessione della CLI `claude` gia' autenticata), il
pacchetto `anthropic` grezzo non eredita quella sessione.
"""

import sys
from pathlib import Path

# necessario per trovare shared/ nella root del repo, indipendentemente
# dalla cwd da cui viene lanciato lo script
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import anthropic

from shared import raw_api_logger

MODEL = "claude-haiku-4-5"
MAX_TURNS = 10  # stesso limite di max_turns=10 in ClaudeAgentOptions (weather_example.py)

# Duplicato volutamente rispetto a weather_example.py (non importato): i due
# script devono restare indipendenti e confrontabili fianco a fianco, uno
# script SDK e uno script API raw che risolvono lo stesso identico problema.
WEATHER_DATA = {
    "paris": {"condition": "Partly cloudy", "temp_c": 18},
    "tokyo": {"condition": "Sunny", "temp_c": 27},
    "new york": {"condition": "Rainy", "temp_c": 14},
}

SYSTEM_PROMPT = "You are a weather assistant. Use the get_weather tool to answer weather questions."

# CONCETTO 7 (CONCETTI.md): definizione del tool come schema JSON grezzo,
# passato direttamente a client.messages.create(tools=[...]). Non c'e' un
# decoratore @tool che lo generi per noi: lo schema e' quello che l'API si
# aspetta un byte per byte.
TOOLS = [
    {
        "name": "get_weather",
        "description": "Get the current weather for a city.",
        "input_schema": {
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
    }
]


def execute_get_weather(tool_input: dict) -> tuple[str, bool]:
    """Esegue davvero il tool. Stessa logica di get_weather in
    weather_example.py, ma sincrona: qui non c'e' un motore che gestisce
    l'esecuzione al posto nostro, quindi la chiamiamo noi direttamente
    dentro il ciclo (vedi run())."""
    location = tool_input.get("location", "")
    unit = tool_input.get("unit", "celsius")
    data = WEATHER_DATA.get(location.strip().lower())
    if data is None:
        return f"No weather data for '{location}'.", True
    temp = round(data["temp_c"] * 9 / 5 + 32, 1) if unit == "fahrenheit" else data["temp_c"]
    unit_symbol = "F" if unit == "fahrenheit" else "C"
    return f"{temp}°{unit_symbol} and {data['condition']} in {location}", False


def run(user_prompt: str) -> str:
    client = anthropic.Anthropic()
    messages = [{"role": "user", "content": user_prompt}]
    final_text = ""

    # CONCETTO 7 (CONCETTI.md): questo e' il ciclo manuale che in
    # weather_example.py era descritto solo a parole (vedi la sezione 3 del
    # CONCETTI.md) ed eseguito internamente da query(). Qui lo scriviamo noi.
    for turn in range(1, MAX_TURNS + 1):
        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )
        # CONCETTO 8 (CONCETTI.md): response.stop_reason e' gia' qui,
        # leggibile direttamente ad ogni turno. Nessun include_partial_messages,
        # nessuno stream event grezzo da intercettare.
        raw_api_logger.log_response(response, turn)

        # CONCETTO 7 (CONCETTI.md): e' QUESTO controllo, non MAX_TURNS, il
        # meccanismo primario che chiude il loop in ogni caso normale.
        # MAX_TURNS e' solo un tetto di sicurezza per il caso patologico
        # (Claude che non smette mai di chiedere tool) -- la guida d'esame
        # elenca esplicitamente "setting arbitrary iteration caps as the
        # primary stopping mechanism" tra gli anti-pattern da evitare.
        if response.stop_reason != "tool_use":
            final_text = "".join(block.text for block in response.content if block.type == "text")
            break

        # CONCETTO 9 (CONCETTI.md): siamo NOI ad appendere il turno assistant
        # (inclusi i blocchi tool_use) alla conversazione. Nell'SDK questo
        # passaggio e' invisibile, gestito dal motore.
        messages.append({"role": "assistant", "content": response.content})

        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            content, is_error = execute_get_weather(block.input)
            result = {"type": "tool_result", "tool_use_id": block.id, "content": content}
            if is_error:
                result["is_error"] = True
            tool_results.append(result)

        # CONCETTO 9 (CONCETTI.md): e siamo sempre NOI ad appendere il turno
        # user con i risultati del tool. Confronta con lo UserMessage che
        # l'Agent SDK costruisce da solo (shared/message_logger.py).
        messages.append({"role": "user", "content": tool_results})
        raw_api_logger.log_tool_results(tool_results)
    else:
        raw_api_logger.logger.warning("Reached MAX_TURNS=%d without stop_reason=end_turn", MAX_TURNS)

    raw_api_logger.log_final(final_text, turn)
    return final_text


if __name__ == "__main__":
    raw_api_logger.configure_logging()
    # Stesso identico prompt di weather_example.py, per confrontare i due
    # log fianco a fianco a parita' di scenario (Atlantis include il
    # percorso di errore, is_error=True sopra).
    run("What's the weather in Paris and Tokyo? Also check the weather in 'Atlantis' for fun.")
