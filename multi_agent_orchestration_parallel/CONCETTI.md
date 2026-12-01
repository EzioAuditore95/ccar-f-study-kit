# multi_agent_orchestration_parallel: decompose → route → aggregate — Guida ai concetti

Questo task si collega alla guida ufficiale d'esame (`../exam-guide.pdf`):
**Domain 1, Task Statement 1.2/1.3** (pattern coordinator-subagent, con
**spawning parallelo** di più subagenti e **aggregazione dei risultati** —
la parte lasciata esplicitamente fuori scope da `coordinator_agent_basic/`)
e **Task Statement 1.6** (decomposizione di un task in sotto-task
indipendenti, come alternativa al semplice prompt chaining). Riusa anche
la tecnica di output strutturato di **Domain 4, Task 4.3**, già vista in
`decision_making/code_driven_example.py`, applicata qui non a una
classificazione ma a una decomposizione.

Nasce da una domanda diretta: nelle implementazioni precedenti di questo
repository era possibile distinguere chiaramente **1) analisi/decomposizione
del task, 2) valutazione della complessità e routing (singolo agente /
più agenti / più agenti in parallelo), 3) aggregazione degli output**?
La risposta onesta era no — vedi sezione 1. Questo task esiste apposta per
rendere quei tre step **espliciti, separati e ispezionabili nel codice**,
non impliciti dentro un unico system prompt.

Due script, stesso pattern: `main.py` (Claude Agent SDK) e
`main_raw_api.py` (API Anthropic raw, sezione 9).

---

## 1. Perché i task precedenti non distinguevano questi tre step

| | `decision_making/` | `coordinator_agent_basic/` | `multi_agent_orchestration_parallel/` |
|---|---|---|---|
| Decomposizione | Assente: il ticket è un'unità atomica | Assente: il ticket è un'unità atomica | **Esplicita**: `decompose()` produce una lista di sotto-domini indipendenti (anche vuota) |
| Valutazione complessità + routing | N/A (nessuna scelta su "quanti agenti") | Fan-out **fisso**: sempre 1 ticket -> 1 subagente | **Variabile**: `route_and_execute()` sceglie 0 / 1 / N agenti in base a `len(domains)` |
| Esecuzione parallela | Mai | Mai (un solo subagente alla volta) | **Sì**, quando N >= 2 (`asyncio.gather`) |
| Aggregazione | N/A (un solo output) | Relay banale di un solo risultato | **Reale**: `aggregate()` combina 0, 1 o N risultati in un'unica risposta |

In `decision_making/` non c'è decomposizione perché il problema (smistare
UN ticket) non lo richiede. In `coordinator_agent_basic/` il coordinator
sceglie CHI si occupa del ticket, ma sempre esattamente un subagente — il
"routing" è in realtà solo una classificazione categoriale, non una vera
decisione sulla topologia di esecuzione. Qui, per la prima volta, la
domanda "quanti agenti servono, e come li eseguo?" ha una risposta che
**varia da richiesta a richiesta** ed è visibile come ramo di codice
esplicito (sezione 5).

---

## 2. Lo scenario: un assistente di ricerca prodotto

Un cliente fa una domanda su un prodotto (prezzo, specifiche, recensioni,
spedizione — o nessuno di questi, es. un saluto). `PRODUCT_DB` è un
catalogo in memoria con due prodotti, scelto abbastanza ricco da rendere
l'aggregazione osservabile (es. l'AeroPhone X non si spedisce in Italia —
un dettaglio che l'ultimo step deve saper riportare, non inventare).
Quattro tool, uno per dominio (`get_pricing`, `get_specs`, `get_reviews`,
`get_shipping`), ciascuno con un solo parametro (`product`) — stessa
struttura delle azioni di `model_driven_example.py`, ma qui ogni WORKER
(sezione 4) ne vede uno solo, non tutti insieme.

---

## 3. Step 1 — `decompose()`: analisi e decomposizione

