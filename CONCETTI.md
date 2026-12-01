# Indice generale dei concetti

Indice aggregatore di tutti gli argomenti affrontati nei task di questo
percorso di preparazione alla certificazione **Architect Foundations**.
Ogni sezione riassume un task in poche righe; per l'approfondimento
completo, segui il link al `CONCETTI.md` specifico di quel task.

Questo file va aggiornato ogni volta che si completa (o si estende) un
task — vedi `CLAUDE.md` per la convenzione.

Per il ripasso a orecchio esiste anche una serie audio in
[`audiolibri/`](audiolibri/README.md): un episodio per concetto
trasversale del blueprint, più briefing d'esame, scenari e quiz audio
con tutti gli item di studio. Non è un task: non ha una sezione qui.

---

## Task: `stop_reason`

Esempio di *tool use* (meteo) costruito **sia con il Claude Agent SDK**
(`weather_example.py`) **sia con l'API Anthropic raw**
(`weather_example_raw_api.py`, ciclo agentico scritto a mano) — stesso
scenario, due approcci — per capire come funziona `stop_reason` e cosa
cambia tra i due.

Concetti chiave affrontati:
- `stop_reason` e i suoi valori (`tool_use`, `end_turn`)
- Tool use / function calling: come Claude chiede l'esecuzione di uno
  strumento invece di eseguirlo direttamente
- Il ciclo agentico "manuale" dell'API grezza (ora implementato, non solo
  descritto) vs quello gestito automaticamente dal motore del Claude
  Agent SDK
- MCP (Model Context Protocol) e come un tool Python viene esposto a
  Claude (`create_sdk_mcp_server`, namespacing `mcp__<server>__<tool>`)
- I tipi di messaggio nello stream (`AssistantMessage`, `UserMessage`,
  `StreamEvent`, `ResultMessage`) e cosa rappresenta ciascuno
- Confronto diretto SDK vs API raw: visibilità di `stop_reason`,
  costruzione a mano di `tool_use`/`tool_result`, autenticazione
  (sessione CLI vs `ANTHROPIC_API_KEY`)
- Elementi tecnici Python usati: `async def`, `async for`, `asyncio.run`,
  decoratori dell'SDK, `anthropic.Anthropic()`, logging

Approfondimento: [stop_reason/CONCETTI.md](stop_reason/CONCETTI.md)

---

## Task: `hello-world`

Esempio minimo di agente autonomo costruito **sia con il Claude Agent
SDK** (`main.py`, solo strumenti built-in `Read`/`Edit`/`Bash`) **sia con
l'API Anthropic raw** (`main_raw_api.py`, tool e ciclo scritti a mano)
per trovare e correggere un bug in uno script Ruby.

Concetti chiave affrontati:
- `query()` come agente "pronto all'uso" su un obiettivo in linguaggio
  naturale, senza scrivere un ciclo a mano
- Strumenti built-in dell'SDK vs tool custom (MCP) vs tool definiti a
  mano come schema JSON grezzo (API raw)
- `allowed_tools` pre-approva gli strumenti (niente richiesta di
  permesso); `tools` decide quali esistono e `disallowed_tools` li toglie.
  Corretto il 04/11: prima era descritto come una whitelist
- L'agente che esplora, ragiona e agisce in autonomia (cerca il file,
  lo legge, individua il bug, lo corregge, verifica il risultato)
- Un errore comune di Python asincrono: `async def` senza
  `asyncio.run(...)` non esegue mai la funzione
- Confronto diretto SDK vs API raw: con l'API grezza il permission model
  (confinamento dei path, esecuzione shell) non esiste di default — va
  costruito a mano

Approfondimento: [hello-world/CONCETTI.md](hello-world/CONCETTI.md)

---

## Task: `decision_making`

Confronta direttamente **due pattern** per lo stesso scenario
(smistamento di un messaggio di supporto clienti), entrambi con doppia
implementazione SDK + API Anthropic raw (4 script in totale):

- **Routing**: Claude classifica soltanto (categoria/urgenza/sentiment) —
  `code_driven_example.py` / `code_driven_example_raw_api.py` — e un
  modulo Python separato e completamente deterministico
  (`decision_tree.py`, condiviso da entrambi) decide poi l'azione con un
  albero if/elif, senza mai richiamare Claude. Nessun ciclo agentico: una
  sola chiamata per ticket.
