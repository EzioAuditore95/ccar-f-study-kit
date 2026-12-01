# narrow_task_decomposition: Screener di candidature, Hub & Spoke — troppo granulare vs ottimale — Guida ai concetti

Questo task si collega alla guida ufficiale d'esame (`../exam-guide.pdf`):
**Domain 1, Task Statement 1.6** ("Strategie di decomposizione" — è
l'oggetto diretto di questo task: come si sceglie il confine tra "un
solo spoke" e "due spoke separati") e **Task Statement 1.2**
("Coordinator-subagente, hub-and-spoke" — l'architettura scelta come
caso di studio, esplicitamente nominata così dall'utente). Riusa anche
tecniche già viste altrove: output strutturato (**Domain 4, Task 4.3**,
`decision_making/`), routing come codice puro e worker paralleli
indipendenti (`multi_agent_orchestration_parallel/`, sezioni 4-5 di
quel `CONCETTI.md`).

Scenario: uno **screener di candidature** (job application screener),
architettura **Hub & Spoke** come descritta dall'utente — un Hub
(coordinatore) che si occupa di **routing** e **aggregazione**, e spoke
indipendenti, ciascuno con una singola responsabilità: `keyword_scanner`
(skill richieste presenti?), `deep_evaluator` (fit di esperienza e
seniority), `red_flag_detector` (segnali preoccupanti). Il task
implementa **due versioni complete** dello stesso scenario, sugli stessi
4 candidati:

- `optimal.py` / `optimal_raw_api.py` — decomposizione calibrata sulla
  vera unità di giudizio
- `too_narrow.py` / `too_narrow_raw_api.py` — la stessa idea, spinta
  troppo in fondo su tre confini specifici

Non è un confronto teorico: gli stessi 4 candidati (`CANDIDATES`,
duplicati byte-per-byte in tutti e 4 gli script — vedi sezione 6)
attraversano entrambi i pipeline, e producono conteggi di chiamate ed
esiti diversi e osservabili.

**Terza variante** (sezioni 10+): nelle prime due, la decomposizione è
**decisa dal nostro codice** — un numero fisso di funzioni Python,
sempre le stesse. `coordinator_weak_prompt.py` /
`coordinator_strong_prompt.py` (+ i gemelli `_raw_api`) tengono
l'architettura fissa in un altro senso — stesso, unico tool generico
disponibile (`delegate_to_specialist`), stessi 4 candidati — ma è il
**coordinator stesso**, guidato solo dal proprio system prompt, a
decidere quante volte usarlo e con quale focus. L'unica variabile tra i
due script è il testo del prompt: debole in un caso, che insegna
esplicitamente il criterio della **decision dimension** (sezione 1)
nell'altro.

---

## 1. Il criterio: giudizio genuino vs operazione meccanica

La domanda che decide se "questo merita uno spoke a sé" non è "quante
cose sto controllando", ma: **questo passo richiede comprensione del
linguaggio naturale o correlazione di segnali deboli, o è già riducibile
a una regola/soglia su dati già noti?**

- `keyword_scanner` **resta** uno spoke (una chiamata a Claude) in
  entrambe le versioni di questo task, perché il giudizio non è
  meccanico: un curriculum può dimostrare "distributed systems" senza
  usare quelle parole ("migrazione a un'architettura event-driven"
  conta). Non è sostituibile con un `in candidate.resume`.
- `score_aggregator`, nella versione troppo granulare, **non** dovrebbe
  essere uno spoke: combina 2-3 valori già strutturati (booleani, enum,
  percentuali) con una soglia. Zero comprensione del linguaggio
  naturale nuova rispetto a quella già fatta dagli spoke a monte — pura
  aritmetica/logica condizionale.

Questo criterio, applicato consapevolmente, è quello che l'Hub della
versione ottimale rispetta ovunque: keyword_scanner, deep_evaluator e
red_flag_detector restano spoke (giudizio genuino); routing e
aggregazione restano codice (nessun giudizio nuovo, solo combinazione
deterministica di giudizi già presi).

**Formulazione più precisa**: il confine giusto per uno spoke è la
**decision dimension** di cui l'Hub ha bisogno come input distinto per
la decisione finale — non il singolo fatto o segnale che alimenta quella
dimension. Uno spoke = una decision dimension valutata con giudizio
genuino su tutto il contesto rilevante; mai uno spoke per ogni singolo
pezzo di evidenza che la compone. Si vede bene nel confronto fra i due
esempi opposti già discussi sopra:

- `keyword_scanner` valuta **già** una decision dimension unica — "skill
  fit" — pur leggendo quattro skill diverse in una sola chiamata. Non è
  spezzato per singola skill (che sarebbe un errore ancora più estremo di
  quelli dimostrati in `too_narrow.py`: 4 spoke, uno per skill, invece di
  1 spoke per l'intera dimension).
- `deep_evaluator` è una decision dimension — "seniority fit" — mentre
  `experience_evaluator` + `seniority_evaluator` (sezione 3, sotto) sono
  due **segnali** che alimentano la stessa identica dimension, spezzati
  senza che nessuno dei due costituisca da solo un giudizio autonomo
  sensato.
- `red_flag_detector` è una decision dimension — "rischio" — che esiste
  *proprio* nella correlazione fra segnali multipli (gap + job-hopping +
  data di certificazione impossibile). Spezzarlo per singolo segnale
  distruggerebbe la dimension stessa, non solo l'efficienza del
  pipeline.

---

## 2. Errore 1 — l'Hub che non fa routing (fan-out fisso)

`too_narrow.py::screen_candidate()` chiama SEMPRE tutti e quattro gli
spoke, in `asyncio.gather`, indipendentemente da cosa dice
`keyword_scanner`. Su **Marco Bianchi** (manca 3 skill su 4 — vedi
`CANDIDATES`), questo significa 4 chiamate di giudizio + 1 di
aggregazione = **5 chiamate a Claude** per un esito già chiaro dopo la
prima.

`optimal.py::route_and_screen()` fa la stessa chiamata a
`keyword_scanner`, ma poi **decide** (codice puro, `if skills_ratio <
0.5`) se vale la pena procedere. Su Marco Bianchi, ritorna dopo **1
sola chiamata**: `deep_evaluator` e `red_flag_detector` non vengono mai
invocati — non è che il loro risultato viene scartato, è che la
funzione non li chiama proprio (si veda `route_and_screen()`, il ramo
`if skills_ratio < 0.5: return ...` esce PRIMA di arrivare
all'`asyncio.gather` sui due spoke rimanenti).

Questo è, alla lettera, cosa vuol dire che l'Hub "si occupa delle
decisioni di routing": non semplicemente "smista sempre a tutti", ma
decide **quanti** spoke servono per QUESTO input specifico — lo stesso
principio di `route_and_execute()` in
`multi_agent_orchestration_parallel/main.py` (0/1/N worker in base al
contenuto), applicato qui a "vale la pena continuare lo screening?"
invece che "quanti domini servono?".

---

## 3. Errore 2 — spezzare un giudizio unico in due spoke senza contesto condiviso

`deep_evaluator` (versione ottimale) valuta **esperienza e seniority
insieme, come un solo giudizio**: gli anni contano solo in relazione a
cosa il candidato ha effettivamente fatto in quegli anni. Il prompt lo
dice esplicitamente: i titoli di lavoro da soli non bastano a stabilire
la seniority — va pesato lo scope reale (architettare sistemi, guidare
un team, possedere un layer dati end-to-end) almeno quanto il titolo.

`too_narrow.py` spezza lo stesso giudizio in due spoke "a singola
responsabilità" presi alla lettera: `experience_evaluator` (solo anni)
e `seniority_evaluator` (solo livello). Il problema non è la
separazione in sé — è che **nessuno dei due vede l'intero quadro**:
`seniority_evaluator` non conosce gli anni né lo scope descritto altrove
nel curriculum, quindi l'unica euristica economica che gli resta è il
titolo di lavoro ("based primarily on job title", nel suo system
prompt) — non per un errore di scrittura del prompt, ma perché è la
conseguenza diretta di avergli negato il contesto per fare di meglio.

**Giulia Conti** è costruita apposta per rendere visibile questo
problema: titolo "Software Engineer" invariato per 8 anni, ma scope
reale da senior (unica architetta della migrazione a microservizi,
proprietaria del data layer, guida un team on-call, mentore di 2
persone). Comportamento atteso:

| | `deep_evaluator` (optimal) | `experience_evaluator` + `seniority_evaluator` (too_narrow) |
|---|---|---|
| Input disponibile | Intero curriculum, un solo giudizio | Stesso curriculum, ma DUE giudizi isolati, nessuno vede la conclusione dell'altro |
| Segnale usato per la seniority | Anni + scope reale, esplicitamente pesati insieme | `experience_evaluator`: 8 anni, sopra soglia. `seniority_evaluator`: titolo mai cambiato -> rischio di concludere "mid", ignorando lo scope |
| Esito | Un solo verdetto coerente (`seniority_match`), spiegabile con UNA rationale | Due segnali potenzialmente in contraddizione, che il quinto spoke (`score_aggregator`) deve riconciliare **senza aver mai visto il curriculum** |

Questo è il costo reale della frammentazione: non “più chiamate” in
astratto, ma **perdita di un segnale che esiste solo nella
correlazione** fra due fatti — qui, anni e scope letti insieme.
`red_flag_detector` (identico in entrambe le versioni) è la controprova
per lo stesso principio applicato altrove: vede l'intera timeline di
**Luca Ferri** in un colpo solo, ed è così che riesce a correlare
job-hopping + gap non spiegato + una data di certificazione impossibile
in un unico giudizio di severità "alta" — frammentarlo (es. un
`gap_detector` e un `job_hopping_detector` separati) romperebbe
esattamente questa correlazione, con lo stesso meccanismo appena visto
per `deep_evaluator`.

---

## 4. Errore 3 — l'aggregazione delegata a uno spoke, invece che codice dell'Hub

Nello scenario descritto dall'utente, l'Hub "si occupa delle decisioni
di routing e di aggregazione": l'aggregazione è, per definizione
dell'architettura stessa, un compito dell'Hub — non di un quarto (qui,
quinto) agente.

`too_narrow.py::score_aggregator()` è una chiamata a Claude che riceve
i risultati già strutturati di 4 spoke come testo e li deve
"combinare" in una decisione finale. `optimal.py`/`optimal_raw_api.py`
risolvono lo stesso problema con `scoring.py::aggregate_score()` —
codice Python puro, importato (non duplicato) da entrambi gli script,
stessa convenzione di `decision_tree.py` in `decision_making/` (vedi
`scoring.py`, che spiega perché qui, a differenza dei dati di dominio,
la duplicazione sarebbe un rischio invece che una garanzia di
indipendenza: le due implementazioni devono prendere la STESSA
decisione sullo stesso input, non una decisione "simile").

Conseguenza pratica, non solo stilistica: `aggregate_score()` è
**testabile offline**, senza alcuna chiamata a Claude — vedi
`test_optimal.py`, 7 asserzioni su casi di soglia (skill parziali,
seniority "below" con skill complete, red flag "low", eccetera), tutte
verificate eseguendo lo script (7/7 passate, nessuna dipendenza da
`claude-agent-sdk`/`anthropic` installati). `score_aggregator`, in
`too_narrow.py`, non ha un equivalente possibile: per verificarlo serve
davvero interrogare Claude, e — a differenza di codice deterministico —
non c'è garanzia che lo stesso identico input produca la stessa,
identica decisione a ogni esecuzione.

---

## 5. Conseguenze pratiche, candidato per candidato (log reali)

`optimal.py` e `too_narrow.py` sono stati eseguiti dal vivo contro la
sessione CLI autenticata (`claude-agent-sdk` installato in un venv
dedicato). Risultati effettivi, non previsti a tavolino:

| Candidato | `optimal.py` | `too_narrow.py` |
|---|---|---|
| **Elena Rossi** | 3 chiamate → `interview` | 5 chiamate → `interview` |
| **Marco Bianchi** (manca 3/4 skill) | **1 chiamata** → `reject` (`route_and_screen()` esce subito dopo `keyword_scanner`, sezione 2) | 5 chiamate → **`interview`** |
| **Giulia Conti** (titolo fuorviante, scope da senior) | 3 chiamate → `reject` | 5 chiamate → `interview` |
| **Luca Ferri** (skill/anni a posto, red flag correlati) | 3 chiamate → `reject` | 5 chiamate → `reject` |

Costo totale delle 4 candidature: **$0.28** (`optimal.py`) contro
**$0.49** (`too_narrow.py`) — +75%, coerente con le chiamate in più.

Tre riscontri reali, non solo previsti dal disegno dei prompt:

1. **Marco Bianchi — la decisione stessa cambia, non solo il costo.**
   `score_aggregator` (`too_narrow.py`) riceve lo stesso gap di skill
   (1/4) che in `optimal.py` fa scattare un `reject` automatico in
   codice, ma **decide "interview"** — nonostante il proprio system
   prompt dica esplicitamente *"treat a large skill gap as
   disqualifying"*. La delega a un modello di una soglia che in
   `aggregate_score()` è un semplice `if` non garantisce che la soglia
   venga rispettata: è la sezione 4 di questo documento, confermata da
   un log reale invece che solo argomentata.
2. **Giulia Conti — la contraddizione prevista si è verificata.**
   `experience_evaluator` → `years_meets_minimum: true` (8 anni).
   `seniority_evaluator`, isolato → `seniority_level: "mid"`, guardando
   solo il titolo "Software Engineer" mai cambiato. Lo stesso identico
   curriculum, letto in un colpo solo da `deep_evaluator` in
   `optimal.py`, produce `seniority_match: "exceeds"` — riconoscendo lo
   scope reale (architetta, owner del data layer, mentore) oltre il
   titolo. Due giudizi opposti sulla stessa persona, a seconda di dove
   passa il confine dello spoke — esattamente la sezione 3.
3. **Luca Ferri — un fallimento degenere non previsto, ancora più netto
   della contraddizione.** Il curriculum di Luca Ferri non contiene mai
   titoli di lavoro espliciti (solo "7 years of experience... across
   five different companies"). `seniority_evaluator`, istruito a
   giudicare "based primarily on job titles", risponde testualmente:
   *"I cannot provide an accurate seniority assessment because the
   resume contains no job titles... To proceed, I need the candidate's
   specific job titles"* — e poi produce comunque un output strutturato
   (`seniority_level: "junior"`, un default alla cieca, non un
   giudizio) perché lo schema lo richiede. `deep_evaluator`, in
   `optimal.py`, con lo stesso identico testo ma senza il vincolo
   "solo titoli", produce invece un giudizio motivato e coerente
   (`seniority_match: "below"`, con rationale su job-hopping e assenza
   di scope architetturale). Restringere il segnale disponibile a uno
   spoke non produce solo un giudizio più povero: può produrre un
   giudizio **inventato per riempire uno schema**, quando il segnale
   richiesto semplicemente non esiste nell'input.

**Nota sulla parte non verificata dal vivo**: le versioni raw API
(`optimal_raw_api.py`, `too_narrow_raw_api.py`) non sono state eseguite
in questo ambiente — nessun `ANTHROPIC_API_KEY` disponibile (stesso
limite già segnalato in `multi_agent_orchestration_parallel/CONCETTI.md`,
sezione 9); il comportamento atteso resta per analogia diretta con le
versioni SDK appena verificate, stessi prompt e stessa logica di
aggregazione. La logica di aggregazione pura, indipendentemente da
questo, resta verificata offline senza alcuna chiamata a Claude —
`test_optimal.py`, 7/7 asserzioni passate eseguendo lo script.

---

## 6. Nota sulla convenzione dei dati di dominio (eccezione)

`CANDIDATES` e `JOB_REQUIREMENTS` sono duplicati **byte-per-byte** in
tutti e 4 gli script (`optimal.py`, `optimal_raw_api.py`,
`too_narrow.py`, `too_narrow_raw_api.py`) — non solo per la consueta
convenzione di questo repository (vedi `CLAUDE.md`), ma perché è
**l'unica cosa che rende il confronto ottimale/troppo-granulare
significativo**: qualunque deriva fra i candidati usati dalle due
versioni renderebbe i conteggi di chiamate e gli esiti non
confrontabili. Per lo stesso motivo, la logica di aggregazione
(`scoring.py::aggregate_score()`) è invece **condivisa e importata**,
non duplicata (sezione 4): lì la duplicazione sarebbe un rischio di
divergenza silenziosa, non una garanzia di indipendenza fra script
"gemelli" come per i dati.

Lo stesso principio, applicato più a fondo, vale per la terza variante
(sezione 10+): `coordination_sdk.py` e `coordination_raw_api.py`
condividono TUTTO — schemi dei tool, prompt dello specialist, persino la
funzione `run_all()` che esegue il confronto — tra `coordinator_weak_prompt*`
e `coordinator_strong_prompt*`. Qui la posta in gioco è più alta che per
`scoring.py`: se anche un solo dettaglio di questa meccanica differisse
impercettibilmente tra le due varianti, l'affermazione "l'unica variabile
è il prompt" smetterebbe di essere vera. `CANDIDATES`/`JOB_REQUIREMENTS`
restano invece duplicati anche in questi due moduli condivisi, non
importati da `optimal.py` — importarli avrebbe costretto
`coordination_raw_api.py` a dipendere da `claude_agent_sdk` solo per
leggere una lista di candidati, un accoppiamento non necessario.

---

## 7. Confronto SDK vs API raw

Come negli altri task di questo repository con doppia implementazione,
il pattern applicativo (spoke = una chiamata a output strutturato,
routing e aggregazione = codice puro) è identico; cambia il meccanismo:

| Concetto | `optimal.py` / `too_narrow.py` (SDK) | `optimal_raw_api.py` / `too_narrow_raw_api.py` (API raw) |
|---|---|---|
| Chi scrive il ciclo agentico | Il motore dell'Agent SDK (`query()`) — ma qui non c'è un vero ciclo multi-turno da scrivere: ogni spoke è UNA chiamata a output strutturato, come `classify()` in `decision_making/code_driven_example.py` | Nessun ciclo `for turn in range(...)`: una singola `client.messages.create()` per spoke, esattamente come `classify()` in `decision_making/code_driven_example_raw_api.py` — il tool forzato è un contenitore tipizzato, non viene mai eseguito |
| Output strutturato | `output_format` (JSON schema) nelle `*_OPTIONS` | Tool forzato (`tool_choice={"type": "tool", "name": ...}`) — stessa tecnica di `decision_making/code_driven_example_raw_api.py` |
| Visibilità di `stop_reason` | Il ciclo è dentro `query()` (il valore è comunque su ogni `AssistantMessage`); il segnale che conta qui è `message.structured_output` sul `ResultMessage`, non `stop_reason` direttamente (nessuno spoke di questo task esegue un tool vero, quindi non c'è mai un ciclo `tool_use` da pilotare) | Diretta: si legge `response.content` cercando il blocco `tool_use`, ma — a differenza di `weather_example_raw_api.py` — non serve controllare `stop_reason == "tool_use"` per decidere di continuare il ciclo, perché non c'è nessun turno successivo da fare |
| Chi costruisce i messaggi `tool_use`/`tool_result` | Il motore, internamente, per implementare `output_format` (lo stesso meccanismo `StructuredOutput` osservato in `decision_making/CONCETTI.md`, sezione 8, e in `multi_agent_orchestration_parallel/CONCETTI.md`, sezione 7) | Il nostro codice legge `tool_use_block.input` direttamente — nessun `tool_result` viene mai rimandato indietro, perché il tool non viene "eseguito" (stessa scelta di `code_driven_example_raw_api.py`) |
| Parallelismo reale (`deep_evaluator` + `red_flag_detector`) | `asyncio.gather` su due sessioni `query()` indipendenti — due processi CLI concorrenti | `asyncio.gather` su due `client.messages.create()` — richiede `anthropic.AsyncAnthropic`, non il client sincrono (altrimenti nessuna concorrenza reale, stesso punto di `multi_agent_orchestration_parallel/main_raw_api.py`, sezione 9 di quel `CONCETTI.md`) |
| Aggregazione (`optimal*`) | `scoring.py::aggregate_score()`, importato — nessuna chiamata a Claude in nessuna delle due versioni | Stessa funzione, stesso import — identico |
| Aggregazione (`too_narrow*`) | `score_aggregator()` come chiamata `query()` con `output_format` | `score_aggregator()` come chiamata `client.messages.create()` con tool forzato |
| Autenticazione | Sessione CLI `claude` già autenticata — nessuna `ANTHROPIC_API_KEY` richiesta | `ANTHROPIC_API_KEY` esplicita nell'ambiente |
| Cosa fornisce l'SDK di default e manca nell'API raw | System prompt agentico di default, gestione della sessione CLI, meccanismo `StructuredOutput` automatico per `output_format` | Nessuno di questi — lo schema JSON va incapsulato a mano in un tool e forzato con `tool_choice`, come ovunque in questo repository |

---

## 8. Elementi tecnici del codice

| Elemento | Cos'è |
|---|---|
| `output_format={"type": "json_schema", "schema": ...}` | Meccanismo dell'Agent SDK per forzare una risposta strutturata — stesso schema JSON in tutti gli spoke di questo task, nessun tool applicativo coinvolto |
| `tool_choice={"type": "tool", "name": ...}` | Equivalente raw API: forza Claude a chiamare esattamente quel tool, usato come contenitore per l'output strutturato (non eseguito) |
| `asyncio.gather(...)` | Lancia coroutine concorrentemente; usato sia per i 2 spoke indipendenti in `optimal*` (quando il routing lo richiede) sia per i 4 spoke sempre-invocati in `too_narrow*` |
| `anthropic.AsyncAnthropic` | Client HTTP asincrono, necessario perché `asyncio.gather` su più `create()` produca concorrenza HTTP reale (non il client sincrono `anthropic.Anthropic`) |
| `scoring.py` (modulo condiviso) | Unica eccezione alla convenzione "dati di dominio duplicati": logica deterministica, importata da entrambi gli script `optimal*` per garantire la stessa decisione sullo stesso input |
| `test_optimal.py` | Test offline con `assert` semplici, zero dipendenze esterne — verifica `aggregate_score()` su 7 casi di soglia |
| `delegate_to_specialist` (tool generico) | Un solo parametro libero, `focus`, scritto dal coordinator stesso — non un catalogo di tool specifici. È questo che rende la decomposizione DAVVERO dinamica (sezione 10) |
| `record_final_decision` (tool, non `output_format`) | La decisione finale è un tool che il coordinator sceglie di chiamare quando ha abbastanza risultati, non un formato imposto a tempo fisso — coerente con la versione raw, dove `output_format` non esiste (sezione 11) |
| Scansione di `ToolUseBlock` nello stream (SDK) | Come si estrae `record_final_decision.input` senza `ResultMessage.structured_output`: si cerca il blocco per nome dentro ogni `AssistantMessage`, la sessione continua da sola fino alla fine (sezione 11) |
| `query()` innestata dentro un `@tool` (SDK) | `delegate_to_specialist` esegue una seconda sessione `query()` indipendente al suo interno — un terzo modo di delegare a uno "specialist", oltre al tool built-in `Agent` (`coordinator_agent_basic/`) e a `asyncio.gather` su sessioni sorelle (`multi_agent_orchestration_parallel/`) |

---

## 9. Mappa concetti → codice

| Concetto | `optimal.py` / `optimal_raw_api.py` | `too_narrow.py` / `too_narrow_raw_api.py` |
|---|---|---|
| Criterio giudizio vs meccanica (sezione 1) | `keyword_scanner()` resta spoke; `aggregate_score()` è codice | `score_aggregator()` è uno spoke anche se il compito è meccanico |
| Routing come decisione dell'Hub (sezione 2) | `route_and_screen()`, ramo `if skills_ratio < 0.5` | `screen_candidate()`: fan-out fisso, nessun ramo di uscita anticipata |
| Giudizio unico vs frammentato (sezione 3) | `deep_evaluator()` | `experience_evaluator()` + `seniority_evaluator()` |
| Correlazione su timeline intera (sezione 3) | `red_flag_detector()` (identico in entrambe le versioni) | `red_flag_detector()` (identico) |
| Aggregazione come codice vs spoke (sezione 4) | `scoring.py::aggregate_score()`, importato | `score_aggregator()`, chiamata a Claude |
| Testabilità offline (sezione 4) | `test_optimal.py` | Nessun equivalente possibile |
| Parallelismo reale | `asyncio.gather` su `deep_evaluator`/`red_flag_detector` | `asyncio.gather` su tutti e 4 gli spoke di giudizio |
| Convenzione dati duplicati (sezione 6) | `CANDIDATES`/`JOB_REQUIREMENTS` in ogni script | idem |
| "Stretta" = granulare (qui) vs copertura incompleta (guida); piano adattivo per task aperti | teoria, §17 | — |

| Concetto (terza variante, sezioni 10+) | `coordinator_weak_prompt*` | `coordinator_strong_prompt*` |
|---|---|---|
| Unica variabile | `COORDINATOR_WEAK_SYSTEM_PROMPT` — vago, nessuna guida sulla granularità | `COORDINATOR_STRONG_SYSTEM_PROMPT` — elenca le decision dimension attese e vieta esplicitamente di spezzarle |
| Meccanica (identica in entrambi) | `coordination_sdk.py::run_candidate()` / `coordination_raw_api.py::run_candidate()`, importate | idem |
| Osservabile della decomposizione | `delegations` (lista di `{focus, finding}`) — la granularità scelta dal coordinator, in chiaro | idem |
| Risultato reale (sezione 12) | 4/3/3/3 deleghe, esiti più clementi | 2/2/3/3 deleghe, esiti più vicini a `optimal.py` |

---

## 10. La terza variante: decomposizione dinamica guidata dal prompt

Nelle prime due varianti, "quanti spoke" e "cosa valuta ciascuno" sono
decisioni del NOSTRO codice Python — fisse, scritte in anticipo, sempre
le stesse a ogni esecuzione. `coordinator_weak_prompt.py` e
`coordinator_strong_prompt.py` (+ gemelli `_raw_api`) spostano quella
decisione dentro il modello: il coordinator ha un **solo tool generico**,
`delegate_to_specialist(focus)`, e decide da sé — turno per turno, in
base al proprio ragionamento — quante volte chiamarlo e con quale
`focus`. Non c'è più `keyword_scanner`/`deep_evaluator`/`red_flag_detector`
come funzioni distinte: quelle tre "decision dimension" (sezione 1) ora
devono emergere dal ragionamento del coordinator, se emergono.

L'"architettura fissa" richiesta per questo confronto non è più "stesso
numero di spoke" (qui il numero non è nemmeno noto in anticipo), ma
**stesso set di strumenti disponibili**: `delegate_to_specialist` e
`record_final_decision`, identici — stesso schema, stessa descrizione,
stesso `SPECIALIST_SYSTEM_PROMPT` per il "sotto-modello" che risponde a
ogni delega — in `coordination_sdk.py`/`coordination_raw_api.py`,
importati da entrambe le varianti (sezione 6). L'UNICA riga di codice che
cambia tra `coordinator_weak_prompt.py` e `coordinator_strong_prompt.py`
è la costante `COORDINATOR_*_SYSTEM_PROMPT`.

Il prompt debole non dice nulla su COME decomporre: delega "whatever
parts... you find useful". Il prompt forte rende esplicito e operativo
il criterio della decision dimension discusso nella sezione 1 — elenca le
tre dimensioni attese per questo ruolo (skill fit, seniority fit, rischio)
e vieta esplicitamente di spezzarle in deleghe separate.

---

## 11. Come si intercetta la decisione, senza `output_format`

Con `output_format` (usato ovunque in `optimal.py`/`too_narrow.py`), la
decisione finale arriva pulita su `ResultMessage.structured_output`,
sempre nella stessa forma. Qui non si può usare: il numero di turni prima
della decisione non è noto in anticipo (dipende da quante deleghe il
coordinator decide di fare), quindi la decisione finale è invece un
**secondo tool esplicito**, `record_final_decision`, che il coordinator
sceglie di chiamare quando ritiene di avere abbastanza risultati — non
un formato imposto a un turno fisso.

Lato SDK, questo significa scorrere lo stream cercando, tra i blocchi di
ogni `AssistantMessage`, un `ToolUseBlock` con nome
`mcp__coordination__record_final_decision`: il suo `.input` è la
decisione (`coordination_sdk.py::run_candidate()`). La sessione
`query()` prosegue comunque fino alla fine da sola — non serve
interromperla quando si trova il blocco, solo continuare a leggere lo
stream. Lato API raw, lo stesso principio ma esplicito: il ciclo
manuale (`coordination_raw_api.py::run_candidate()`) continua finché non
arriva un `tool_use` su `record_final_decision`, non finché
`stop_reason` smette di essere `"tool_use"` come negli altri script raw
di questo repository — qui il modello può chiamare
`delegate_to_specialist` più e più volte, quindi "tool_use" da solo non
basta più come segnale di arresto.

`delegate_to_specialist`, dentro la sua implementazione Python, esegue a
sua volta una sessione `query()` indipendente (lato SDK) o una seconda
`client.messages.create()` (lato raw) — un **terzo modo di delegare** in
questo repository, oltre al tool built-in `Agent`
(`coordinator_agent_basic/`) e a `asyncio.gather` su sessioni sorelle
(`multi_agent_orchestration_parallel/`): qui la sessione annidata vive
dentro l'esecuzione di un NOSTRO tool, non dentro il motore dell'SDK.

---

## 12. Risultati reali: prompt debole vs prompt forte

Eseguiti dal vivo, stessi 4 candidati, stessa sessione CLI autenticata:

| Candidato | Prompt debole — deleghe | Prompt debole — decisione | Prompt forte — deleghe | Prompt forte — decisione |
|---|---|---|---|---|
| **Elena Rossi** | 4 | `interview` | 2 | `interview` |
| **Marco Bianchi** | 3 | `interview` | 2 | **`reject`** |
| **Giulia Conti** | 3 | `interview` | 3 | **`reject`** |
| **Luca Ferri** | 3 | `reject` | 3 | `reject` |

Costo totale delle 4 candidature: **$0.37** (debole) contro **$0.43**
(forte) — vedi sezione 15, non è la direzione che ci si aspetterebbe.

Una prima osservazione onesta: il prompt debole **non è degenerato**
quanto il disegno del task temeva (nessuna delega per singola skill, mai
vicino al backstop di 20 turni). Ha comunque frammentato più del
necessario — su Elena Rossi, ad esempio, ha diviso quella che dovrebbe
essere una sola "skill fit" in due deleghe separate ("architecture and
design capabilities... distributed systems... AWS" e "backend engineering
fundamentals... Python and PostgreSQL"), più due deleghe aggiuntive
(leadership, career trajectory) che si sovrappongono parzialmente alla
dimension "seniority fit". Il prompt forte, sugli stessi 4 candidati,
etichetta le proprie deleghe **letteralmente** con i nomi delle tre
dimension ("Skill fit:", "Seniority fit:", "Risk assessment:") — un'eco
diretta e osservabile del prompt nel comportamento del modello.

---

## 13. Due decisioni su quattro cambiano davvero

Come già osservato per `optimal.py`/`too_narrow.py` (sezione 5), il
punto non è solo il numero di chiamate: su metà dei candidati, **la
decisione finale stessa cambia** in base al solo testo del prompt del
coordinator, a parità di tool disponibili e di candidato.

- **Marco Bianchi** (manca skill chiave: distributed systems, AWS,
  PostgreSQL): il coordinator debole delega separatamente "technical
  depth", "gap significance" e "seniority", e la sua rationale finale
  concede il beneficio del dubbio — *"may prove suitable for senior if
  interview reveals deeper systems thinking than resume suggests"* →
  `interview`. Il coordinator forte, con solo 2 deleghe esplicite (skill
  fit, seniority fit), è netto: *"fundamental skill mismatch... a
  disqualifying gap for a Senior role"* → `reject`.
- **Giulia Conti** (titolo invariato, scope da senior): il coordinator
  debole tratta il disallineamento titolo/scope come un dettaglio da
  chiarire in colloquio — *"worth moving forward"* → `interview`. Il
  coordinator forte lo legge come segnale di rischio da valutare insieme
  alle altre dimension, e nota anche che la skill Python, pur elencata,
  non è mai descritta esplicitamente nel testo — *"unverified Python...
  seniority ambiguous... warrants rejection"* → `reject`.

Elena Rossi e Luca Ferri, sugli stessi due prompt, arrivano invece alla
stessa decisione in entrambe le versioni — la controprova che, anche qui
come nella sezione 5, non ogni candidato è ugualmente sensibile al
confine di decomposizione: lo è quando il segnale corretto dipende da
COME viene letto e correlato (Marco, Giulia), non quando è già netto di
suo (Elena: tutto a posto; Luca: red flag pesanti e inequivocabili).

---

## 14. Convergenza col codice deterministico

Confrontando questa terza variante con le prime due (sezione 5) emerge
un pattern: sugli stessi identici candidati, il coordinator con **prompt
forte** converge verso le decisioni di `optimal.py` (codice
deterministico) più spesso di quello con prompt debole:

| Candidato | `optimal.py` (codice) | Coordinator, prompt debole | Coordinator, prompt forte |
|---|---|---|---|
| Marco Bianchi | `reject` | `interview` ⚠️ | `reject` ✓ |
| Giulia Conti | `reject` | `interview` ⚠️ | `reject` ✓ |
| Elena Rossi | `interview` | `interview` ✓ | `interview` ✓ |
| Luca Ferri | `reject` | `reject` ✓ | `reject` ✓ |

Non è una legge generale — sono 4 candidati, non un campione statistico
— ma è coerente con il resto del task: un prompt che rende esplicito
QUALE segnale conta e COME va letto porta il giudizio del modello più
vicino a quello che una soglia scritta a mano (`aggregate_score()`)
applicherebbe senza eccezioni. Un prompt vago lascia più margine al
modello per "ammorbidire" un segnale scomodo (il gap di skill di Marco,
il rischio di Giulia) in una raccomandazione più cauta ma meno allineata
alla policy implicita del sistema.

---

## 15. Una sorpresa: il prompt forte non è sempre più economico

**$0.37** (debole) contro **$0.43** (forte) sulle stesse 4 candidature —
il prompt forte costa di più, non di meno, nonostante produca meno
deleghe su 2 candidati su 4 (2 contro 4 su Elena, 2 contro 3 su Marco).
Il motivo è semplice e vale la pena renderlo esplicito: il prompt forte
è molto più lungo (elenca le tre decision dimension per esteso, con le
istruzioni su cosa NON fare), e quel testo pesa come input token **a
ogni turno** della sessione del coordinator — il risparmio sulle deleghe
non basta a compensarlo su questo numero di candidati.

Non invalida la sezione 14: la qualità e la coerenza della decisione
restano misurabilmente migliori con il prompt forte. Ma smentisce
un'assunzione facile ("un prompt migliore costa sempre meno perché
decompone meglio") — è un'altra istanza della stessa disciplina di
tutto questo task: **verificare, non assumere**, anche quando la
direzione sembra ovvia (si veda la sezione 5, sui riscontri reali diversi
da quelli previsti dal disegno dei prompt).

---

## 16. SDK vs API raw per la terza variante

Il confronto di fondo resta quello della sezione 7 (chi scrive il ciclo,
`output_format` vs tool forzato, autenticazione); qui la differenza
degna di nota è specifica di questa variante:

| Concetto | `coordinator_*_prompt.py` (SDK) | `coordinator_*_prompt_raw_api.py` (raw) |
|---|---|---|
| Segnale di arresto del ciclo | Nessuno esplicito: `query()` gestisce il ciclo da sé, noi osserviamo lo stream finché non troviamo il `ToolUseBlock` di `record_final_decision` | Esplicito e scritto a mano: `for turn in range(COORDINATOR_MAX_TURNS)`, il ciclo esce con un `break` non appena `decision is not None` — a differenza degli altri script raw di questo repository, `stop_reason != "tool_use"` da solo NON è il segnale giusto qui |
| Delega annidata | `query()` innestata dentro `@tool` (`_make_delegate_tool`) | Una seconda `client.messages.create()` dentro `run_specialist()`, chiamata direttamente dal ciclo del coordinator, non da un "tool" nel senso SDK del termine |
| Tool multipli nello stesso turno | Il motore esegue tutti i `ToolUseBlock` di un `AssistantMessage` e produce i `tool_result` corrispondenti automaticamente | Il nostro codice itera esplicitamente su `[b for b in response.content if b.type == "tool_use"]`, eseguendo ciascuno e costruendo l'array di `tool_result` a mano |

---

## 17. Due significati di "stretta", e il piano che si adatta

*(Task Statement 1.2-K4 e 1.6-S3/K3, sprint del 16/11: solo teoria.)*

**Attenzione al vocabolario.** In questo task "decomposizione troppo
stretta" vuol dire **troppo granulare**: un giudizio unico spezzato in
pezzi che non vedono il contesto l'uno dell'altro. Nella guida d'esame
(sample question 7) la stessa espressione indica la **copertura
incompleta**: un tema ampio ridotto a pochi sottotemi vicini, così che
interi settori restano fuori. Allo stem che dice "ogni subagente ha fatto
bene il suo lavoro, ma il report non copre X e Y" si risponde con la
seconda lettura: il problema è la decomposizione del coordinator. Vedi
`research_pipeline_provenance/CONCETTI.md` §2bis.

**Task aperti: mappare, dare priorità, adattare il piano.** "Aggiungi test
completi a un codice legacy" non ha una decomposizione giusta scritta in
anticipo. Il pattern è:

1. **mappare** la struttura (moduli, punti d'ingresso, dipendenze, test
   già presenti);
2. **dare priorità** per rischio e valore (il modulo dei pagamenti prima
   dei formattatori);
3. procedere a pezzi e **riscrivere il piano** a ogni scoperta: se il
   modulo dei pagamenti dipende da un client HTTP globale non iniettabile,
   il prossimo sotto-task diventa "introdurre un punto d'iniezione", che
   nel piano iniziale non c'era.

È la decomposizione **adattiva** (§10): i sotto-task nascono da ciò che si
scopre. Una pipeline fissa (prompt chaining) va bene per lavori prevedibili
come la review per file + integrazione di `ci_code_review`; per
un'indagine aperta fallisce proprio nel punto in cui la realtà diverge dal
piano.

## Concetto centrale da portarsi a casa

"Single responsibility" per uno spoke non vuol dire "il compito più
piccolo possibile in cui riesco a spezzare il problema" — vuol dire **il
confine dove il giudizio smette di richiedere comprensione del
linguaggio naturale, o smette di aver bisogno del contesto che un altro
spoke sta già leggendo**. Decomporre oltre quel confine non rende
l'architettura più pulita: la rende più lenta (chiamate che un `if` in
codice avrebbe evitato — sezione 2), meno affidabile (giudizi correlati
letti da spoke che non si vedono a vicenda — sezione 3) e meno
verificabile (logica meccanica delegata a un modello invece che a
codice testabile offline — sezione 4). Lo stesso identico principio, in
direzione opposta, vale per l'aggregazione: l'Hub non ha bisogno di uno
spoke in più per fare la sua parte, quando la sua parte è già
codificabile in un `if`/`elif`.

La terza variante (sezioni 10-16) aggiunge una sfumatura che le prime due,
da sole, non potevano mostrare: lo stesso criterio della decision
dimension non riguarda solo COME un'architettura viene scritta in codice
— riguarda anche COME viene comunicata a un coordinator a cui è
lasciata la libertà di decomporre da solo. Un'architettura corretta sulla
carta (stesso, unico tool per tutti) può comunque produrre una
decomposizione peggiore se il prompt non dice mai al modello *quali*
sono le dimension attese — e, sui candidati più ambigui di questo task
(Marco Bianchi, Giulia Conti), quella differenza non è cosmetica:
cambia la decisione finale, non solo il numero di chiamate. Tre task
diversi, sempre la stessa domanda sotto: **quanti agenti servono, e per
cosa, esattamente** — a volte la risposta si scrive in Python
(`optimal.py`), a volte va insegnata al modello che deve trovarla da solo
(`coordinator_strong_prompt.py`).
