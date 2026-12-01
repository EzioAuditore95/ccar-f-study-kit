# stop_reason: Claude Agent SDK vs API Anthropic raw — Guida ai concetti

Documento di riferimento per riprendere in mano i concetti visti in questo
task, che ora ha **due script gemelli** sullo stesso scenario (un tool
meteo finto per Paris/Tokyo/Atlantis):

- `weather_example.py` — Claude Agent SDK. Sezioni 1-6.
- `weather_example_raw_api.py` — API Anthropic raw (ciclo manuale scritto
  a mano). Sezioni 7-10.

Ogni sezione rimanda al punto del codice dove il concetto si osserva
concretamente (vedi `lib/sdk_parser.py` per i commenti guidati del primo
script, `weather_example_raw_api.py` per il secondo).

Si collega direttamente alla guida ufficiale d'esame (`../exam-guide.pdf`):
**Domain 1, Task Statement 1.1** ("Design and implement agentic loops for
autonomous task execution") — in particolare il ciclo guidato da
`stop_reason` (`tool_use` vs `end_turn`) e l'attenzione a non usare
`max_turns` come meccanismo primario di terminazione (qui è solo una
sicurezza, non la condizione di uscita — vedi sezione 7).

---

## 1. Cos'è `stop_reason`

Ogni volta che si chiama Claude, la risposta include un campo che dice
**perché il modello ha smesso di generare testo**. Non è un dettaglio
tecnico marginale: è il meccanismo che guida qualsiasi "agente" che usa
strumenti (tool).

I due valori che ci interessano in questo esempio:

| Valore | Significato |
|---|---|
| `end_turn` | Claude ha finito, la risposta è completa |
| `tool_use` | Claude si è fermato perché vuole eseguire uno strumento (es. sapere il meteo) prima di continuare |

Idea chiave: **una singola domanda dell'utente può richiedere più
"andate e ritorni" verso l'API.** Claude non risponde sempre in un colpo
solo quando sono coinvolti degli strumenti — si ferma, aspetta un risultato,
poi riprende.

---

## 2. Cos'è un "tool" (strumento)

Claude non può eseguire codice da solo. Gli si fornisce una lista di
strumenti disponibili (nome, descrizione, schema dei parametri in JSON).
Quando Claude ha bisogno di un'informazione che non possiede — es. il meteo
di Parigi — invece di inventarsela, produce un blocco `tool_use`: una
richiesta esplicita *"esegui questa funzione con questi parametri"*.
Chi esegue davvero la funzione è il nostro codice, non Claude.

Nell'esempio, lo strumento è `get_weather` (dati meteo finti, hardcoded).

---

## 3. Il ciclo manuale (con l'API "grezza" di Anthropic)

Con l'API pura (senza Agent SDK), il ciclo va scritto a mano:

```
messaggi = [domanda dell'utente]

ripeti:
    risposta = chiama_claude(messaggi, tools=[...])

    se risposta.stop_reason == "end_turn":
        fine, restituisci il testo

    se risposta.stop_reason == "tool_use":
        risultato = esegui_lo_strumento(...)
        messaggi.aggiungi(risposta di Claude)       # la richiesta di tool_use
        messaggi.aggiungi(risultato dello strumento) # la risposta a quella richiesta
        # richiama di nuovo Claude con la conversazione aggiornata
```

Questo pseudocodice è ora implementato davvero in
`weather_example_raw_api.py` — vedi sezione 7.

---

## 4. Cosa cambia con il Claude Agent SDK

Il **Claude Agent SDK** (`claude-agent-sdk`, quello usato in
`weather_example.py`) è un livello completamente diverso: è lo stesso
motore di Claude Code (il tool che stai usando ora) impacchettato come
libreria Python. **Esegue lui l'intero ciclo descritto sopra**, dentro le
quinte — chiama Claude, vede `tool_use`, esegue lo strumento, appende il
risultato, richiama Claude di nuovo — senza che il nostro codice debba
scrivere quel ciclo.

Conseguenze pratiche, visibili nell'esempio:

- Non scriviamo noi `while stop_reason == tool_use`. Chiamiamo `query()`
  una sola volta e riceviamo uno *stream* di messaggi già pronti.
- Ogni `AssistantMessage` porta il proprio `stop_reason` (`tool_use`, poi
  `end_turn`): il ciclo lo esegue il motore, ma il motivo di arresto di
  ogni turno resta leggibile.
- `include_partial_messages=True` aggiunge gli eventi grezzi dello stream
  (`StreamEvent`, con `message_delta`). Questo script li usa per mostrare
  da dove arriva `stop_reason`, ma non servono per leggerlo.

> **Correzione del 04/11/2026.** Una prima versione di questo documento
> diceva che `AssistantMessage` non ha `stop_reason` e che l'unico modo per
> vederlo è `include_partial_messages=True`. Non è vero: la documentazione
> dell'Agent SDK e il sorgente della versione installata qui (0.2.145)
> danno ad `AssistantMessage` un campo `stop_reason` per turno.

---

## 5. Cos'è MCP e perché il tool si chiama `mcp__weather__get_weather`

**MCP (Model Context Protocol)** è il protocollo standard con cui l'Agent
SDK collega funzioni Python a Claude. Per registrare una funzione come
tool, la si "impacchetta" in un mini-server MCP che gira nello stesso
processo Python (`create_sdk_mcp_server`). Il nome del server (`weather`)
e il nome della funzione (`get_weather`) vengono combinati automaticamente
in `mcp__weather__get_weather` — è così che Claude lo vede e lo richiama.

---

## 6. I tipi di messaggio nello stream

| Tipo | Cosa rappresenta |
|---|---|
| `SystemMessage` | Informazioni di avvio della sessione (poco interessante per la demo) |
| `AssistantMessage` | Un turno di output di Claude: testo, oppure una richiesta `tool_use`, con il `stop_reason` di quel turno |
| `UserMessage` | **Qui compare il risultato del tool**, costruito automaticamente dal motore — non da noi |
| `StreamEvent` | Il flusso grezzo sottostante (solo con `include_partial_messages=True`): gli eventi da cui nasce `stop_reason` |
| `ResultMessage` | Riepilogo finale dell'intera sessione: costo, numero di turni, `stop_reason` finale |

---

## 7. Il ciclo manuale, ora implementato davvero

La sezione 3 descriveva il ciclo manuale dell'API grezza solo a parole
(pseudocodice). `weather_example_raw_api.py` lo traduce in codice reale,
usando il pacchetto `anthropic` invece del Claude Agent SDK: stesso tool
(`get_weather`), stesso scenario (Paris, Tokyo, Atlantis), stesso
`system_prompt` — ma qui la funzione `run()` scrive esplicitamente il
`for` che prima era solo descritto, e chiama `client.messages.create(...)`
a ogni turno invece di affidarsi a `query()`.

I due script risolvono **esattamente lo stesso problema**: eseguirli
entrambi e confrontare i log fianco a fianco è il modo più diretto per
vedere cosa cambia tra i due approcci.

**Nota sulla guida d'esame — cap di iterazioni come backstop, non come
meccanismo primario.** Domain 1, Task Statement 1.1 elenca esplicitamente,
tra le competenze richieste, questi anti-pattern da evitare nel controllo
del loop:

> Avoiding anti-patterns such as parsing natural language signals to
> determine loop termination, setting arbitrary iteration caps as the
> primary stopping mechanism, or checking for assistant text content as a
> completion indicator

Nel `for turn in range(1, MAX_TURNS + 1):` di `run()`, il controllo che
*davvero* fa terminare il loop in ogni caso normale è
`if response.stop_reason != "tool_use": break`, valutato a ogni turno
**prima** di arrivare al limite. `MAX_TURNS` non è il modo in cui il codice
decide che il task è finito: interviene solo nello scenario patologico in
cui Claude continuasse a richiedere tool all'infinito — è un tetto di
sicurezza (backstop), non la condizione di uscita. Il ramo `else` del `for`
(si esegue solo se il ciclo si esaurisce senza mai incontrare un `break`,
vedi sezione 11) logga proprio quel caso limite come un warning esplicito,
non come l'esito atteso — un modo idiomatico in Python per rendere visibile
la distinzione tra le due uscite possibili.

Un `while` con condizione `stop_reason != "end_turn"` e un contatore
separato sarebbe equivalente nella sostanza (controlla comunque
`stop_reason` a ogni turno, non viola l'anti-pattern), ma comunica
l'intento in modo più diretto: mette il criterio "vero" di terminazione in
prima posizione nella condizione del loop, invece che dentro il corpo. La
forma `for...range` scelta qui privilegia invece un'altra garanzia: rende
**strutturalmente impossibile** scrivere un loop infinito (il limite fa
parte della sintassi stessa del ciclo, non di una condizione che si
potrebbe dimenticare di scrivere o testare nel punto sbagliato).

---

## 8. `stop_reason` visibile senza trucchi

Con l'API grezza, `response.stop_reason` è un attributo diretto della
risposta di `client.messages.create(...)`, e il nostro codice lo usa per
decidere se continuare il ciclo. Con l'Agent SDK lo stesso valore arriva su
ogni `AssistantMessage` (`message.stop_reason`) e, alla fine, sul
`ResultMessage`. Con `include_partial_messages=True` si vedono anche gli
eventi grezzi da cui proviene (vedi sezione 4).

È la stessa informazione, letta in due punti diversi. Ciò che cambia è
**chi la usa**: nell'API grezza decide il nostro ciclo, nell'Agent SDK
decide il motore e il nostro codice si limita a osservarla.

---

## 9. Chi costruisce i messaggi assistant e tool_result

Con l'API grezza, il nostro codice deve appendere a mano sia il turno
`assistant` (con i blocchi `tool_use` restituiti da Claude) sia il turno
`user` successivo (con i `tool_result` che abbiamo calcolato noi):

```python
messages.append({"role": "assistant", "content": response.content})
...
messages.append({"role": "user", "content": tool_results})
```

Con l'Agent SDK questo passaggio è invisibile: è il motore a costruire e
"appendere" da solo lo `UserMessage` con i risultati del tool, non appena
il tool ha finito (vedi il ramo `UserMessage` in
`shared/message_logger.py::log_message`, riusato anche da questo task).
Chi scrive lo script API-grezza si assume esplicitamente quella
responsabilità.

---

## 10. Autenticazione: API key esplicita vs sessione CLI

Il Claude Agent SDK riusa la sessione della CLI `claude` già autenticata
sulla macchina (login `claude` / `ant auth login`): non serve alcuna
variabile d'ambiente aggiuntiva, come si vede in `weather_example.py`.

Il pacchetto `anthropic` grezzo, invece, **non eredita quella sessione**:
`anthropic.Anthropic()` richiede `ANTHROPIC_API_KEY` nell'ambiente (o un
profilo `ant auth login` equivalente). È una differenza pratica da
ricordare quando si passa da un approccio all'altro: uno script che
funziona con l'Agent SDK non funziona automaticamente con l'API grezza
solo perché si è loggati su Claude Code.

---

## 11. Gli elementi tecnici usati nel codice

Cose che si vedono nel codice ma non sono concetti di Claude in sé — sono
meccanismi di Python o funzioni specifiche dell'SDK/API. Riferimento
rapido:

| Elemento | Cos'è |
|---|---|
| `async def` | Definisce una funzione **asincrona**: può "mettersi in pausa" (con `await`) mentre aspetta qualcosa (es. una risposta di rete) senza bloccare il resto del programma. `get_weather` e `run` sono `async def` perché aspettano I/O di rete. |
| `await` | Dentro una funzione `async def`, mette in pausa l'esecuzione finché l'operazione asincrona non è completata (es. `await query(...)` — anche se qui non appare esplicito perché usiamo `async for`, che lo fa implicitamente a ogni iterazione). |
| `async for` | Come un normale `for`, ma itera su uno **stream asincrono** (un *async generator*): ogni messaggio arriva quando è pronto, senza aspettare che tutti gli altri siano già arrivati. È così che riceviamo i messaggi di `query()` uno alla volta, man mano che il motore li produce. |
| `asyncio.run(...)` | Punto di ingresso per eseguire codice asincrono da uno script normale (sincrono). Lo script parte con `if __name__ == "__main__":` e usa `asyncio.run(run(...))` per "accendere" il ciclo asincrono una volta sola, in fondo al file. |
| `query(prompt=..., options=...)` | Funzione del `claude_agent_sdk`: avvia la conversazione e restituisce un async generator di messaggi (`SystemMessage`, `AssistantMessage`, `UserMessage`, `StreamEvent`, `ResultMessage`, ...). È il punto d'ingresso di tutto l'esempio. |
| `@tool(nome, descrizione, schema)` | Decoratore dell'SDK: trasforma una funzione `async def` in un tool utilizzabile da Claude, generando anche la definizione che viene inviata al modello. |
| `create_sdk_mcp_server(name=..., tools=[...])` | Funzione dell'SDK: crea un server MCP in-process che espone i tool decorati; il risultato va passato a `ClaudeAgentOptions.mcp_servers`. |
| `ClaudeAgentOptions(...)` | Oggetto di configurazione della sessione: system prompt, tool disponibili, server MCP, numero massimo di turni, ecc. |
| `sdk_parser` | **Non fa parte dell'SDK** — è il nostro modulo (`lib/sdk_parser.py`), scritto per questa demo, che si occupa solo di stampare/loggare i messaggi in modo leggibile. Non contiene logica di Claude, solo formattazione. La formattazione di base (AssistantMessage/UserMessage/SystemMessage) è delegata a `../shared/message_logger.py`, **condiviso con gli altri task** (es. `hello-world/`); qui restano solo `log_stream_event()` e la spiegazione di `stop_reason` nel `ResultMessage`, specifiche di questa demo. |
| `configure_logging()` (da `shared/`) | Oltre a stampare a schermo, scrive un file di log per ogni run in `stop_reason/logs/` (cartella creata automaticamente, un file `.log` per esecuzione, nome basato sull'orario). La cartella `logs/` è sempre quella del task che lancia lo script, non quella di `shared/` — vedi `_project_log_dir()` in `../shared/message_logger.py`. |
| `sys.path.insert(0, ...)` | In `weather_example.py`/`weather_example_raw_api.py`, aggiunge la root del repository a `sys.path` prima di importare `lib` / `shared`, così l'import funziona indipendentemente dalla cwd da cui si lancia lo script. |
| `logging.getLogger(...)` / `logger.info(...)` / `logger.debug(...)` | Modulo standard di Python per i log. `info` stampa sempre (livello di default), `debug` stampa solo se il logging è configurato a un livello più dettagliato — per questo `SystemMessage` (poco interessante) usa `debug` mentre il resto usa `info`. |
| `type(message).__name__` | Trucco Python per ottenere il nome della classe di un oggetto come stringa (es. `"AssistantMessage"`), usato per capire "che tipo di messaggio è questo?" e decidere come formattarlo. |
| `anthropic.Anthropic()` | Client del pacchetto `anthropic` (API raw, non Agent SDK). A differenza dell'Agent SDK, richiede `ANTHROPIC_API_KEY` nell'ambiente (vedi sezione 10). |
| `client.messages.create(model=..., max_tokens=..., tools=..., messages=...)` | La chiamata all'API grezza equivalente a `query(...)`: qui però `model` e `max_tokens` sono **obbligatori**, e la risposta è un singolo oggetto `Message`, non uno stream. |
| `response.stop_reason` | Attributo diretto della risposta (stringa: `"tool_use"`, `"end_turn"`, ...). Vedi sezione 8 per il confronto con l'Agent SDK. |
| `response.content` | Lista di blocchi con `.type` **stringa** (`"text"`, `"tool_use"`, `"thinking"`) — non classi come `TextBlock`/`ToolUseBlock` dell'Agent SDK. `shared/raw_api_logger.py::_format_block` ne fa la formattazione, speculare a `format_block` in `message_logger.py`. |
| `{"type": "tool_result", "tool_use_id": ..., "content": ..., "is_error": ...}` | Il dict che rappresenta un risultato di tool nell'API grezza: va costruito e appeso a mano (sezione 9), non arriva già pronto come nell'Agent SDK. |
| `for ... else` | Costrutto Python: la clausola `else` di un `for` si esegue **solo se il ciclo si esaurisce senza mai incontrare un `break`**. Qui distingue "terminato per `stop_reason` (successo)" da "terminato per `MAX_TURNS` esaurito (caso limite)" senza bisogno di un flag booleano separato — vedi sezione 7. |

---

## 12. Mappa concetti → codice

| Concetto | Dove osservarlo |
|---|---|
| Definizione dello strumento (tool) | `weather_example.py`, decoratore `@tool(...)` su `get_weather` |
| "Impacchettamento" MCP del tool | `weather_example.py`, `create_sdk_mcp_server(...)` |
| Attivazione del flusso grezzo (eventi da cui arriva `stop_reason`) | `weather_example.py`, `include_partial_messages=True` in `ClaudeAgentOptions` |
| Ciclo agentico eseguito dal motore (non da noi) | `weather_example.py`, funzione `run()`, `async for message in query(...)` |
| `stop_reason` grezzo (`tool_use` / `end_turn`) | `lib/sdk_parser.py`, funzione `log_stream_event()` |
| Risultato del tool "appeso" automaticamente alla conversazione | `../shared/message_logger.py`, ramo `UserMessage` dentro `log_message()` (condiviso tra i task, riusato da `lib/sdk_parser.py`) |
| `stop_reason` finale della sessione | `lib/sdk_parser.py`, ramo `ResultMessage` dentro `log_message()` |
| Ciclo manuale scritto a mano (API raw) | `weather_example_raw_api.py`, funzione `run()`, `for turn in range(...)` |
| `stop_reason` letto direttamente, senza trucchi | `weather_example_raw_api.py`, `response.stop_reason`; loggato da `shared/raw_api_logger.py::log_response` |
| Costruzione a mano di assistant/tool_result | `weather_example_raw_api.py`, `run()`, le due chiamate `messages.append(...)` |
| Autenticazione via `ANTHROPIC_API_KEY` | `weather_example_raw_api.py`, `anthropic.Anthropic()` (nessuna opzione equivalente a `ClaudeAgentOptions`) |
| Cap di iterazioni come backstop, non come meccanismo primario (anti-pattern guida d'esame) | `weather_example_raw_api.py`, `run()`, `if response.stop_reason != "tool_use": break` dentro il `for`; il ramo `else` del `for` logga il caso limite |

---

## Concetto centrale da portarsi a casa

Anche usando il Claude Agent SDK, **sotto sotto avviene esattamente lo
stesso meccanismo dell'API grezza**: `stop_reason` che guida un ciclo di
richieste finché il modello non ha finito. La differenza è che il ciclo lo
gestisce il motore: `stop_reason` resta leggibile su ogni
`AssistantMessage`, ma a decidere cosa fare dopo non è il nostro codice.

Con `weather_example_raw_api.py` questo confronto diventa concreto: stesso
tool, stesso scenario, due script che arrivano allo stesso risultato per
strade diverse. Il ciclo `stop_reason` → esegui tool → appendi risultato
→ richiama, che l'Agent SDK gestisce dietro le quinte, con l'API grezza va
scritto (ed è quindi visibile) riga per riga — inclusa l'autenticazione,
che smette di essere "gratuita".