- **Model-driven**: Claude riceve il ticket grezzo e sceglie da solo
  l'azione, chiamando direttamente uno tra otto tool applicativi (uno per
  azione) — `model_driven_example.py` / `model_driven_example_raw_api.py`.
  Qui c'è un vero, piccolo ciclo agentico (tool_use -> esecuzione ->
  tool_result).

Collegato alla guida ufficiale d'esame (`exam-guide.pdf`), Domain 1/Task
Statement 1.1 (la distinzione routing vs model-driven, esplicitamente) e
Domain 4/Task Statement 4.3 (output strutturato via `output_format` /
`tool_choice`).

Concetti chiave affrontati:
- Il pattern "routing": separazione netta tra classificazione (LLM) e
  decisione (codice deterministico, hardcoded) — la distinzione tra
  "model-driven decision-making" e "pre-configured decision tree" della
  guida d'esame
- Output strutturati garantiti: `output_format` nell'Agent SDK vs tool
  forzato (`tool_choice={"type": "tool", "name": ...}`) nell'API raw —
  stesso obiettivo, due meccanismi diversi
- Un albero di decisione if/elif puramente deterministico
  (`decision_tree.py`), condiviso (importato, non duplicato) da entrambi
  gli script di routing — a differenza dei dati di dominio, sempre
  duplicati per convenzione
- Il pattern "model-driven": stesso scenario, ma è Claude a scegliere
  l'azione chiamando uno tra più tool applicativi — `tool_choice="auto"`
  (API raw) vs `allowed_tools` con più tool (Agent SDK), nessuno dei due
  forzato su un tool specifico
- Trade-off diretto tra i due pattern: determinismo/auditabilità/testabilità
  offline (routing) contro capacità di gestire ambiguità senza un albero
  esaustivo (model-driven) — vedi tabella di confronto nel CONCETTI.md
  locale
- Autenticazione: sessione CLI ereditata (SDK) vs `ANTHROPIC_API_KEY`
  esplicita (API raw)

Approfondimento: [decision_making/CONCETTI.md](decision_making/CONCETTI.md)

---

## Task: `coordinator_agent_basic`

Terzo pattern sullo stesso scenario di `decision_making/` (smistamento
ticket di supporto, stessi 4 ticket, stesse 8 azioni finali): il pattern
**coordinator-subagent**. Un coordinator legge il ticket e decide solo a
quale subagente specializzato delegarlo (`billing_agent`,
`technical_agent`, `account_agent`, `general_agent`); il subagente
scelto — con un prompt dedicato e un sottoinsieme piccolo di 2-3 tool
azione — decide poi l'azione vera e propria. Doppia implementazione SDK +
API Anthropic raw (2 script), con un confronto diretto particolarmente
istruttivo su **dove vive il controllo sulla delega**:

- **SDK** (`main.py`): il coordinator delega tramite `AgentDefinition` +
  il tool built-in `Agent`, eseguito dal motore in modo **asincrono**
  (task in background + notifica di completamento). Il server MCP con i
  tool azione, registrato a livello di sessione, resta visibile anche al
  coordinator — non solo ai subagenti — quindi il coordinator PUÒ
  bypassare la delega e chiamarli direttamente (verificato: succede
  davvero). Serve un callback `can_use_tool` (via
  `ToolPermissionContext.agent_id`) come vero meccanismo di enforcement:
  `allowed_tools` da solo non basta.
- **API raw** (`main_raw_api.py`): la delega è un tool "vuoto" (nessun
  parametro: il testo del ticket lo tiene il nostro codice, non deve
  ripeterlo il modello) scelto dal coordinator ed eseguito dal nostro
  codice come una seconda, **sincrona** chiamata `client.messages.create()`
  indipendente. Qui l'enforcement è strutturale, non serve `can_use_tool`:
  il coordinator non riceve mai gli otto tool azione nel proprio `tools=`,
  quindi non può chiamarli per definizione — la visibilità di un tool è
  una proprietà esplicita di ogni singola chiamata, non dell'intera
  sessione.

Collegato alla guida ufficiale d'esame (`exam-guide.pdf`), Domain 1/Task
Statement 1.2-1.3 (pattern coordinator-subagent) — versione base/
sequenziale, senza spawning parallelo.

Concetti chiave affrontati:
- `AgentDefinition` e il tool built-in `Agent`: come definire e invocare
  subagenti programmatici, senza file `.claude/agents/*.md`
