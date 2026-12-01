# structured_extraction_pipeline: estrazione strutturata affidabile — Guida ai concetti

Questo task si collega alla guida ufficiale d'esame (`../exam-guide.pdf`):

- **Task Statement 4.3**: output strutturato con schemi JSON (sezioni 1, 8)
- **Task Statement 4.4**: validazione, retry, feedback (sezioni 2, 4)
- **Task Statement 4.2**: esempi few-shot (sezione 3)
- **Task Statement 4.5**: Message Batches API (sezione 5)
- **Task Statement 5.5**: revisione umana e calibrazione della confidenza (sezioni 6-7)

Base nella guida: **scenario 6** ("Structured Data Extraction") e
**Preparation Exercise 3** ("Build a Structured Data Extraction Pipeline").

Doppia implementazione, più una terza versione solo raw:

- `extract.py`: Claude Agent SDK, output strutturato con `output_format`.
- `extract_raw_api.py`: API grezza, output strutturato con un tool il cui
  `input_schema` è lo schema, e `tool_choice` forzato su quel tool.
- `batch_raw_api.py`: Message Batches API, che esiste **solo** nell'API
  grezza.

Tutto ciò che non riguarda il meccanismo dell'output strutturato
(schema, validazione, retry, revisione umana, misure) sta in
`extraction_core.py`, **condiviso e importato**. È un'eccezione motivata
alla convenzione di duplicare, come `scoring.py` in
`narrow_task_decomposition/`: le tre versioni devono validare e misurare
allo stesso modo, altrimenti non sono confrontabili.

## I documenti

Otto documenti in `documents/`, con la risposta attesa in
`ground_truth.json`. Ciascuno esercita un caso della guida:

| Documento | Cosa ha di particolare |
|---|---|
| `inv_001` | fattura in tabella, il caso facile |
| `inv_002` | fattura in **testo narrativo**, data scritta "12 marzo 2026" |
| `inv_003` | le righe sommano 198 €, il totale dichiarato è **208 €**: l'incongruenza è nella fonte |
| `inv_004` | partita IVA "vedi allegato A (non incluso)": **assente** dalla fonte |
| `rcpt_001` | scontrino, data in formato `21/09/2026` |
| `ctr_001` | contratto **senza** clausola di rinnovo |
| `ctr_002` | contratto con rinnovo automatico, nessun totale |
| `cn_001` | **nota di credito**: non è fattura, scontrino o contratto |

---

## 1. Lo schema: enum con "other", campi nullable, totali calcolati

`EXTRACTION_SCHEMA` contiene tre scelte di progetto:

- **Enum con `other` più un campo di dettaglio.** `document_type` può essere
  `invoice`, `receipt`, `contract` o `other`, e `document_type_detail` dice
  che cosa è. Senza `other`, una nota di credito verrebbe forzata in una
  delle tre categorie (sezione 3). Con venti valori, invece, la lista non
  si chiuderebbe mai.
- **Campi nullable per ciò che può mancare.** `vat_number`, `renewal_date` e
  `stated_total` sono `["string", "null"]`. Un campo obbligatorio e non
  nullable costringe il modello a produrre un valore anche quando la fonte
  non lo contiene, cioè a **inventarlo**.
- **`calculated_total` accanto a `stated_total`, più `conflict_detected`.**
  Il modello riporta il totale **dichiarato** e quello **calcolato** dalle
  righe. Se differiscono lo segnala, invece di "correggere" il documento.

Lo schema elimina gli errori di **sintassi**: il JSON è sempre valido, i
tipi sono giusti, i valori dell'enum sono ammessi. Non elimina gli errori
di **significato** (sezione 2).

**Strict mode.** Nell'API la garanzia si attiva con `"strict": true` nella
definizione del tool (accanto a `input_schema`). Con strict mode l'input del
tool rispetta **sempre** lo schema: niente campi obbligatori mancanti, tipi
sbagliati o valori fuori dall'enum. Senza, lo schema è solo un'indicazione
molto forte, e capita ancora un JSON non conforme. Strict mode non controlla
il significato: un totale che non torna, o una data inventata, restano
possibili. Per quelli servono la validazione semantica e il retry (sezioni 2
e 4).