Un'unica chiamata con **output strutturato** (`output_format` lato SDK,
tool forzato lato raw — stessa tecnica di `code_driven_example*.py`),
schema `{"product": string, "domains": array di enum}`. Il punto
distintivo rispetto alla classificazione di `code_driven_example.py`:
`domains` può contenere **zero, uno o più** valori — non è mai forzato a
un singolo valore. È qui, non nel routing, che si "capisce" quanti
sotto-problemi indipendenti contiene la richiesta. Nessun tool
applicativo, nessun agente ancora coinvolto: la decomposizione è pura
comprensione del linguaggio naturale, esattamente come la classificazione
di `code_driven_example.py`.

---

## 4. Step 2 — `route_and_execute()`: routing come codice puro

Il punto centrale del task. La scelta tra le tre topologie di esecuzione
è **`if`/`elif` su `len(domains)`**, non un altro prompt:

```python
if not domains:
    return []                                    # 0 agenti: risposta diretta
if len(domains) == 1:
    return [await run_domain_worker(...)]        # 1 agente: sequenziale
return await asyncio.gather(*(...))               # N agenti: paralleli
```

Stesso principio di `decision_tree.py` in `decision_making/` (una
decisione deterministica, testabile senza chiamare Claude di nuovo) — ma
applicato non a un'AZIONE applicativa, bensì alla **topologia di
esecuzione stessa** (quanti agenti, sequenziali o paralleli). È la
risposta diretta alla domanda che ha originato questo task: sì, ora
"valutazione della complessità" e "routing" sono un passo isolabile e
guardabile a colpo d'occhio, non annegato dentro un system prompt.

Ogni "worker" (`run_domain_worker()`) è competente su UN SOLO dominio: **legge
solo** il nome del prodotto e il testo della richiesta, chiama il proprio
tool, risponde in 1-2 frasi — non vede gli altri domini né la
decomposizione completa.

---

## 5. Il parallelismo reale, e perché non è il tool "Agent"

Quando `len(domains) >= 2`, `route_and_execute()` usa `asyncio.gather()`
su più chiamate a `run_domain_worker()` — **N sessioni `query()`
indipendenti**, ciascuna con le proprie `ClaudeAgentOptions`, lanciate
concorrentemente dal NOSTRO codice Python. Non è il tool built-in `Agent`
di `coordinator_agent_basic/main.py`: nessun `AgentDefinition`, nessuna
esecuzione asincrona gestita dal motore con notifica di completamento.

Perché questa scelta, e non riusare `Agent`/`AgentDefinition`? Due motivi
concreti, verificati:

- **Qui la scelta di quali worker lanciare è già stata presa in modo
  deterministico da `route_and_execute()`** (in base a `decomposition["domains"]`):
  non serve un'altra chiamata a Claude che "decida" a chi delegare, come
  invece serviva in `coordinator_agent_basic/` (dove il coordinator
  doveva scegliere lui stesso, con un tool_use, QUALE subagente). Il tool
  `Agent` risolve un problema di *scelta*; qui la scelta è già stata
  risolta dallo step 1 — resta solo da *eseguire*, ed `asyncio.gather` su
  chiamate `query()` ordinarie basta.
- **Ogni worker è una sessione `query()` a sé stante**, con `allowed_tools`
  limitato al proprio tool di dominio: non c'è nessun server MCP condiviso
  tra "coordinator" e worker nella stessa sessione, quindi non si
  ripresenta il problema di visibilità di `coordinator_agent_basic/`
  (sezione 6 di quel `CONCETTI.md`) — non serve un `can_use_tool`, non
  serve un modello più capace per "recuperare" da un bypass, perché non
  c'è nessun bypass possibile: ogni worker vede solo il proprio tool, punto.

La prova che l'esecuzione è DAVVERO parallela (non solo scritta con
`asyncio.gather` ma eseguita in sequenza sotto il cofano) si osserva nei
log: eseguendo la richiesta a 4 domini, le quattro chiamate
`mcp__domain_data__get_*` compaiono nel file di log con timestamp entro
circa un secondo e mezzo l'una dall'altra — quattro processi CLI
indipendenti in esecuzione nello stesso momento, non quattro round-trip
sequenziali.

