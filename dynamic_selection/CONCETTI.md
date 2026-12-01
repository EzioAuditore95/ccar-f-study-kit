# dynamic_selection: scegliere QUALE pipeline lanciare, in base all'input — Guida ai concetti

Questo task si collega alla guida ufficiale d'esame (`../exam-guide.pdf`):
**Domain 1, Task Statement 1.6** ("Strategie di decomposizione": pipeline
fissa contro scelta adattiva in base all'input — è l'oggetto diretto di
questo task) e **Task Statement 1.2** ("Coordinator-subagente,
hub-and-spoke": il selector è la decisione di routing dell'Hub, portata
a livello di *pipeline intera*). Riusa **Domain 4, Task 4.3** (output
strutturato con schema JSON e enum chiuso, vedi `decision_making/`).

> Mappatura verificata il 04/11/2026 sul testo della guida (vedi
> `docs/GAP_ANALYSIS.md`): il task copre 1.6-K1 e 1.6-S1 (pipeline fissa contro
> scelta adattiva) e 1.2-S1 (scegliere quali subagenti invocare invece di
> lanciare sempre tutta la pipeline).

**Doppia implementazione**: `dynamic_selection.py` (Agent SDK) e
`dynamic_selection_raw_api.py` (API grezza). Confronto nella sezione 8.

Use case: **lo stesso di `narrow_task_decomposition/`** — screener di
candidature per "Senior Backend Engineer", Hub & Spoke, stessi spoke
(`keyword_scanner`, `deep_evaluator`, `red_flag_detector`), stessi 4
candidati. Cambia la domanda. Lì: *dove passa il confine di uno spoke?*
Qui: *avendo già delle pipeline pronte, quale conviene lanciare per
QUESTO candidato — senza lanciarle tutte?*

---

## 1. Selezione, routing, decomposizione: tre cose diverse

| | Chi decide | Cosa decide | Dove nel repo |
|---|---|---|---|
| **Decomposizione** | il nostro codice (o il coordinator, se dinamica) | come si *spezza* il lavoro in spoke | `narrow_task_decomposition/` |
| **Routing** | codice | se *proseguire* dopo un passo (`if skills_ratio < 0.5`) | `optimal.py::route_and_screen()` |
| **Selezione dinamica** | un modello (il *selector*) | *quale pipeline intera*, tra quelle esistenti, eseguire | `dynamic_selection.py::select_and_screen()` |

Analogia: il triage di un pronto soccorso. Non si fanno tutti gli esami
a tutti (pipeline unica), e non si inventa un percorso nuovo per ognuno
(decomposizione libera). Un infermiere guarda il paziente e lo manda a
uno dei percorsi già definiti: codice verde, radiografia, cardiologia.
L'infermiere non cura: smista. Il selector è lui.

Il punto d'esame: la selezione dà **adattività senza perdere
controllo**. Le pipeline sono scritte e testate da noi; il modello
sceglie solo tra opzioni note.

---

## 2. Il catalogo: le pipeline sono DATI

`pipelines.py::PIPELINES` descrive ogni pipeline come lista di *stage*:
gli spoke dentro uno stage girano in parallelo (`asyncio.gather`), gli
stage in sequenza.

| Pipeline | Stage | Costo | Si sceglie quando |
|---|---|---|---|
| `skills_triage` | `[keyword]` | 1 | mancano evidentemente quasi tutte le skill |
| `skills_seniority` | `[keyword, deep]` | 2 | profilo lineare, rischio assente |
| `risk_first` | `[red_flags]` → `[keyword, deep]` | 1 o 3 | segnali di rischio già evidenti |
| `skills_first_gated` | `[keyword]` → `[deep, red_flags]` | 1 o 3 | skill parziali o indirette, nessun segnale chiaro |
| `full_screening` | `[keyword, deep, red_flags]` | 3 | informazioni insufficienti; **default sicuro** |