- Perché un tool MCP registrato sul coordinator resta visibile (non solo
  ai subagenti), e perché lo stesso problema non si presenta con l'API
  raw, dove la visibilità dei tool è per-chiamata — vedi il confronto
  sopra
- Come distinguere un `ToolUseBlock` del coordinator da uno del subagente:
  `parent_tool_use_id` lato SDK, due funzioni Python separate lato raw
- Affidabilità imperfetta come concetto stesso da imparare: un modello
  piccolo (haiku) nel ruolo di coordinator SDK si è mostrato, nei test
  reali, inaffidabile nel recuperare da un tentativo di bypass negato —
  osservata dal vivo l'anti-pattern "checking for assistant text content
  as a completion indicator" della guida d'esame; risolto con un modello
  più capace (sonnet) per il coordinator, mantenendo haiku sui subagenti
  (la versione raw usa haiku ovunque, ipotesi non ancora verificata: vedi
  nota nel CONCETTI.md locale)

Approfondimento: [coordinator_agent_basic/CONCETTI.md](coordinator_agent_basic/CONCETTI.md)

---

## Task: `multi_agent_orchestration_parallel`

Nasce da una domanda diretta su `coordinator_agent_basic/`: nelle
implementazioni fatte finora era possibile distinguere chiaramente
**1) analisi/decomposizione del task, 2) valutazione della complessità e
routing (singolo agente / più agenti / più agenti in parallelo), 3)
aggregazione degli output**? La risposta era no (routing sempre 1:1,
niente decomposizione, niente aggregazione reale) — questo task rende i
tre step **espliciti e separati nel codice**, con doppia implementazione
SDK + API Anthropic raw:

- **`decompose()`**: legge la richiesta del cliente (un assistente di
  ricerca prodotto: prezzo/specifiche/recensioni/spedizione) e produce,
  con output strutturato, quali domini informativi indipendenti servono
  — zero, uno o più.
- **`route_and_execute()`**: **codice puro**, non un altro prompt, sceglie
  0 / 1 / N worker in base a `len(domains)` — con N >= 2 i worker girano
  **in parallelo** (`asyncio.gather` su sessioni indipendenti, non il tool
  built-in `Agent` di `coordinator_agent_basic/` — verificato non
  necessario qui, vedi il CONCETTI.md locale, sezione 5).
- **`aggregate()`**: un'unica chiamata di sintesi che combina 0, 1 o N
  risultati in una risposta coerente — stessa funzione per tutti e tre i
  casi.

Collegato alla guida ufficiale d'esame (`exam-guide.pdf`), Domain 1/Task
Statement 1.2-1.3 (spawning parallelo + aggregazione, la parte lasciata
fuori scope da `coordinator_agent_basic/`) e Task Statement 1.6
(decomposizione del task).

Concetti chiave affrontati:
- Le tre fasi come funzioni separate e testabili singolarmente, non
  annegate in un unico system prompt — la risposta concreta alla domanda
  che ha originato il task
- Routing come codice deterministico (`if len(domains)`) applicato alla
  **topologia di esecuzione** (quanti agenti, sequenziale o parallelo),
  non a un'azione applicativa — variante del pattern già visto in
  `decision_tree.py`
- Parallelismo reale via `asyncio.gather` su sessioni `query()`/chiamate
  API indipendenti, non tramite il tool `Agent`/`AgentDefinition` — e
  perché qui non serve (la scelta di quali worker lanciare è già presa
  in modo deterministico da `route_and_execute()`, non da un'altra
  decisione del modello)
- Prova empirica di concorrenza reale: timestamp dei tool call nei log
  (SDK) e latenza aggregata con un client mockato (raw, `AsyncAnthropic`
  — primo script async di questo repository, necessario perché il
  client sincrono negherebbe qualunque parallelismo)
- Un bug reale trovato eseguendo lo script: `max_turns=1` con
  `output_format` non è sempre sufficiente (il tool interno
  `StructuredOutput` può richiedere 2 turni) — causa un `ResultError`
  duro, non un fallimento silenzioso

Approfondimento: [multi_agent_orchestration_parallel/CONCETTI.md](multi_agent_orchestration_parallel/CONCETTI.md)

---

## Task: `narrow_task_decomposition`