## 1bis. `unclear`, normalizzazione, estrazione forzata e poi arricchimento

*(Task Statement 4.3-S3/S5/S6, sprint del 16/11: teoria, il codice non
cambia.)*

**`other` non è `unclear`.** `other` + `document_type_detail` serve quando
il documento è **chiaramente** di un tipo non previsto (una nota di
credito). Un valore `unclear` serve quando il modello **non riesce a
decidere** fra due categorie previste (il PDF è una fattura o un
preventivo?). Senza `unclear`, l'incertezza viene forzata in una
categoria, spesso con una confidenza alta. Con `unclear`, l'enum stesso
diventa un segnale per la revisione umana (§6).

**Regole di normalizzazione accanto allo schema.** Lo schema dice che
`issue_date` è una stringa; non dice in quale formato arrivano le date nei
documenti (`21/09/2026`, `Sept 21st`, `2026-09-21`). La regola va nel
prompt, vicino allo schema: in `build_prompt` c'è *"Dates in YYYY-MM-DD,
whatever format the document uses"*. Lo stesso per importi (punto
decimale, niente separatori delle migliaia) e valute (codice ISO). Lo
schema garantisce la **forma**; la regola rende **confrontabili** i valori.

**Prima l'estrazione, poi l'arricchimento.** Se una pipeline ha più passi
(estrarre i metadati, poi cercare il fornitore in anagrafica, poi
classificare la spesa), il primo passo si **forza**:
`tool_choice={"type": "tool", "name": "extract_metadata"}`. Così
l'estrazione avviene sempre, e sempre per prima; i passi di arricchimento
arrivano nei **turni successivi**, con `tool_choice` `auto`, quando il
modello ha già i metadati in mano.

## 2. Validazione semantica con Pydantic

`ExtractedDocument` controlla ciò che lo schema non può esprimere:

| Controllo | Esempio di errore |
|---|---|
| Date in `YYYY-MM-DD` | `document_date must be YYYY-MM-DD, got '12 marzo 2026'` |
| `calculated_total` = somma delle righe | `calculated_total is '150.00' but the line_items amounts sum to 145.00` |
| `conflict_detected` coerente con i totali | `conflict_detected is False but stated_total 155.00 and calculated_total 145.00 differ` |
| `other` richiede un dettaglio | `document_type is 'other' but document_type_detail is empty` |
| Importi come stringhe decimali | `amount must be a decimal string like '12.50'` |

I messaggi d'errore sono scritti per essere **letti dal modello**, perché
diventano il feedback del retry (sezione 4).

## 3. Esempi few-shot sui casi ambigui

`FEW_SHOT` contiene tre esempi scelti apposta **diversi** dai documenti
veri:

- una fattura in testo narrativo **senza** partita IVA, con `null`;
- un preventivo, che finisce in `other` con dettaglio "quote";
- totali in disaccordo, con `conflict_detected` a true.

Mostrano il **giudizio** atteso nei casi ambigui, non la forma dell'output,
che è già garantita dallo schema.

**Risultato reale**, stessi 8 documenti, con e senza esempi:

| | Con few-shot | Senza few-shot |
|---|---|---|
| Accuratezza complessiva | **48/48** | 47/48 (98%) |
| `cn_001.document_type` | `other` ("credit note") | **`invoice`**, confidenza 0.85 |
| `cn_001` va in revisione umana? | sì (tipo inatteso) | **no**, approvata in automatico |

Senza esempi, la nota di credito viene forzata nella categoria più vicina,
**con una confidenza sopra la soglia**. È l'errore peggiore possibile,
perché non attiva nessun controllo automatico (sezione 7). Con l'esempio B
("QUOTE ... -> other") il modello ha generalizzato a un tipo di documento
che l'esempio non nominava.