---

## 6. Step 3 — `aggregate()`: composizione della risposta finale

Un'unica chiamata di sintesi, senza alcun tool: riceve la richiesta
originale e i risultati già raccolti (0, 1 o N) e produce un'unica
risposta coerente per il cliente. Il punto interessante è che **la stessa,
identica funzione** gestisce tutti e tre i rami dello step precedente,
senza casi speciali — con 0 risultati si limita a rispondere educatamente
alla richiesta (es. un saluto), con N risultati li intreccia in un testo
naturale invece di limitarsi a concatenarli. Verificato eseguendo lo
script: con 4 domini, la risposta finale non è una lista label-per-label
ma un paragrafo che integra prezzo, specifiche, recensioni e spedizione in
modo fluido — è sintesi, non concatenazione.

---

## 7. Un bug reale trovato eseguendo lo script: `max_turns=1` non basta sempre

Come già osservato in `decision_making/CONCETTI.md` (sezione 8), il
motore implementa `output_format` con un tool interno automatico
(`StructuredOutput`, visibile nei log) che di solito richiede un solo
turno ma **a volte ne richiede due**. In `code_driven_example.py` questo
resta un'osservazione a margine; qui è stato un **fallimento vero**: la
prima versione di `DECOMPOSE_OPTIONS` usava `max_turns=1` (per analogia
con `code_driven_example.py`), e sulla richiesta con `domains=[]` (un
saluto, il caso più "ambiguo" da decomporre) `query()` ha sollevato
`ResultError: Reached maximum number of turns (1)` — un'eccezione dura,
non un `ResultMessage` vuoto da gestire con calma. Alzare `max_turns` a 2
ha risolto il problema in modo permanente (non è più ricomparso su
esecuzioni successive). Lezione pratica: quando si usa `output_format`,
`max_turns=1` è un'ottimizzazione prematura, non un valore sicuro di
default — va lasciato un margine anche quando "sulla carta" una singola
chiamata dovrebbe bastare.

> **Nota del 04/11/2026.** Il tool interno `StructuredOutput` e i suoi due
> turni sono un comportamento **osservato** nei log di questo repository,
> non documentato: la documentazione e il sorgente pubblico dell'Agent SDK
> non ne parlano. Il fallimento documentato dell'output strutturato è il
> sottotipo `error_max_structured_output_retries` del `ResultMessage`. La
> lezione resta valida come pratica (lasciare margine a `max_turns`), non
> come regola d'esame.

---

## 8. Elementi tecnici del codice

| Elemento | Cos'è |
|---|---|
| `decompose()` | Unica chiamata con `output_format`; produce `{"product": str, "domains": [str, ...]}`, mai un'azione o una delega. |
| `route_and_execute()` | Routing deterministico su `len(domains)`: 0 -> `[]`, 1 -> singola `await`, N -> `asyncio.gather`. |
| `run_domain_worker()` | Una sessione `query()` indipendente, con un solo tool nel proprio `allowed_tools` — non un subagente `AgentDefinition`. |
| `asyncio.gather(*workers)` | Lancia N coroutine `query()` concorrentemente; il completamento è la lista dei risultati, nello stesso ordine dei worker passati. |
| `aggregate()` | Chiamata di sintesi senza tool; stessa funzione per 0/1/N risultati. |
| `StructuredOutput` (tool interno, osservabile nei log) | Come in `decision_making/CONCETTI.md` sezione 8: il motore lo usa per implementare `output_format`; a volte richiede 2 turni, non 1 — causa del bug in sezione 7. |

---

## 9. La versione API raw: `AsyncAnthropic`, non il client sincrono

