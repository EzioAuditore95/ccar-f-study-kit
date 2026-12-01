# decision_making: routing vs model-driven — Guida ai concetti

Questo task si collega direttamente alla guida ufficiale d'esame
(`../exam-guide.pdf`): **Domain 1, Task Statement 1.1** elenca esplicitamente
*"the distinction between model-driven decision-making (Claude reasons about
which tool to call next based on context) and pre-configured decision trees
or tool sequences"* — è esattamente il confronto dimostrato qui, con **due
pattern messi fianco a fianco sullo stesso scenario**. Anche **Domain 4,
Task Statement 4.3** ("Enforce structured output using tool use and JSON
schemas") è centrale: descrive i meccanismi usati per far rispondere Claude
con dati strutturati nella metà "routing" del task.

Il task ha **quattro script**, organizzati in due coppie gemelle (SDK vs API
raw), una per ciascun pattern:

- **Pattern "routing"** (Claude classifica, il codice decide):
  `code_driven_example.py` (SDK, sezioni 1-6) e
  `code_driven_example_raw_api.py` (API raw, sezioni 7-10). Nessuno dei
  due contiene un ciclo agentico: Claude viene chiamato una sola volta per
  ticket, solo per classificare.
- **Pattern "model-driven"** (Claude decide anche l'azione):
  `model_driven_example.py` (SDK, sezioni 11-12) e
  `model_driven_example_raw_api.py` (API raw, sezione 13). Qui c'è un vero,
  piccolo ciclo agentico: Claude sceglie e chiama uno tra più tool azione.

La sezione 14 confronta i due pattern direttamente, sugli stessi 4 ticket di
esempio.

---

## 1. Il pattern "routing": Claude classifica, il codice decide

Negli esempi di `stop_reason/`, era Claude a decidere quale tool chiamare e
quando fermarsi — un ciclo *guidato dal modello*. Qui il flusso è diverso e
molto più comune in produzione per compiti di smistamento (ticket di
supporto, email in arrivo, richieste di moderazione):

1. Claude legge un messaggio e produce **solo una classificazione**
   strutturata (categoria, urgenza, sentiment) — non decide un'azione, non
   chiama nessun tool applicativo.
2. Un **albero di decisione hardcoded**, scritto in anticipo da chi
   sviluppa il sistema, prende quella classificazione e decide l'azione da
   intraprendere con un semplice if/elif.

La differenza è netta: nel punto 1 Claude "capisce" un testo ambiguo scritto
in linguaggio naturale (cosa che il codice normale non sa fare); nel punto 2
la decisione è completamente deterministica, prevedibile, testabile senza
alcuna chiamata al modello — vedi `decision_tree.py` (sezione 4).

---

## 2. Differenza rispetto a un ciclo agentico

In `stop_reason/weather_example.py`, il ciclo "chiedi a Claude → se vuole un
tool, eseguilo → richiedi a Claude" può ripetersi più volte, e la domanda
"quale tool chiamare, e quando fermarsi" è decisa da Claude turno per turno.

Qui, invece:

- Claude viene interpellato **una sola volta per ticket** (`max_turns=1`
  lato SDK; una singola `client.messages.create()` lato raw API).
- Non c'è nessun tool che il nostro codice esegue per conto di Claude: la
  sua unica "uscita" è un oggetto dati (la classificazione).
- Non c'è nulla su cui "ri-chiamare" Claude: la decisione successiva
  (`decision_tree.route(...)`) è codice puro, non un'altra chiamata API.

In breve: `stop_reason/` mostra *come funziona* un ciclo agentico;
`decision_making/` mostra *quando non serve* — perché il modello serve solo
a interpretare linguaggio naturale, non a orchestrare l'azione successiva.

---

## 3. Output strutturati: garantire una risposta conforme a uno schema

Per poter passare la classificazione a un `if/elif`, serve la garanzia che
Claude risponda **sempre** con dati nella forma attesa (`category`,
`urgency`, `sentiment`, coi valori giusti) — non con una frase discorsiva
tipo "sembra un problema di fatturazione urgente".

Entrambe le superfici (Claude Agent SDK e API Anthropic raw) offrono un
meccanismo per questo, ma **meccanismi diversi** (vedi sezione 8 per il
confronto diretto):

- **API raw**: un tool con uno schema JSON, invocato con `tool_choice`
  *forzato* su quel tool specifico — Claude è obbligato a produrre un
  `tool_use` con quello schema, non può rispondere con solo testo.
- **Agent SDK**: il campo `output_format` di `ClaudeAgentOptions`, che
  accetta lo stesso tipo di schema JSON e garantisce che la risposta finale
  sia conforme.

In entrambi i casi lo schema elimina gli errori di sintassi JSON (Claude non
può "sbagliare le virgolette"), ma non garantisce la correttezza semantica
(potrebbe comunque classificare male un ticket ambiguo) — un limite descritto
esplicitamente nella guida d'esame, Domain 4/Task 4.3.

---

## 4. L'albero di decisione (`decision_tree.py`): zero chiamate a Claude

`decision_tree.py` è l'unico file di questo task che **non importa né
`claude_agent_sdk` né `anthropic`**. Contiene una sola funzione,
`route(classification: dict) -> dict`, che fa branch prima su `category`,
poi su `urgency`/`sentiment` all'interno di ogni categoria — un vero albero
if/elif annidato, "pre-configurato" nel senso della guida d'esame (Domain 1,
Task 1.1): le regole sono scritte in anticipo da chi sviluppa il sistema,
non inventate a runtime da un modello.

Il file ha anche un blocco `if __name__ == "__main__":` con 4 classificazioni
scritte a mano (nessuna chiamata API): eseguendo `python3 decision_tree.py`
si vede l'albero funzionare in totale isolamento da Claude — la prova più
diretta che qui la "decisione" non ha nulla a che fare col modello.

---

## 5. Perché `decision_tree.py` è importato e non duplicato

Negli altri task di questo repository (es. `WEATHER_DATA` in
`stop_reason/weather_example.py` vs `weather_example_raw_api.py`), i dati e
la logica di dominio sono **volutamente duplicati** in ciascuno dei due
script gemelli, per tenerli indipendenti e confrontabili fianco a fianco.

Qui si fa una scelta diversa e consapevole: `decision_tree.py` viene
**importato identicamente** da entrambi gli script (`from decision_tree
import route`). Il motivo è che l'albero di decisione *è* il concetto
centrale da dimostrare: la stessa, identica funzione deve produrre la stessa
azione indipendentemente da come è stata ottenuta la classificazione (SDK o
API raw). Duplicarlo indebolirebbe proprio il punto che il task vuole fare.

`SYSTEM_PROMPT`, lo schema di classificazione e `SAMPLE_TICKETS` restano
invece duplicati tra i due script, secondo la convenzione consueta — sono
dati/configurazione della chiamata a Claude, non l'albero di decisione.

---

## 6. I quattro ticket di esempio e le rotte che attivano

| # | Ticket (riassunto) | Classificazione attesa | Azione |
|---|---|---|---|
| 1 | Addebito doppio, cliente arrabbiato | billing / high / negative | `escalate_to_billing_lead` |
| 2 | App si blocca, blocca il lavoro del team | technical / high | `escalate_to_engineering` |
| 3 | Come cambio l'email del mio account? | account / low | `self_service_kb_link` |
| 4 | Complimenti per la nuova dashboard | general / positive | `auto_thank_you_reply` |

Sono scelti apposta per attivare quattro rami diversi dell'albero in
`decision_tree.py` — non sono solo dati di test, sono lo strumento con cui
si "vede" l'albero funzionare su input realistici invece che su dict scritti
a mano.

---

## 7. Perché comunque due implementazioni, pur senza ciclo agentico

La convenzione di questo repository (vedi `CLAUDE.md`) rende la doppia
implementazione SDK + API raw opzionale quando il task non coinvolge un
ciclo agentico o tool use. Qui si è scelto comunque di fornirle entrambe,
perché il confronto interessante non è più "chi scrive il ciclo agentico"
(nessuno dei due), ma **"come si garantisce un output strutturato sulle due
superfici"** — un confronto diretto e concreto, non solo teorico, sulle due
tecniche viste nella guida d'esame (Domain 4, Task 4.3).

`code_driven_example_raw_api.py` è inoltre più semplice di
`weather_example_raw_api.py`: niente `for turn in range(MAX_TURNS)`, niente
`tool_result` da costruire e rimandare indietro — una sola chiamata basta,
perché il tool non viene mai eseguito davvero (vedi sezione 8).

---

## 8. Stesso obiettivo, due meccanismi diversi

| | API raw (`code_driven_example_raw_api.py`) | Agent SDK (`code_driven_example.py`) |
|---|---|---|
| Meccanismo | Tool `classify_ticket` + `tool_choice={"type": "tool", "name": "classify_ticket"}` (forzato) | `ClaudeAgentOptions(output_format={"type": "json_schema", "schema": ...})` |
| Cosa garantisce | Claude È OBBLIGATO a produrre un blocco `tool_use` con quello schema | La risposta finale è conforme allo schema indicato |
| Il tool viene eseguito? | No: si legge solo `tool_use_block.input`, nessun `tool_result` inviato | N/A — non definiamo alcun tool applicativo |
| `tool_choice` equivalente lato SDK? | — | **Non esiste**: `ClaudeAgentOptions` non ha alcun campo tipo `tool_choice` |

L'ultima riga è il punto più interessante: l'API raw permette di *forzare*
esplicitamente quale tool Claude deve chiamare (`tool_choice`, con le
opzioni `"auto"`/`"any"`/forzato — Domain 4, Task 4.3 della guida d'esame).
L'Agent SDK non espone nulla di equivalente: la classificazione strutturata
è garantita da un meccanismo diverso e nativo (`output_format`), non da un
tool "nostro" forzato.

> **Guida d'esame vs documentazione attuale (04/11/2026).** All'esame
> `tool_choice` va saputo come lo descrive la guida (4.3-K2): `"any"` e il
> tool forzato sono le risposte giuste. Solo come nota pratica, letta nella
> documentazione e non verificata qui: sui modelli più recenti (Opus 5.5,
> Sonnet 5.5, Fable 5.1) `"any"` e il tool forzato risultano non supportati,
> e l'alternativa è l'output strutturato nativo
> dell'API (`output_config={"format": ...}`, GA; il vecchio `output_format`
> dell'API è deprecato, mentre nell'Agent SDK l'opzione resta
> `output_format`). Haiku 4.5, usato qui, non ha
> questo limite.

Nota pratica emersa eseguendo `code_driven_example.py`: nei log `output_format`
compare come un tool automatico chiamato `StructuredOutput`
(`stop_reason=tool_use`, `num_turns=2`). È un'**osservazione**, non un
comportamento documentato: né la documentazione dell'Agent SDK né il suo
sorgente pubblico ne parlano (verificato il 04/11/2026), quindi può
cambiare fra una versione e l'altra. È comunque un dettaglio implementativo
del harness, invisibile e non configurabile da
questo script: noi non lo definiamo, non compare in `allowed_tools`, e non
scriviamo alcun codice per "eseguirlo". Per lo script, resta a tutti gli
effetti "una singola chiamata che restituisce dati strutturati" — proprio
come descritto in sezione 2.

Questa asimmetria si collega ai temi di affidabilità della guida d'esame
(Domain 1, Task 1.4/1.5): quando serve una garanzia deterministica, l'API
raw offre uno strumento esplicito (`tool_choice` forzato) che l'SDK non
replica identicamente — bisogna conoscere il meccanismo nativo equivalente
di ciascuna superficie, non assumere che siano intercambiabili.

---

## 9. Autenticazione: API key esplicita vs sessione CLI

Stessa differenza vista in `stop_reason/` (sezione 10 di quel
`CONCETTI.md`): il Claude Agent SDK riusa la sessione della CLI `claude` già
autenticata sulla macchina; il pacchetto `anthropic` grezzo richiede
`ANTHROPIC_API_KEY` esplicita nell'ambiente, indipendentemente da eventuali
login già fatti su Claude Code.

---

## 10. Cosa fornisce di default l'SDK e manca nell'API grezza

Anche qui, come in `stop_reason/`, l'Agent SDK porta con sé un motore
(harness) che gestisce dettagli che nell'API raw vanno scritti a mano — ma
in questo task la lista è più corta, perché non c'è tool use applicativo da
gestire:

- **Logging/streaming dei messaggi**: `query()` restituisce uno stream di
  messaggi già "pronti" (`AssistantMessage`, `ResultMessage`, ...); l'API
  raw restituisce un singolo oggetto `Message` da ispezionare a mano.
- **Sessione autenticata**: vedi sezione 9.
- **`output_format` come opzione dichiarativa**: nell'SDK basta un campo
  di configurazione; nell'API raw lo stesso risultato (in questo task) è
  ottenuto con un tool esplicito e `tool_choice` forzato — più codice, ma
  anche più controllo diretto su cosa succede.

---

## 11. Il pattern "model-driven": Claude decide anche l'azione

`model_driven_example.py` e `model_driven_example_raw_api.py` mostrano la
"metà mancante" della distinzione citata dalla guida d'esame in apertura di
questo documento: qui Claude **non si ferma alla classificazione**. Riceve
il testo grezzo del ticket (nessuno schema di classificazione intermedio) e
decide da solo, ragionando sul contesto, quale azione intraprendere — tra
le stesse otto azioni possibili definite in `decision_tree.py`, ma qui
esposte a Claude come **tool applicativi veri e propri**, uno per azione
(`escalate_to_billing_lead`, `standard_billing_queue`, ...).

La meccanica è la stessa vista in `stop_reason/weather_example.py`: Claude
produce un `tool_use`, il nostro codice (o il motore dell'SDK) lo esegue
davvero, il risultato torna a Claude. La differenza rispetto a
`weather_example.py` è che qui il "tool" scelto non recupera un dato
esterno: **è la decisione stessa** — chiamare `escalate_to_billing_lead`
*è* l'atto di decidere che quel ticket va escalato.

Nota di correttezza: il system prompt di questi due script include comunque
una descrizione in linguaggio naturale delle stesse regole di
`decision_tree.py` (es. "billing issue, high urgency, negative sentiment ->
escalate_to_billing_lead"). Non è un imbroglio che vanifica il confronto: è
esattamente come si guiderebbe un umano nuovo in un ruolo di triage — con
istruzioni, non con un flowchart che l'umano non può disattendere. Claude
resta comunque libero di interpretare casi ambigui diversamente da come
farebbe l'albero if/elif — ed è proprio questa libertà, nel bene e nel
male, il punto centrale della sezione 14.

---

## 12. Tool multipli, nessun tool forzato: model-driven lato SDK

`model_driven_example.py` definisce **otto tool distinti** con `@tool`
(uno per azione), li impacchetta in un unico server MCP in-process
(`create_sdk_mcp_server`, stesso meccanismo di `weather_example.py`,
CONCETTO 5 di `stop_reason/CONCETTI.md`) e li rende tutti disponibili via
`allowed_tools`.

La scelta di **otto tool separati**, invece di un solo tool con un
parametro `action` a enum (che sarebbe stato più simile, nella forma, allo
schema di classificazione di `code_driven_example.py`), è deliberata: con tool
separati Claude sta scegliendo *quale funzione chiamare* tra più opzioni
realmente disponibili — la formulazione esatta della guida d'esame ("Claude
reasons about which tool to call next"). Con un solo tool e un campo enum,
saremmo tornati concettualmente a un output strutturato vincolato (sezione
3), solo con un tool invece di `output_format`.

Ogni tool riceve un solo parametro, `reason` (stringa libera): la
giustificazione che Claude stesso fornisce per la sua scelta. Non c'è nulla
che *validi* quella giustificazione — a differenza di `decision_tree.route`,
che verifica i valori di categoria/urgenza/sentiment prima di decidere,
qui non esiste un controllo equivalente: ci si fida del ragionamento del
modello. Questo è di nuovo il punto della sezione 14.

`decide()` legge il nome del tool chiamato (`ToolUseBlock.name`) per capire
*quale* azione Claude ha scelto — nota pratica: quel nome arriva
**namespaced** dal motore (`mcp__triage__escalate_to_billing_lead`, non
`escalate_to_billing_lead`), esattamente come già descritto per
`allowed_tools` in `stop_reason/weather_example.py` (CONCETTO 5). Va
confrontato e "ripulito" con quel prefisso, non con il nome nudo passato a
`@tool`.

---

## 13. Stesso concetto lato API raw: `tool_choice` "auto" vero

`model_driven_example_raw_api.py` è strutturalmente più vicino a
`stop_reason/weather_example_raw_api.py` che a `code_driven_example_raw_api.py`:
serve un vero ciclo manuale (`for turn in range(MAX_TURNS)`), perché il tool
scelto da Claude va eseguito sul serio e il suo risultato (`tool_result`)
va rimandato indietro — non basta più leggere `tool_use_block.input` e
fermarsi, come faceva `code_driven_example_raw_api.py` (CONCETTO 8).

Il punto di confronto più diretto con `code_driven_example_raw_api.py` è
`tool_choice`:

- **`code_driven_example_raw_api.py`**: `tool_choice={"type": "tool", "name":
  "classify_ticket"}` — FORZATO su un unico tool "contenitore".
- **`model_driven_example_raw_api.py`**: `tool_choice={"type": "auto"}` —
  Claude sceglie liberamente **quale** degli otto tool chiamare (o, in
  teoria, potrebbe anche rispondere solo testo: gestito come errore di
  guida in questo script, dato che il system prompt richiede sempre una
  tool call).

È la stessa distinzione della sezione 12, ma osservata dal lato dell'API
raw, dove `tool_choice` la rende esplicita in un singolo parametro — non
serve inferirla dal numero di tool disponibili come lato SDK.

Nota implementativa: a differenza della versione SDK (che, tramite
`query()`, continua automaticamente fino a un turno finale di chiusura in
linguaggio naturale), qui il ciclo si ferma non appena si ottiene
`stop_reason == "tool_use"` e si è eseguita l'azione — non si spreca
un'ulteriore chiamata solo per generare un messaggio di cortesia, perché
per questo script conta solo *quale* azione è stata scelta.

**Nota sulla guida d'esame — cap di iterazioni come backstop, non come
meccanismo primario.** Stessa distinzione già discussa in
`stop_reason/CONCETTI.md` (sezione 7), qui osservata su un secondo script:
Domain 1, Task Statement 1.1 elenca esplicitamente, tra le competenze
richieste, questi anti-pattern da evitare nel controllo del loop:

> Avoiding anti-patterns such as parsing natural language signals to
> determine loop termination, setting arbitrary iteration caps as the
> primary stopping mechanism, or checking for assistant text content as a
> completion indicator

In `decide()`, i controlli che *davvero* chiudono il loop in ogni caso
normale sono due: `if tool_use_block is None: break` (Claude ha risposto
senza chiamare alcun tool — trattato come errore di guida) e
`if response.stop_reason == "tool_use": break` (Claude ha scelto
un'azione, il giro è concluso). `MAX_TURNS` non entra mai in gioco in
questi due percorsi: interviene solo come tetto di sicurezza se nessuno dei
due si verifica entro il limite — e in quel caso il fallback non passa
inosservato: `action_name` resta `None` e la funzione solleva
esplicitamente un `RuntimeError`, invece di restituire in silenzio un
risultato parziale o sbagliato.

A differenza di `weather_example_raw_api.py` (sezione 7 di
`stop_reason/CONCETTI.md`), qui non c'è un `for...else`: il caso limite è
segnalato da un controllo esplicito dopo il loop (`if action_name is
None:`) invece che dalla clausola `else` del `for` — due modi diversi di
ottenere la stessa garanzia (distinguere "terminato con successo" da
"backstop scattato"), a seconda di cosa serve restituire in ciascun caso.

---

## 14. Routing vs model-driven: stesso scenario, due filosofie

| | Routing (`code_driven_example*.py`) | Model-driven (`model_driven_example*.py`) |
|---|---|---|
| Cosa fa Claude | Classifica soltanto (categoria/urgenza/sentiment) | Sceglie direttamente l'azione, chiamando un tool |
| Chi decide l'azione | `decision_tree.route()` — codice puro | Claude, ragionando sul testo del ticket |
| Determinismo | Totale: stessa classificazione -> stessa azione, sempre | Non garantito: Claude potrebbe scegliere diversamente tra una run e l'altra, specie su ticket ambigui |
| Validazione | `route()` verifica esplicitamente i valori ricevuti (righe 33-38 di `decision_tree.py`) prima di decidere | Nessuna verifica equivalente: ci si fida della `reason` e della tool call scelta |
| Testabilità senza chiamare Claude | Sì, in isolamento totale (`python3 decision_tree.py`) | No: la logica di decisione vive dentro il modello, non è ispezionabile/testabile offline |
| Costo/latenza per ticket | Una chiamata (SDK: `num_turns=1`; raw: 1 request) | Almeno una tool call eseguita; SDK: tipicamente `num_turns=2` (tool_use + turno di chiusura) |
| Quando ha senso | Regole di business note, stabili, che devono restare *auditabili* (compliance, billing) | Casi con troppe combinazioni/eccezioni per un albero gestibile, dove l'ambiguità del linguaggio conta più della rigidità della regola |

Eseguendo entrambe le coppie di script sugli stessi 4 ticket di esempio, il
risultato *osservato* tende a coincidere (è così che sono stati scelti i
ticket: casi abbastanza chiari da non lasciare spazio a un'interpretazione
ragionevolmente diversa). Ma la garanzia che offrono è diversa nella
sostanza: nel pattern routing la mappatura classificazione -> azione è una
proprietà del codice, verificabile a colpo d'occhio e testabile senza mai
chiamare un LLM; nel pattern model-driven è un comportamento emergente del
modello, che va monitorato e valutato (eval) nel tempo — collegamento
diretto ai temi di affidabilità della guida d'esame (Domain 1, Task
1.4/1.5, e Domain 5 su Context Management & Reliability).

---

## 15. Elementi tecnici del codice

| Elemento | Cos'è |
|---|---|
| `ClaudeAgentOptions(output_format=...)` | Campo dell'Agent SDK: quando impostato, la sessione garantisce una risposta finale conforme allo schema JSON indicato — niente tool, niente ciclo. |
| `ResultMessage.structured_output` | Campo dell'SDK: contiene già il dict Python deserializzato e validato, pronto all'uso — non serve fare `json.loads()` a mano (a differenza di `ResultMessage.result`, che è la stringa JSON grezza). |
| `output_config={"format": {...}}` | Equivalente raw di `output_format`: parametro di `client.messages.create()`. Non usato nello script raw di questo task (si è scelto `tool_choice` forzato, vedi sotto), ma è l'alternativa diretta — stesso schema, stesso obiettivo. |
| `tool_choice={"type": "tool", "name": "..."}` | Parametro dell'API raw che forza Claude a chiamare esattamente quel tool. Le altre opzioni sono `"auto"` (Claude può anche rispondere solo testo) e `"any"` (deve chiamare un tool, ma può scegliere quale). |
| `response.content` → blocco `tool_use` | Come in `weather_example_raw_api.py`: un blocco con `.type == "tool_use"`, `.name`, `.input`. Qui però il suo `input` non viene mai "eseguito": è già il dato finale che ci serve. |
| `decision_tree.route(classification: dict) -> dict` | Funzione pura: nessun `async`, nessuna chiamata di rete, nessuna dipendenza da `claude_agent_sdk`/`anthropic`. Riceve/restituisce solo `dict`. |
| `sys.path.insert(0, ...)` | Stesso trucco visto negli altri task: aggiunge la root del repo a `sys.path` prima di importare `shared`, indipendentemente dalla cwd da cui si lancia lo script. |
| `from decision_tree import route` | Import locale (stessa cartella `decision_making/`): funziona perché lo script viene lanciato da dentro `decision_making/` o perché la cartella dello script è comunque nel path di ricerca di Python di default. |
| `create_sdk_mcp_server(name=..., tools=[...])` | Impacchetta più `@tool` in un unico server MCP in-process (qui: le otto azioni). Stesso meccanismo di `weather_example.py`, con più tool invece di uno solo. |
| `ToolUseBlock.name` namespaced | Lato SDK, il nome di un tool MCP arriva sempre come `mcp__<server>__<tool>` (es. `mcp__triage__escalate_to_billing_lead`), non come il nome "nudo" passato a `@tool`: va confrontato/ripulito con quel prefisso (`model_driven_example.py`, funzione `decide()`). |
| `tool_choice={"type": "auto"}` | Parametro dell'API raw, esplicitato in `model_driven_example_raw_api.py`: Claude può scegliere liberamente quale tool chiamare tra quelli disponibili (o, in teoria, nessuno) — il contrario esatto del `tool_choice` forzato visto in `code_driven_example_raw_api.py`. |
| `MAX_TURNS` come backstop, non condizione di uscita | `model_driven_example_raw_api.py` (e `stop_reason/weather_example_raw_api.py`): il loop termina per `stop_reason`/assenza di tool call, non per il conteggio dei turni — vedi la nota sulla guida d'esame in questa sezione. |

---

## 16. Mappa concetti → codice

| Concetto | Dove osservarlo |
|---|---|
| L'albero di decisione hardcoded | `decision_tree.py`, funzione `route()` |
| L'albero testato in isolamento, senza Claude | `decision_tree.py`, blocco `if __name__ == "__main__":` |
| Output strutturato via `output_format` (SDK) | `code_driven_example.py`, `OPTIONS = ClaudeAgentOptions(...)` |
| Lettura dell'output strutturato già deserializzato | `code_driven_example.py`, funzione `classify()`, `message.structured_output` |
| Output strutturato via tool forzato (API raw) | `code_driven_example_raw_api.py`, `CLASSIFY_TOOL` + `tool_choice=...` |
| Lettura dell'input del tool forzato, senza eseguirlo | `code_driven_example_raw_api.py`, funzione `classify()` |
| Decisione presa dal codice, non da Claude (routing) | `code_driven_example.py` e `code_driven_example_raw_api.py`, funzione `run()`, chiamata a `route(classification)` |
| Import condiviso dell'albero (non duplicato) | `code_driven_example.py` e `code_driven_example_raw_api.py`, `from decision_tree import route` |
| Autenticazione via `ANTHROPIC_API_KEY` | `code_driven_example_raw_api.py` e `model_driven_example_raw_api.py`, `anthropic.Anthropic()` |
| Decisione presa da Claude, non dal codice (model-driven) | `model_driven_example.py` e `model_driven_example_raw_api.py`, funzione `decide()` |
| Otto tool azione (uno per ramo dell'albero) | `model_driven_example.py`, `ACTION_TOOLS`/`_make_action_tool()`; `model_driven_example_raw_api.py`, `TOOLS`/`ACTION_DESCRIPTIONS` |
| Esecuzione reale del tool scelto da Claude | `model_driven_example.py`, corpo di `_action()`; `model_driven_example_raw_api.py`, `execute_action()` |
| `tool_choice` non forzato ("auto") | `model_driven_example_raw_api.py`, `decide()` |
| Cap di iterazioni come backstop, non come meccanismo primario (anti-pattern guida d'esame) | `model_driven_example_raw_api.py`, `decide()`, `if response.stop_reason == "tool_use": break` + `if action_name is None: raise RuntimeError(...)` dopo il loop |

---

## Concetto centrale da portarsi a casa

Non tutti i problemi che coinvolgono un LLM richiedono la stessa risposta
alla domanda "chi decide?". Il pattern **routing** (sezioni 1-10) mostra
quando conviene tenere la decisione fuori dal modello: quando il modello
serve solo a fare una cosa che il codice normale non sa fare — interpretare
linguaggio naturale ambiguo — e tutto il resto è meglio lasciarlo a un
albero hardcoded, prevedibile e testabile senza chiamate API. Il pattern
**model-driven** (sezioni 11-14) mostra l'alternativa: quando le
combinazioni possibili sono troppe, o troppo sfumate, per un albero
gestibile, e si accetta di delegare anche la decisione a Claude, chiamando
direttamente il tool giusto.

Nessuno dei due è "quello corretto" in assoluto: la guida d'esame li elenca
come una **distinzione** da saper riconoscere e scegliere consapevolmente,
non come un pattern giusto e uno sbagliato. La domanda da farsi, task per
task, è la stessa della sezione 14: quanto conta l'auditabilità e la
prevedibilità della decisione (-> routing) rispetto alla capacità di gestire
casi ambigui senza dover elencare ogni eccezione in anticipo (->
model-driven)?