**Strutture diverse, stesso campo.** Gli esempi vanno scelti anche sulla
**forma** dei documenti, non solo sul contenuto: una fattura in tabella e una
in prosa, un report con citazioni inline e uno con la bibliografia in fondo.
Se tutti gli esempi hanno la stessa struttura, sui documenti con struttura
diversa il modello tende a lasciare **vuoti o null** campi obbligatori che
il dato invece contiene, solo in un'altra posizione.

Un esempio di come si scrivono (non è nel codice del task: è lo schema da
riconoscere all'esame). Due esempi sullo **stesso campo**, con forme
diverse, e per ciascuno una riga che dice **dove** si trova il dato:

```text
ESEMPIO 1 (citazioni inline)
Testo: "... come mostrato da Rossi (2020) e da Bianchi et al. (2021) ..."
Ragionamento: le fonti sono nel corpo del testo, fra parentesi.
references: ["Rossi 2020", "Bianchi et al. 2021"]

ESEMPIO 2 (bibliografia numerata in fondo)
Testo: "... come mostrato in [1] e [2] ... BIBLIOGRAFIA 1. Rossi, M. (2020) ..."
Ragionamento: nel corpo ci sono solo numeri; le fonti vere sono nella
sezione finale, e vanno lette da lì.
references: ["Rossi 2020", "Bianchi et al. 2021"]
```

La guida cita anche una seconda coppia di forme *(4.2-S4)*: **sezione di
metodo dedicata** contro **dettagli sparsi nel testo**. In uno studio il
campione e il periodo stanno in "Metodologia"; in un articolo divulgativo
gli stessi dati sono in una frase del terzo paragrafo ("abbiamo intervistato
1.200 famiglie fra marzo e maggio"). Se gli esempi mostrano solo la prima
forma, sulla seconda il campo `sample_size` torna `null`. Il rimedio è lo
stesso: un esempio per forma, con la riga che dice dove si trova il dato.

**Misure informali (4.2-K4).** Nei documenti scritti da persone le quantità
compaiono anche in forma informale ("un paio di etti", "mezza tazza", "quasi
due metri"). Senza esempi il modello tende a **inventare** un numero preciso
("200 g"). Un paio di esempi mostrano la regola: si riporta il valore
originale in un campo testuale, e si normalizza solo quando la conversione è
univoca; altrimenti il campo numerico resta `null`.

Lo stesso vale per i **campi obbligatori che tornano vuoti**: se il totale
di una fattura a volte è in tabella, a volte in una riga in prosa ("per un
importo complessivo di ...") e a volte nel piè di pagina, servono esempi
di tutte e tre le forme. Il segnale da riconoscere: i null si concentrano
su un **formato** di documento, non su un campo a caso. Un'istruzione
generica ("cerca bene in tutto il documento") aiuta poco; lo schema con il
campo obbligatorio impedisce il null, ma allora il modello rischia di
**inventare** il valore. L'esempio mostra dove guardare, e la regola
"null solo se il dato non c'è davvero" resta valida.

Gli altri casi difficili sono andati bene **anche senza** esempi: la
partita IVA assente è `null`, il contratto senza rinnovo ha `null`, e
l'incongruenza di `inv_003` è segnalata. Lo schema nullable e le istruzioni
("never infer or invent a value") bastavano già per quelli.

## 4. Ciclo di validazione e retry

`extract_with_retry()`:

1. estrae;
2. valida con Pydantic;
3. se la validazione fallisce, rilancia con **tre** cose: il documento
   originale, l'estrazione fallita e gli errori specifici
   (`build_retry_prompt`);
4. al massimo `MAX_RETRIES = 2` volte, poi rinuncia e manda il documento
   in revisione umana.

Il retry funziona per gli errori di **formato** e di **struttura**: una data
scritta male, righe finite nel campo sbagliato, un totale calcolato male.
**Non** funziona quando l'informazione **non c'è**: la partita IVA
"nell'allegato non incluso" non comparirà a nessun tentativo. Per questo lo
schema la ammette `null`, e `null` non è un errore di validazione. Allo
stesso modo, un totale sbagliato **nella fonte** (`inv_003`) non si
"corregge" ritentando: si segnala con `conflict_detected`.

**Onestamente:** nelle esecuzioni reali la validazione non è mai fallita, e
tutti gli 8 documenti sono passati al primo tentativo, in entrambe le
varianti. Il ciclo di retry è verificato offline
(`test_retry_sends_the_specific_error_and_succeeds`,
`test_retry_gives_up_after_max_retries`) e nella simulazione del batch, dove
un'estrazione con la data `21/09/2026` viene recuperata con il prompt di
retry.

Nota per l'esame: in una pipeline di review (non di estrazione) la guida
suggerisce un campo `detected_pattern` nei finding. Quando gli sviluppatori
scartano un finding, si può analizzare quali costrutti generano più falsi
positivi. È spiegato con un esempio in `ci_code_review/CONCETTI.md` §7bis.

## 5. Message Batches API

Cosa sapere per l'esame:

- **50% di costo** in meno rispetto alle chiamate sincrone;
- elaborazione **fino a 24 ore**, **senza SLA di latenza**: adatta a lavori
  non bloccanti (report notturni, audit settimanali), inadatta a ciò che
  qualcuno sta aspettando (un controllo pre-merge);
- **nessun tool calling multi-turno**: ogni richiesta è una chiamata
  singola, e il modello non può chiamare un tool, ricevere il risultato e
  continuare. Il tool forzato per l'output strutturato va bene, perché non
  deve essere eseguito;
- **`custom_id`** per correlare richieste e risultati: l'ordine dei
  risultati non è garantito.

Due precisioni dalla documentazione attuale (04/11/2026), che non cambiano
le risposte d'esame: i risultati restano scaricabili per **29 giorni**
dalla creazione del batch; e una richiesta può contenere tool (anche il
tool use in generale è ammesso), ma i tool **client** non vengono eseguiti
a metà richiesta, perché nessuno è lì a eseguirli e rimandare il
`tool_result`. È lo stesso motivo del "niente multi-turno".

`batch_raw_api.py` percorre il ciclo di vita completo:

1. una richiesta per documento, `custom_id` = id del documento;
2. invio, poi polling finché `processing_status` è `"ended"`;
3. risultati correlati per `custom_id` e validati con lo stesso Pydantic;
4. **nuovo invio dei soli falliti**, ciascuno con la modifica adatta:
   chunking per il documento troppo lungo (`inv_002__chunk1`,
   `inv_002__chunk2`), prompt di retry con l'errore per l'estrazione non
   valida (`rcpt_001`).

**Frequenza d'invio e SLA.** Con uno SLA di 30 ore e batch che possono
durare 24 ore, un documento arrivato subito dopo un invio aspetta
l'intervallo intero, poi fino a 24 ore. In teoria l'intervallo massimo è
30 − 24 = 6 ore, ma senza nessun margine: basta un ritardo nella
preparazione o nell'invio del batch per sforare lo SLA. La guida (4.5-S2)
usa **finestre di 4 ore** per garantire lo SLA di 30 ore: all'esame, fra 4 e
6 ore, la risposta è **4** (`max_submission_interval_hours`).

**Sincrono o batch: chi sta aspettando?** Lo stesso team può avere due
lavori diversi: il controllo **pre-merge** (uno sviluppatore aspetta il
risultato per fare merge) va con l'API sincrona, anche se costa il doppio;
il report **notturno** sul debito tecnico va in batch. Spostare entrambi
in batch "per risparmiare" rompe il primo; tenere entrambi sincroni spreca
il 50% sul secondo (sample question 11).

**Prima del batch, un campione.** Conviene raffinare il prompt su un
campione di documenti con chiamate sincrone prima di lanciare migliaia di
richieste: ogni errore del prompt, in batch, costa un giro di reinvio.

Nota: senza `ANTHROPIC_API_KEY` nell'ambiente, il batch è stato eseguito
solo con `--simulate`, un client finto che imita l'API (due polling "in
corso", poi i risultati, con due guasti programmati). Il codice percorso è
lo stesso della versione vera.

## 6. Instradamento alla revisione umana

`review_reasons()` manda un'estrazione a un revisore se:

- la validazione è fallita anche dopo i retry;
- la fonte è incoerente (`conflict_detected`);
- il documento è di un tipo inatteso (`other`);
- almeno un campo ha confidenza sotto `CONFIDENCE_THRESHOLD = 0.8`.

Dalle esecuzioni reali con few-shot: `inv_003` (totali in disaccordo) e
`cn_001` (nota di credito) vanno in revisione, gli altri 6 sono approvati in
automatico. La capacità dei revisori è limitata: la si concentra dove il
sistema sa di non essere affidabile.

## 7. Misurare davvero: segmenti, campionamento, calibrazione

**Una media complessiva può nascondere un segmento debole.** Il 98% della
variante senza few-shot sembra ottimo. Per tipo di documento, però, la
categoria `other` è a 5/6: l'unico documento di quel tipo è classificato
male. Prima di ridurre la revisione umana si guarda l'accuratezza **per
tipo di documento e per campo** (`accuracy_by`), non la media.

**Campionamento stratificato delle estrazioni ad alta confidenza.** Le
estrazioni approvate in automatico non le rivede nessuno: senza un
campione, i loro errori non vengono mai misurati. `stratified_sample()`
prende un campione casuale **per tipo di documento** fra quelle approvate.
Nella variante senza few-shot il campione include `cn_001`: è l'unico modo
in cui quella nota di credito, classificata male con confidenza 0.85,
arriverebbe sotto gli occhi di un umano.

**Calibrazione della soglia su un set etichettato.** La confidenza
dichiarata dal modello non ha un significato assoluto. `calibrate_threshold()`
cerca la soglia più bassa che, **su dati etichettati**, mantiene la
precisione richiesta fra i valori sopra soglia. Due limiti, visti dal vivo:

- con 8 documenti il set è troppo piccolo per una calibrazione seria.
  Senza few-shot la soglia calcolata (0.85) lascia passare proprio l'errore
  di `cn_001`, perché un errore su 40 valori non abbassa la precisione sotto
  il 95%;
- in un sistema vero si calibra **per campo** e su centinaia di esempi.

---

## 8. SDK contro API grezza: due modi di ottenere output strutturato

| | `extract.py` (SDK) | `extract_raw_api.py` (API grezza) |
|---|---|---|
| Meccanismo | `output_format={"type": "json_schema", "schema": ...}` | tool con `input_schema` = schema, più `tool_choice` forzato |
| Dove si legge il risultato | `ResultMessage.structured_output` | `block.input` del blocco `tool_use` |
| Turni | nei log l'SDK usa un tool interno (`StructuredOutput`, comportamento osservato, non documentato) che può richiedere 2 turni: `max_turns=4` | una sola chiamata |
| Parallelismo | `asyncio.gather` su sessioni `query()` indipendenti | `asyncio.gather` con `AsyncAnthropic` (il client sincrono serializzerebbe le chiamate) |
| Costo riportato | `total_cost_usd` | solo token in input e output |
| Batch | non disponibile | `batch_raw_api.py` |
| Autenticazione | sessione della CLI | `ANTHROPIC_API_KEY` |

Le tre opzioni di `tool_choice` nell'API grezza:

- `"auto"`: il modello può rispondere a parole;
- `"any"`: deve chiamare **un** tool fra quelli dati. Serve quando ci sono
  più schemi possibili (fattura, contratto...) e il tipo di documento non è
  noto;
- `{"type": "tool", "name": ...}`: deve chiamare **quel** tool. È il caso di
  questo task, con un solo schema.

> **Guida d'esame vs documentazione attuale (04/11/2026).** La guida
> (4.3-K2, 2.3-S4/S5) insegna `"any"` e il tool forzato, ed è **la risposta
> da dare all'esame**: lì non c'è nessun dubbio. Solo come nota pratica, letta
> nella documentazione e **non verificata** in questo repository: sui
> modelli più recenti (Opus 5.5, Sonnet 5.5, Fable 5.1) `"any"` e il tool
> forzato risultano non supportati, e con l'extended thinking manuale sono
> rifiutati. Lì l'alternativa è l'output strutturato nativo
> (`output_config={"format": ...}`, ormai GA: il vecchio parametro
> `output_format` dell'API è deprecato, mentre nell'Agent SDK l'opzione
> si chiama ancora `output_format`) oppure `"auto"` con un tool in strict
> mode. I modelli usati in questo repository (Haiku 4.5, Sonnet 5) non
> hanno questo limite.

La versione raw non è stata eseguita contro l'API vera, perché nello spazio
di lavoro manca `ANTHROPIC_API_KEY`. È verificata offline in
`test_raw_versions.py` con un client finto.

## 9. Elementi tecnici del codice

- **Pydantic `BaseModel`**: `@field_validator` controlla un campo alla
  volta, `@model_validator(mode="after")` controlla più campi insieme
  (totali, conflitto). `ValidationError.errors()` dà la lista degli errori
  con il campo interessato.
- **`Literal[...]`**: il tipo di `document_type` accetta solo quei valori,
  come l'enum dello schema.
- **`Decimal`**: somme e confronti degli importi senza errori di
  arrotondamento.
- **Funzione asincrona passata come parametro** (`ExtractFn`):
  `extract_with_retry` non sa se sotto c'è l'SDK, l'API grezza o un finto
  estrattore nei test.
- **`types.SimpleNamespace`**: oggetti con attributi arbitrari, usati per
  imitare le risposte dell'API nella simulazione e nei test.
- **Generatore (`yield`)** in `SimulatedBatches.results`: come la versione
  vera, i risultati arrivano uno alla volta.
- **`random.Random(seed)`**: il campione stratificato è riproducibile.

## 10. Mappa concetti → codice

| Concetto | Dove osservarlo |
|---|---|
| Enum con `other`, campi nullable, totale calcolato | `extraction_core.py::EXTRACTION_SCHEMA` |
| Validazione semantica | `extraction_core.py::ExtractedDocument` |
| Few-shot sui casi ambigui | `extraction_core.py::FEW_SHOT`, `build_prompt`; `extract.py --no-few-shot` |
| Retry con feedback specifico | `extraction_core.py::extract_with_retry`, `build_retry_prompt` |
| Output strutturato nell'SDK | `extract.py::OPTIONS`, `extract` |
| Output strutturato con tool forzato | `extract_raw_api.py::EXTRACT_TOOL`, `make_extract` |
| Batch: `custom_id`, polling, nuovo invio mirato | `batch_raw_api.py::request_for`, `submit_and_wait`, `collect`, `resubmission_requests` |
| Frequenza d'invio e SLA | `batch_raw_api.py::max_submission_interval_hours` |
| Revisione umana | `extraction_core.py::review_reasons` |
| Accuratezza per segmento, campione stratificato, calibrazione | `extraction_core.py::accuracy_by`, `stratified_sample`, `calibrate_threshold` |
| Test offline | `test_extraction_core.py` (13), `test_raw_versions.py` (5) |
| `unclear` vs `other`, normalizzazione dei formati, estrazione forzata poi arricchimento | teoria, §1bis; regola delle date in `extraction_core.py::build_prompt` |
| Sincrono per il pre-merge, batch per il notturno | teoria, §5 |
| Few-shot su strutture documentali diverse, contro i null sui campi obbligatori | teoria, §3 (esempio inline vs bibliografia) |

## Concetto centrale da portarsi a casa

Un'estrazione affidabile si costruisce a strati, e ciascuno fa una cosa
sola:

1. **lo schema** garantisce la forma (e con `null` e `other` dà al modello
   un'uscita onesta invece di costringerlo a inventare);
2. **la validazione** controlla il significato, e il retry corregge solo ciò
   che si può correggere;
3. **gli esempi** insegnano il giudizio sui casi ambigui;
4. **la revisione umana** riceve ciò di cui il sistema non è sicuro;
5. **la misura per segmento, con un campione** anche di ciò di cui il
   sistema È sicuro, dice se tutto questo funziona davvero.

L'errore più pericoloso non è quello che il sistema segnala, ma quello che
fa con sicurezza: nella prova senza few-shot, una nota di credito
classificata come fattura con confidenza 0.85.