Uno scenario di **hub-and-spoke** esplicitamente richiesto dall'utente
(screener di candidature: `keyword_scanner`, `deep_evaluator`,
`red_flag_detector` come spoke; un Hub che fa routing e aggregazione),
costruito in **tre coppie di script confrontabili sugli stessi 4
candidati** (10 script in totale, doppia implementazione SDK + API
Anthropic raw per ogni coppia) — due lungo l'asse "decomposizione decisa
dal nostro codice", una terza lungo l'asse "decomposizione decisa dal
modello, guidata solo dal prompt":

- **`optimal.py` / `optimal_raw_api.py`**: confini di spoke calibrati
  sulla vera unità di giudizio (la **decision dimension**: un asse su
  cui l'Hub ha bisogno di un giudizio distinto — non il singolo fatto
  che lo alimenta). Routing (`route_and_screen()`, con short-circuit
  quando il gap di skill è già decisivo) e aggregazione
  (`scoring.py::aggregate_score()`, modulo condiviso e IMPORTATO da
  entrambi gli script) restano CODICE, non altre chiamate a Claude.
- **`too_narrow.py` / `too_narrow_raw_api.py`**: stesso scenario, stessi
  candidati, ma con tre errori di decomposizione, uno per confine: (1)
  l'Hub fa fan-out fisso su tutti gli spoke, senza mai decidere di
  fermarsi prima; (2) `deep_evaluator` è spezzato in due spoke isolati
  (`experience_evaluator` + `seniority_evaluator`) che possono
  contraddirsi su un candidato con titolo di lavoro fuorviante; (3)
  l'aggregazione finale diventa un quinto spoke (`score_aggregator`,
  una chiamata a Claude) per un compito puramente meccanico.
- **`coordinator_weak_prompt.py` / `coordinator_strong_prompt.py`**
  (+ gemelli `_raw_api`): architettura tenuta fissa in un altro senso —
  un solo tool generico, `delegate_to_specialist(focus)`, identico in
  entrambi gli script (mecccanica condivisa in
  `coordination_sdk.py`/`coordination_raw_api.py`). L'UNICA variabile è
  il system prompt del coordinator: debole (nessuna guida su come
  decomporre) vs forte (rende esplicito e operativo il criterio della
  decision dimension). È il coordinator stesso, non il nostro codice, a
  decidere quante volte delegare e con quale focus.

Tutti e sei gli script SDK sono stati **eseguiti dal vivo** contro la
sessione CLI autenticata (non le versioni raw, per mancanza di
`ANTHROPIC_API_KEY` nell'ambiente). Risultati reali, non solo previsti
dal disegno: su `optimal.py` vs `too_narrow.py`, un candidato (Marco
Bianchi) cambia decisione finale (`reject` vs `interview`), non solo
numero di chiamate (1 vs 5); su `coordinator_weak_prompt.py` vs
`coordinator_strong_prompt.py`, sugli STESSI due candidati (Marco
Bianchi, Giulia Conti) la decisione cambia di nuovo, e il prompt forte
converge più spesso verso le decisioni del codice deterministico di
`optimal.py` — ma costa leggermente di più, non di meno (il prompt più
lungo pesa a ogni turno più di quanto le deleghe risparmiate
recuperino).

Collegato alla guida ufficiale d'esame (`exam-guide.pdf`), **Domain
1/Task Statement 1.6** ("Strategie di decomposizione" — l'oggetto
diretto del task) e **Task Statement 1.2** ("Coordinator-subagente,
hub-and-spoke").

Concetti chiave affrontati:
- Il criterio per decidere il confine di uno spoke — la **decision
  dimension**: un giudizio genuino (comprensione del linguaggio
  naturale, correlazione di segnali deboli su un contesto ampio) vs
  un'operazione meccanica (riducibile a una soglia su dati già
  strutturati) — non "quante cose sto controllando"
- Routing come vera decisione dell'Hub, non fan-out automatico: stesso
  principio di `route_and_execute()` in
  `multi_agent_orchestration_parallel/`, verificato dal vivo (1 chiamata
  contro 5, stesso candidato)
- Perdita di segnale quando un giudizio unico (esperienza + seniority
  lette insieme) viene spezzato in spoke isolati — confermato dal log
  reale, con un riscontro più netto del previsto: uno spoke isolato,
  senza il segnale di cui ha bisogno (titoli di lavoro assenti dal
  curriculum), può produrre un giudizio **inventato per riempire uno
  schema** invece di un giudizio più povero
- L'aggregazione come responsabilità di codice dell'Hub, non di un
  ennesimo spoke — stessa convenzione di `decision_tree.py` in
  `decision_making/`, qui in `scoring.py`; verificato dal vivo che la
  versione delegata a un modello non applica una soglia dichiarata nel
  proprio stesso prompt con la stessa affidabilità di un `if`
- Testabilità offline come conseguenza diretta: `test_optimal.py`
  verifica `aggregate_score()` con 7 asserzioni, zero dipendenze esterne
- **Decomposizione dinamica guidata dal prompt**: quando non è il
  nostro codice ma un coordinator a decidere la decomposizione (un tool
  generico, `delegate_to_specialist`), lo stesso criterio della decision
  dimension va comunicato nel prompt — un prompt debole non degenera
  necessariamente in una delega per singolo fatto, ma frammenta più del
  necessario e produce decisioni finali meno allineate alla policy
  implicita del sistema, sugli stessi candidati ambigui dove anche
  l'errore architetturale (`too_narrow.py`) si manifestava
- Eccezione motivata alla convenzione di duplicare i dati di dominio,
  applicata due volte: `scoring.py` (logica di aggregazione) e
  `coordination_sdk.py`/`coordination_raw_api.py` (schemi dei tool,
  prompt dello specialist, meccanica di esecuzione) sono condivisi e
  importati — mai i dati dei candidati, sempre duplicati

Approfondimento: [narrow_task_decomposition/CONCETTI.md](narrow_task_decomposition/CONCETTI.md)

---

## Task: `claude_code_team_config`

Un mini-monorepo (`demo_repo/`) configurato come lo configurerebbe un
team: CLAUDE.md di progetto e di directory con `@import` selettivi, regole
in `.claude/rules/` con `paths`, un command condiviso, due skill (una in
`context: fork`), due server MCP in `.mcp.json`. Nessun gemello raw:
l'oggetto è la configurazione di Claude Code, che con l'API grezza non
esiste. Due script: `inspect_config.py` descrive **offline** quali
istruzioni si applicano a ogni file (8 test), `verify_live.py` lo
**verifica dal vivo** con l'Agent SDK.

Collegato alla guida ufficiale d'esame, **Domain 3** (Task Statement
3.1-3.5), più 2.4 e 5.4. Base: Preparation Exercise 2, scenari 2 e 4.