`main_raw_api.py` è il primo script `_raw_api` di questo repository a
usare `asyncio` e `anthropic.AsyncAnthropic` invece del client sincrono
`anthropic.Anthropic()` usato altrove (`stop_reason/`,
`decision_making/`, `coordinator_agent_basic/main_raw_api.py`). Non è
stilistico: senza un client asincrono, `asyncio.gather` su più
`client.messages.create()` non produrrebbe **nessuna** concorrenza reale —
le chiamate HTTP del client sincrono bloccano comunque una dopo l'altra.
Verificato con un client Anthropic simulato (nessuna chiamata di rete,
niente `ANTHROPIC_API_KEY` disponibile in questo ambiente): 4 worker con
una latenza artificiale di 0.3s per chiamata, 2 chiamate ciascuno,
completano in ~0.6s totali con `AsyncAnthropic` + `gather` — la prova che
sarebbero stati ~2.4s se eseguiti in sequenza.

Corrispondenze dirette con `main.py`:

| Concetto | `main.py` (SDK) | `main_raw_api.py` (API raw) |
|---|---|---|
| Decomposizione | `output_format` (JSON schema) | Tool forzato (`tool_choice={"type": "tool", "name": "decompose_request"}`), come `code_driven_example_raw_api.py` |
| Worker | Sessione `query()` indipendente con un tool | Ciclo manuale `tool_use -> tool_result -> testo finale` (`tool_choice="auto"`), come `run_subagent()` in `coordinator_agent_basic/main_raw_api.py` |
| Parallelismo | `asyncio.gather` su N `query()` (N processi CLI indipendenti) | `asyncio.gather` su N `client.messages.create()` (N richieste HTTP concorrenti nello stesso processo) |
| Aggregazione | Chiamata `query()` senza tool | Chiamata `client.messages.create()` senza tool |

Differenza pratica sul turno extra dei worker: qui, a differenza del
worker "azione" di `coordinator_agent_basic/main_raw_api.py` (che si
fermava subito dopo `stop_reason == "tool_use"`, senza sprecare una
chiamata per un messaggio di cortesia — CONCETTI.md di quel task, sezione
13), il worker di QUESTO task ha bisogno di quel turno in più: `aggregate()`
si aspetta una risposta testuale da ogni dominio, non solo la conferma
dell'esecuzione di un tool.

**Nota**: nessun `ANTHROPIC_API_KEY` disponibile nell'ambiente in cui
questo file è stato scritto — la logica è stata validata con un client
simulato (nessuna chiamata di rete reale), non con un'esecuzione contro
l'API vera.

---

## 10. Mappa concetti → codice

| Concetto | `main.py` | `main_raw_api.py` |
|---|---|---|
| Decomposizione (step 1) | `decompose()`, `DECOMPOSITION_SCHEMA` | `decompose()`, `DECOMPOSITION_TOOL` (forzato) |
| Routing come codice puro (step 2) | `route_and_execute()` | `route_and_execute()` |
| Worker di dominio | `run_domain_worker()`, `_worker_options()` | `run_domain_worker()`, `_worker_system_prompt()` |
| Parallelismo reale | `asyncio.gather` su `query()` | `asyncio.gather` su `client.messages.create()` (client asincrono) |
| Aggregazione (step 3) | `aggregate()` | `aggregate()` |
| Bug reale: `max_turns` insufficiente per `output_format` | `DECOMPOSE_OPTIONS`, commento CONCETTO 3bis | N/A (tool forzato, non `output_format`: nessun turno nascosto) |

---

## Concetto centrale da portarsi a casa

"Coordinator-subagent" non è un pattern binario (un coordinator, un
subagente): la vera domanda architetturale è **quanti agenti servono per
QUESTA richiesta specifica**, e la risposta può essere zero, uno o molti
— idealmente eseguiti in parallelo quando sono indipendenti fra loro.
Separare esplicitamente "capire di cosa ho bisogno" (decomposizione) da
"quanti agenti servono e come li eseguo" (routing) da "come compongo i
risultati in una risposta" (aggregazione) non è solo più leggibile: rende
ciascuno step testabile, sostituibile e osservabile per conto proprio —
lo si è visto letteralmente eseguendo lo script, dal log dei timestamp
concorrenti (sezione 5) al bug di `max_turns` isolato e corretto in un
singolo punto (sezione 7), senza dover toccare gli altri due step.