Perché dati e non funzioni: il testo `use_when` è l'unica interfaccia fra
catalogo e selector. Aggiungere una pipeline significa aggiungere una
voce, e il selector la "vede" subito, senza toccare il suo codice.
Il `use_when` va scritto come criterio **osservabile sul curriculum**
("un solo datore, date coerenti"), non come descrizione generica ("per
profili semplici"): un criterio vago produce selezioni a caso.

---

## 3. Il selector: una chiamata, un enum chiuso, nessun verdetto

Il selector (`select_pipeline()`) è **una sola chiamata** a output
strutturato. Lo schema (`SELECTOR_SCHEMA`) ha tre campi:

- `signals`: i fatti osservati nel curriculum
- `pipeline`: **enum chiuso** sui nomi del catalogo — non può inventarne
  una; lo schema è generato dal catalogo, quindi non può nemmeno
  disallinearsi
- `rationale`: una frase sul perché

Due scelte di progetto:

1. **Il selector non decide mai assunzione o scarto.** Sceglie *quanto
   lavoro serve*. Se giudicasse anche l'esito, avremmo reintrodotto uno
   spoke di giudizio senza i vincoli degli altri.
2. **La scelta è ispezionabile.** `signals` e `rationale` permettono di
   capire *perché* ha scelto — utile per debug e per correggere i
   `use_when` quando sbaglia.

Fallback: `resolve_pipeline()` rimanda a `full_screening` se il nome è
assente o sconosciuto. Il default è la pipeline *più costosa ma più
sicura*: un errore di selezione degrada in spesa, non in qualità.

---

## 4. Arresto anticipato: ancora codice, non modello

Dentro una pipeline, dopo ogni stage, `is_terminal()` controlla se
l'esito è già deciso (gap di skill sotto il 50% o red flag gravi). Se sì,
gli stage successivi non partono. È lo stesso principio del routing di
`optimal.py`, ma applicato a *qualunque* pipeline del catalogo.

Due livelli, due responsabili: il **modello sceglie il percorso**, il
**codice decide quando fermarsi**. Una soglia numerica non va delegata a
un modello (vedi `narrow_task_decomposition/CONCETTI.md`, sezione 4,
dove `score_aggregator` ha ignorato una soglia esplicita).

---

## 5. Escalation: sbagliare la selezione non deve sbagliare la decisione

Una selezione può essere sbagliata. Esempio: il selector sceglie
`skills_triage` ("mancano le skill"), ma lo scanner trova le skill a
posto. Ora manca l'unico giudizio indispensabile, la seniority.

`run_pipeline()` non decide al buio: se l'esito non è terminale e
`deep` è assente, **completa gli spoke mancanti** e segna
`escalated=True`. Una selezione sbagliata costa **chiamate in più**, non
una **decisione sbagliata**. Questo è ciò che rende accettabile affidare
la scelta a un modello: l'errore ha un costo limitato e visibile.

L'escalation è verificata offline (`test_pipelines.py`); nell'esecuzione
reale di questo task **non è scattata** (nessuna selezione sbagliata
in questo caso), quindi la sezione 9 non la mostra dal vivo.

---

## 6. Aggregazione con spoke saltati: `not_assessed`

`scoring.py::aggregate_selected()` è la stessa logica di soglia di
`narrow_task_decomposition/scoring.py`, con un'aggiunta. Se una pipeline
salta uno spoke *per scelta*, quel giudizio non è "neutro": è **non
fatto**, e la decisione lo dichiara in `not_assessed`.

Esempio reale: Elena Rossi → `skills_seniority` → `interview`, con
`not_assessed: ['red_flags']`. E regola esplicita: **`strong_match`
richiede che il rischio sia stato verificato**. Senza `red_flags` il
massimo è `interview`. Risparmiare una verifica è lecito; far finta di
averla fatta no.

---

## 7. Testabilità offline

`test_pipelines.py` (18 verifiche, zero dipendenze, nessuna chiamata a
Claude) usa **spoke finti** che contano le chiamate. Verifica: enum del
selector = catalogo, fallback, numero di chiamate di ogni pipeline,
arresto anticipato, escalation, `not_assessed`, `strong_match` negato
senza rischio verificato.

Funziona perché catalogo, esecutore e aggregazione sono codice puro e lo
spoke è un'astrazione (`candidate -> dict`). Solo il selector e gli
spoke veri toccano Claude.

---

## 8. Confronto SDK vs API grezza

Il codice applicativo è identico: `pipelines.py` e `scoring.py` sono
**importati**, non duplicati (stessa logica di `scoring.py` in
`narrow_task_decomposition/`: qui una copia divergente cambierebbe in
silenzio *quale pipeline esiste*). Cambia solo il modo di chiamare Claude.

| Aspetto | `dynamic_selection.py` (SDK) | `dynamic_selection_raw_api.py` (API grezza) |
|---|---|---|
| Chi scrive il ciclo agentico | Il motore (`query()`) — ma qui non c'è ciclo: ogni chiamata è un singolo output strutturato | Nessun ciclo: una `client.messages.create()` per chiamata |
| Output strutturato (selector e spoke) | `output_format={"type": "json_schema", ...}` | Tool forzato con `tool_choice`; `SELECTOR_SCHEMA` diventa `input_schema` |
| Visibilità di `stop_reason` | Su ogni `AssistantMessage`, ma irrilevante; si legge `ResultMessage.structured_output` | Diretta, ma irrilevante: non c'è un turno successivo |
| Messaggi `tool_use`/`tool_result` | Costruiti dal motore (meccanismo `StructuredOutput`) | Si legge `block.input`; nessun `tool_result` viene rimandato |
| Parallelismo (stage con più spoke) | `asyncio.gather` su sessioni `query()` | `asyncio.gather` su `create()`, serve `AsyncAnthropic`; `functools.partial` lega `client` agli spoke |
| Autenticazione | Sessione CLI ereditata | `ANTHROPIC_API_KEY` esplicita |
| Cosa dà l'SDK e manca nel raw | System prompt agentico, sessione CLI, `StructuredOutput` automatico | Niente di tutto ciò: lo schema va incapsulato a mano in un tool |

---

## 9. Risultati reali (esecuzione SDK)

`dynamic_selection.py` eseguito dal vivo (`claude-haiku-4-5`, sessione
CLI), 20/10/2026:

| Candidato | Pipeline scelta | Chiamate | Decisione | Non verificato |
|---|---|---|---|---|
| Elena Rossi | `skills_seniority` | 3 (1+2) | `interview` | red flag |
| Marco Bianchi | `skills_triage` | 2 (1+1) | `reject` | seniority, red flag |
| Giulia Conti | `skills_seniority` | 3 (1+2) | `interview` | red flag |
| Luca Ferri | `risk_first` | 2 (1+1) | `reject` (red flag gravi) | skill, seniority |

Totale **10 chiamate, circa $0.32**. Contro: `full_screening` fisso =
12 chiamate; `optimal.py` = 10 chiamate, $0.28 (esecuzione del 10/09, un run diverso: il confronto è indicativo, non controllato). **Lettura
onesta**: qui la selezione non è più economica di `optimal.py` — stesso
numero di chiamate, costo leggermente superiore (il selector legge tutto
il curriculum e ha un prompt lungo). Il vantaggio non è la spesa su 4
candidati: è l'**adattività** — Luca viene scartato senza mai lanciare
lo scanner, cosa che `optimal.py` (sempre skill per prime) non fa — e
cresce con più pipeline e più eterogeneità dell'input.

Tre osservazioni vere dal log:

1. **Le scelte sono state sensate e motivate**: Marco → triage ("tre
   skill su quattro assenti e dichiarate"), Luca → `risk_first` (tre
   segnali di rischio citati uno per uno), i due profili lineari →
   `skills_seniority`.
2. **Giulia Conti è cambiata rispetto a `optimal.py`** (`reject` → `interview`).
   La causa verificata nel log: `keyword_scanner` ha risposto `Python`
   *mancante* per un curriculum che lo elenca esplicitamente, quindi
   3/4. Un glitch di uno spoke, non un effetto della selezione; ma
   mostra che l'esito dipende da giudizi non deterministici anche
   quando il percorso è giusto. Non indaghiamo oltre qui.
3. **Il costo del risparmio è la copertura**: Elena e Giulia sono
   `interview` senza che il rischio sia stato valutato. La selezione
   scommette che un profilo lineare non nasconda red flag; la scommessa
   è dichiarata (`not_assessed`), non nascosta.

**Non verificato dal vivo**: la versione raw (nessuna `ANTHROPIC_API_KEY`
in questo ambiente, stesso limite degli altri task). Il collegamento è
stato provato con un client finto, che prova il cablaggio, non il
comportamento del modello. L'escalation è provata solo offline.

---

## 10. Elementi tecnici del codice

| Elemento | Cos'è |
|---|---|
| `PIPELINES` (dict di liste di stage) | Il catalogo come dato: uno stage è una lista di spoke paralleli |
| `asyncio.gather(*(spokes[s](candidate) for s in stage))` | Lancia gli spoke di uno stage in parallelo; `zip` riassocia gli output ai nomi |
| `Spoke = Callable[[dict], Awaitable[dict]]` | Alias di tipo: uno spoke è una coroutine `candidate -> dict`. È ciò che permette spoke finti nei test |
| `enum` generato da `list(PIPELINES)` | L'enum dello schema è derivato dal catalogo: non può disallinearsi |
| `functools.partial(fn, client)` | Lega il primo argomento di una funzione; qui adatta gli spoke raw alla firma `candidate -> dict` |
| `next((b for b in ... if ...), None)` | Primo elemento che soddisfa la condizione, `None` se assente (selector raw, senza `StopIteration`) |
| `scoring.py` / `pipelines.py` condivisi | Unica eccezione alla duplicazione: logica pura che deve essere identica nelle due versioni |

---

## 11. Mappa concetti → codice

| Concetto | Dove osservarlo |
|---|---|
| Selezione vs routing vs decomposizione (sez. 1) | `dynamic_selection.py::select_and_screen()` vs `narrow_task_decomposition/optimal.py::route_and_screen()` |
| Catalogo come dato (sez. 2) | `pipelines.py::PIPELINES`, `pipeline_catalog_text()` |
| Selector con enum chiuso (sez. 3) | `pipelines.py::SELECTOR_SCHEMA`; `dynamic_selection.py::select_pipeline()` |
| Fallback sul default (sez. 3) | `pipelines.py::resolve_pipeline()` |
| Arresto anticipato (sez. 4) | `pipelines.py::is_terminal()`, ciclo in `run_pipeline()` |
| Escalation (sez. 5) | `pipelines.py::run_pipeline()`, blocco dopo il ciclo |
| `not_assessed` (sez. 6) | `scoring.py::aggregate_selected()` |
| Test offline (sez. 7) | `test_pipelines.py` |
| SDK vs raw (sez. 8) | `select_pipeline()` e spoke nei due script |

---

## Concetto centrale da portarsi a casa

**Dare al modello la scelta tra percorsi che hai già scritto, non la
costruzione del percorso.** La selezione dinamica è adattiva dove serve
(quale pipeline) e deterministica dove conta (catalogo, soglie, arresto,
escalation, aggregazione). Si sceglie la pipeline per risparmiare lavoro;
si dichiara ciò che è stato saltato; e un errore di selezione deve costare
chiamate in più, mai una decisione sbagliata. Se non hai un meccanismo di
escalation, la selezione dinamica è una scommessa; se lo hai, è
un'ottimizzazione.