Concetti chiave affrontati:
- Chi riceve cosa: livello utente, di progetto, di directory. Con
  `setting_sources=[]` non arriva nessuna istruzione, ed è la diagnosi del
  "collega che non riceve le convenzioni"
- Chi riceve cosa, dal vivo (05/11): due cartelle `~/.claude` diverse
  (`CLAUDE_CONFIG_DIR`); il collega vede i command e le skill versionati,
  io anche `/standup` e `/review-strict`. La memoria all'avvio include i
  CLAUDE.md delle cartelle antenate; quelli di sottocartella e le regole con
  `paths` arrivano solo quando si tocca un file lì
- Codebase grandi, dal vivo (05/11): scratchpad scritto in esplorazione,
  `/compact` misurato con `get_context_usage()`, riassunto della fase 1
  iniettato in una sessione nuova (0 tool contro 2)
- `@import` rende i CLAUDE.md modulari e selettivi, ma non condizionali;
  le regole con `paths` sì. Previsione offline e contesto reale
  coincidono su tutti i file provati
- Skill in `context: fork`: 0 tool result nel contesto principale contro 6
  della stessa esplorazione fatta come prompt, a meno della metà del costo
- `.mcp.json` con `${VAR}`: verificato con token presente (il ticket) e
  assente (errore strutturato `permission`, non ritentabile); risorse MCP
  come catalogo, tool come azione
- Plan mode contro esecuzione diretta: repository invariato durante il
  plan mode (hash identico), una riga cambiata con l'esecuzione diretta

Approfondimento: [claude_code_team_config/CONCETTI.md](claude_code_team_config/CONCETTI.md)

---

## Task: `ci_code_review`

Claude Code in una pipeline CI: `claude -p` con `--output-format json` e
`--json-schema`, i criteri di review nel CLAUDE.md del repository. Una PR
d'esempio con quattro problemi piantati (uno visibile solo fra due file)
e una trappola di solo stile, misurata con codice deterministico
(`scoring.py`). Nessun gemello raw: l'oggetto sono i flag della CLI.

Collegato alla guida ufficiale d'esame, Task Statement **3.6**, **4.1** e
**4.6**; scenario 5 e sample question 12.

Concetti chiave affrontati:
- `-p` contro i job appesi; `structured_output` già parsato; anche qui
  l'output strutturato usa 2 turni
- Criteri espliciti per categoria, con esempi di severità scelti
  **diversi** dal codice da rivedere (per non suggerire la risposta)
- Multi-pass (passate per file in parallelo, più una d'integrazione) contro
  passata unica con prompt vago. Risultato reale, detto onestamente: su
  4 file piccoli la passata unica trova 3, 3 e 4 problemi su 4 in tre
  esecuzioni; il multi-pass 4 su 4 in entrambe, senza falsi positivi, a 3-5
  volte il costo. Il guadagno qui è di stabilità e precisione, e cresce con
  il numero di file
- Rerun dopo un nuovo commit con i finding precedenti nel contesto
  (`prior_id`): pubblicato un solo commento, il problema nuovo

Approfondimento: [ci_code_review/CONCETTI.md](ci_code_review/CONCETTI.md)

---

## Task: `support_agent_escalation`

L'agente di supporto dello scenario 1: cinque tool MCP, un backend finto
condiviso (`support_backend.py`) con dati, regole e controlli di policy,
sette scenari di clienti. Doppia implementazione: `agent.py` aggancia i
controlli agli hook `PreToolUse`/`PostToolUse` del motore,
`agent_raw_api.py` li chiama a mano nel ciclo (verificato offline con un
client finto).

Collegato alla guida ufficiale d'esame, Task Statement **1.4**, **1.5**,
**2.1**, **2.2**, **2.3**, **5.2**; Preparation Exercise 1 e sample question
1-3.

Concetti chiave affrontati:
- Prerequisito programmatico (verifica prima degli ordini) e soglia dei
  500 € come controlli fra modello e tool, non nel backend né nel prompt
- La prima versione aveva la soglia anche nel prompt, e l'hook non
  scattava mai: un blocco mai esercitato non è testato. Ora con gli hook la
  regola vive solo nel codice, e `--without-hooks` la rimette nel prompt
- Normalizzazione delle date in `PostToolUse` (formato `DD/MM` riconosciuto
  dal sistema sorgente). Senza hook il modello ha convertito male un
  timestamp e ha detto al cliente "1° ottobre" invece del 3
- Errori strutturati (transient, validation, business, permission),
  risultato vuoto valido, descrizioni che distinguono due tool simili
- Criteri di escalation con few-shot: un reso fuori finestra veniva
  escalato come "policy gap"; un solo esempio mirato ha corretto il
  confine. Handoff autosufficiente per l'operatore umano
- Sentiment e confidenza auto-dichiarata non misurano la complessità del
  caso. Cliente frustrato che accenna a "qualcun altro": si offre la
  soluzione; se ribadisce, si escala. Scenario a due messaggi (esteso il
  04/11), con la storia completa rimandata a ogni richiesta nella versione
  raw. Dal vivo il modello usava la data reale invece di quella del
  prompt e rifiutava rimborsi validi: dal 05/11 la finestra la verifica solo
  il backend. Case facts (un elemento per ordine) scritti dal codice e
  rimessi nel contesto a ogni messaggio, con un hook `UserPromptSubmit`
  nell'SDK

Approfondimento: [support_agent_escalation/CONCETTI.md](support_agent_escalation/CONCETTI.md)

---

## Task: `structured_extraction_pipeline`

Estrazione da otto documenti non strutturati costruiti per i casi limite
della guida: una nota di credito, un contratto senza rinnovo, una fattura
con i totali in disaccordo nella fonte, una partita IVA assente, formati
tabellari e narrativi. Logica comune in `extraction_core.py`; `extract.py`
(SDK, `output_format`) e `extract_raw_api.py` (tool forzato), più
`batch_raw_api.py` per la Message Batches API, eseguito con un client
simulato.

Collegato alla guida ufficiale d'esame, Task Statement **4.2**, **4.3**,
**4.4**, **4.5**, **5.5**; scenario 6 e Preparation Exercise 3.

Concetti chiave affrontati:
- Schema con enum `other` più dettaglio, campi nullable, totale calcolato
  accanto a quello dichiarato; validazione semantica con Pydantic; retry
  con documento, estrazione fallita ed errore specifico (inutile se
  l'informazione non c'è)
- Few-shot misurati: con gli esempi 48/48; senza, la nota di credito
  diventa `invoice` con confidenza 0.85, sopra la soglia, e passa in
  automatico. Il 98% complessivo lo nasconde; la misura per segmento e il
  campione stratificato lo trovano
- Message Batches: 50% di costo, fino a 24 ore, niente tool calling
  multi-turno, `custom_id`, nuovo invio dei soli falliti con la modifica
  adatta, frequenza d'invio calcolata dallo SLA
- Onestamente: dal vivo la validazione non è mai fallita, quindi il retry
  è verificato offline e nella simulazione del batch

Approfondimento: [structured_extraction_pipeline/CONCETTI.md](structured_extraction_pipeline/CONCETTI.md)

---

## Task: `research_pipeline_provenance`

Il sistema di ricerca multi-agente dello scenario 3: un coordinator
(Sonnet) lancia quattro ricercatori e un sintetizzatore (Haiku) su un
corpus finto con un conflitto vero (-21% contro -17% sullo stesso anno),
un'evoluzione nel tempo (10% nel 2023, 13% nel 2026) e una ricerca che va
sempre in timeout. Più una demo delle sessioni. Doppia implementazione per
entrambe le parti; le versioni raw sono verificate offline.

Collegato alla guida ufficiale d'esame, Task Statement **1.3**, **1.7**,
**5.1**, **5.3**, **5.6**; Preparation Exercise 4 e sample question 8-9.

Concetti chiave affrontati:
- I subagenti non ereditano il contesto: il sintetizzatore ha ricevuto nel
  prompt tutti i dati, compresi timeout e parziali. Nella versione raw i
  dati sono l'input del tool di delega
- Nell'SDK i subagenti girano in background: il coordinator ha delegato
  una volta per risposta, ma le finestre di attività si sovrappongono
- `tools=[]` spegne anche il tool `Agent`: serve `tools=["Agent"]`
- Errore strutturato con risultati parziali e alternative; report con
  "Contested findings", "Changes over time" e "Coverage gaps", verificato
  da `check_report()`
- Esteso il 04/11: i ricercatori annotano i conflitti senza sceglierli, il
  coordinator li riconcilia ("contested" o "change_over_time") prima della
  sintesi, e il report mette i valori a confronto in tabella. 7 controlli
  su 7 dal vivo
- Crash recovery (05/11): ogni ricercatore esporta il suo stato, un
  manifest elenca cosa è completo. Dopo un crash simulato a 2 ricercatori
  su 4, la ripartenza ha delegato solo i 2 mancanti
- Riduzione dell'output dei tool (-55%) e limite di ricerche: da 73
  ricerche e $0.46 a 12 e $0.28, con lo stesso report
- Sessioni: `resume` rilegge solo il documento cambiato; due fork
  indipendenti dalla stessa base; una sessione nuova con un riassunto
  costa meno contesto, ma il riassunto aveva perso "in Europa" e il modello
  ha scritto "globally"

Approfondimento: [research_pipeline_provenance/CONCETTI.md](research_pipeline_provenance/CONCETTI.md)

---

## Task: `dynamic_selection`

Stesso use case di `narrow_task_decomposition` (screener di candidature,
stessi spoke, stessi 4 candidati), domanda diversa: non *come spezzo il
lavoro*, ma **quale pipeline, tra quelle già scritte, conviene lanciare per
questo input**. Un *selector* (una chiamata a output strutturato, con
`enum` chiuso sui nomi) legge il curriculum e sceglie una di 5 pipeline del
catalogo; solo quella gira. Doppia implementazione SDK + API raw
(`dynamic_selection.py` / `_raw_api.py`).

- Selezione ≠ routing ≠ decomposizione: il modello sceglie il *percorso*,
  il codice decide quando *fermarsi* (`is_terminal()`), come *aggregare*
  e come *ripiegare*
- Catalogo come **dato** (`pipelines.py::PIPELINES`): aggiungere una
  pipeline non richiede di toccare il selector; il `use_when` è
  l'interfaccia e va scritto come criterio osservabile
- Fallback sul default sicuro (`full_screening`) e **escalation**: una
  selezione sbagliata deve costare chiamate in più, mai una decisione
  sbagliata
- `not_assessed`: ciò che la pipeline ha saltato per scelta viene
  dichiarato; `strong_match` richiede il rischio verificato
- Dal vivo (SDK): 10 chiamate, circa $0.32; scelte sensate (Marco →
  triage, Luca → `risk_first`), ma **non più economica di `optimal.py`**
  su 4 candidati: il vantaggio è l'adattività, non la spesa. La versione
  raw e l'escalation non sono verificate dal vivo; l'escalation lo è
  offline (`test_pipelines.py`, 18 verifiche)

Approfondimento: [dynamic_selection/CONCETTI.md](dynamic_selection/CONCETTI.md)

---

<!-- Nuovi task verranno aggiunti qui sotto, in ordine cronologico. -->

## Copertura della guida d'esame

Con i dodici task, tutti i 30 Task Statement della guida hanno codice e
almeno un item di verifica nel blueprint. Ma la guida scrive gli item
contro i **240 obiettivi** elencati sotto i Task Statement, e la misura
giusta è quella: [docs/GAP_ANALYSIS.md](docs/GAP_ANALYSIS.md) valuta ogni obiettivo
su codice, teoria e quiz, e dice quali sfumature mancano.

Al 24/11/2026 la copertura pesata è del **95,4%**, ricalcolata obiettivo per
obiettivo sui 152 item attuali: D1 97%, D2 94%, D3 94%, D4 93%, D5 99%
(era 85% al 05/11). Ogni obiettivo ha almeno un item centrato. Tutti i pacchetti di gap di
`docs/GAP_ANALYSIS.md` §8.1 sono chiusi: #2-#4 con codice dal vivo, #5-#9 con
teoria e item soltanto (sprint del 16/11, rifinito il 23/11 con quattro
item e un esempio di few-shot su strutture diverse). Resta sotto l'85%
solo 3.5 (81%), perché i suoi obiettivi *Skills in* non hanno codice
eseguito.

**Revisione del 24/11.** Una revisione completa contro la guida ha corretto
quattro punti di teoria (skill scelte da Claude, `Task` in `allowedTools`,
confidenza per finding, finestre batch di 4 ore), aggiunto 16 item (banca a
148) e riscritto le opzioni di tutti gli item a lunghezza pari: prima la
corretta era quasi sempre la più lunga. Poi il ricalcolo dei 240 obiettivi
ha trovato quattro sfumature senza un item centrato (1.2-S2, 1.6-K2, 4.1-K2,
4.3-S6), chiuse con `rp23`, `ci16`, `ci17` ed `ex18`: banca a 152. Infine
una verifica della teoria contro le sfumature della guida ha aggiunto otto
precisazioni brevi (in `support_agent_escalation`, `research_pipeline_provenance`,
`claude_code_team_config`, `structured_extraction_pipeline`), e un secondo
giro ha aggiunto il perché di ogni distrattore delle sample question 1, 2, 5,
9 e 12. Il terzo giro ha aggiunto i quattro ruoli dello scenario 3
(`research_pipeline_provenance` §1bis) e la mappa dello scenario 4
(`hello-world` §2bis). Dettaglio in
[docs/GAP_ANALYSIS.md](docs/GAP_ANALYSIS.md) §0.

**Sprint del 16/11, cosa è stato aggiunto ai task esistenti** (solo teoria,
nessun codice nuovo):

- `claude_code_team_config` — §10 riscritta: refinement iterativo con
  esempi I/O, test prima, interview pattern, messaggio unico o sequenza;
  §9 plan mode e poi esecuzione diretta; §8 descrizioni MCP e tool di tutti
  i server; §12 tracciare una funzione attraverso i wrapper.
- `support_agent_escalation` — §1bis il system prompt che scavalca le
  descrizioni, rinomina, separare o consolidare; §1ter tool vincolati,
  trasversali limitati, primo passo forzato; §8 indagine parallela.
- `research_pipeline_provenance` — §2bis copertura incompleta (sample Q7),
  partizione dello scope, loop di raffinamento (snippet).
- `narrow_task_decomposition` — §17 i due significati di "stretta" e il
  piano adattivo per un task aperto su un legacy.
- `ci_code_review` — §7bis few-shot per il formato e per i falsi positivi,
  `detected_pattern`.
- `structured_extraction_pipeline` — §1bis `unclear` vs `other`,
  normalizzazione, estrazione forzata e poi arricchimento; §3 strutture
  documentali diverse; §5 sincrono per il pre-merge, batch per il notturno.

Il blueprint ha oggi 152 item di studio e 30 inediti riservati a due prove
complete da 60 item in 120 minuti.

Il piano di studio in otto sessioni è in [PIANO_STUDIO.md](PIANO_STUDIO.md).
