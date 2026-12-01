# ci_code_review: Claude Code nella pipeline CI — Guida ai concetti

Questo task si collega alla guida ufficiale d'esame (`../exam-guide.pdf`):

- **Task Statement 3.6**: integrare Claude Code in CI/CD (sezioni 1-3, 5, 8, 10)
- **Task Statement 4.1**: criteri espliciti per ridurre i falsi positivi (sezione 7)
- **Task Statement 4.6**: architetture di review multi-pass e multi-istanza (sezioni 4, 9)

Base nella guida: **scenario 5** ("Claude Code for Continuous
Integration") e la **sample question 12** (review di una PR su 14 file del
modulo di stock tracking, con risultati incoerenti).

**Niente gemello `_raw_api`.** L'oggetto del task è Claude Code usato come
comando in una pipeline: i flag della CLI (`-p`, `--output-format`,
`--json-schema`) e `CLAUDE.md` come contesto del progetto non esistono
nell'API grezza. L'**architettura** della review (passate per file,
passata d'integrazione, rerun con i finding precedenti) è invece scritta in
Python ordinario, e con l'API grezza si costruirebbe allo stesso modo.

## Cosa c'è nella cartella

| File | Ruolo |
|---|---|
| `sample_pr/` | La PR d'esempio: 4 file del modulo `stock/` con problemi piantati apposta, più il `CLAUDE.md` con i criteri di review |
| `review_pr.py` | Tre esperimenti: baseline, multi-pass, rerun dopo un nuovo commit |
| `scoring.py` | Misura deterministica: problemi trovati, mancati, falsi positivi |
| `test_scoring.py` | 5 test offline della misura |
| `ci_workflow_example.yml` | Come si monta tutto in GitHub Actions (non attivo) |

I problemi piantati in `sample_pr/stock/`:

| Id | File | Tipo | Severità attesa |
|---|---|---|---|
| `sql-injection` | `inventory.py` | SKU concatenato nella query | critical |
| `swapped-args` | `reservations.py` → `inventory.py` | `reserve(conn, qty, sku)` contro la firma `reserve(conn, sku, qty)`: visibile solo guardando **due file** | major |
| `float-money` | `pricing.py` | prezzo calcolato con `float` | major |
| `misleading-comment` | `pricing.py` | il commento dice 10%, il codice applica il 15% | minor |
| (trappola) | `report.py` | solo stile: nomi brevi, riga lunga, `print` | da **non** segnalare |

---

## 1. `-p`: Claude Code non interattivo

Lanciato senza flag, `claude` apre una sessione interattiva e aspetta
input. In una pipeline il job resta appeso. Con **`-p`** (o `--print`)
esegue il prompt, stampa il risultato su stdout ed esce.

È il flag documentato. `CLAUDE_HEADLESS=true`, `--batch` o `< /dev/null`
sono distrattori ricorrenti: i primi due non esistono, il terzo è un
aggiramento che non risolve il problema (sample question 10).

## 2. Output strutturato in CI: `--output-format json` + `--json-schema`

La pipeline deve trasformare i finding in commenti inline, e quindi le
serve un formato leggibile dalla macchina, non prosa.

- **`--output-format json`** fa stampare un oggetto JSON finale con esito,
  costo, turni e risultato.
- **`--json-schema`** fa validare il risultato contro uno schema: il JSON
  sta nel campo **`structured_output`**, già parsato.

```bash
claude -p "..." --output-format json --json-schema "$(cat schema.json)"
# -> {"type": "result", "subtype": "success", "num_turns": 2,
#     "structured_output": {"findings": [...]}, "total_cost_usd": 0.02, ...}
```

Nota verificata: anche per una richiesta banale `num_turns` vale **2**.
L'output strutturato passa da un tool interno, lo stesso comportamento già
visto con `output_format` dell'Agent SDK in
`multi_agent_orchestration_parallel/`.

Lo schema di `review_pr.py` (`FINDINGS_SCHEMA`) ha `category` e `severity`
come **enum**: la pipeline non riceve mai una severità inventata come
"medium-high".

## 3. `CLAUDE.md` come contesto della CI

I criteri di review stanno in `sample_pr/CLAUDE.md`, non nel prompt. Quando
la pipeline lancia `claude -p` nella cartella del repository, Claude Code
li legge come fa in una sessione interattiva. Il prompt resta corto, e i
criteri sono versionati insieme al codice che descrivono.

`--setting-sources project` rende esplicito che la configurazione arriva
**solo** dal repository. In CI non c'è una home con preferenze personali,
e in locale questo flag evita che il `~/.claude/CLAUDE.md` di chi prova lo
script cambi il risultato.

Lo stesso meccanismo vale per la **generazione di test** (sezione 10): gli
standard di test e le fixture disponibili si documentano in CLAUDE.md.

## 4. Multi-pass: passate per file più una passata d'integrazione

Nella sample question 12, una review in una sola passata su 14 file dà
risultati incoerenti: feedback dettagliato su alcuni file, superficiale su
altri, bug evidenti mancati, lo stesso pattern segnalato in un file e
approvato in un altro. La causa è la **diluizione dell'attenzione**. Una
finestra di contesto più grande non la risolve, perché il problema non è lo
spazio.

La soluzione è dividere la review:

1. **Passate locali, una per file** (`LOCAL_PASS_PROMPT`): ogni istanza
   guarda un solo file e cerca solo problemi locali. In `review_pr.py`
   girano **in parallelo** con `asyncio.gather`.
2. **Una passata d'integrazione** (`INTEGRATION_PASS_PROMPT`): riceve
   l'elenco dei finding locali (per non ripeterli) e guarda **solo** i
   flussi fra file, cioè chiamate, ordine degli argomenti, valori di
   ritorno. È lì che si trova `swapped-args`.

**Risultati reali** (haiku, stessa PR):

| Esecuzione | Trovati (su 4) | Falsi positivi | Costo | Durata |
|---|---|---|---|---|
| Baseline, run 1 | 3 (manca `float-money`) | 1 | $0.050 | 18 s |
| Baseline, run 2 | 3 (manca `float-money`) | 0 | ~$0.05 | ~18 s |
| Baseline, run 3 | 4 | 0 | ~$0.05 | ~18 s |
| Multi-pass, run 1 | **4** | **0** | $0.232 | 61 s |
| Multi-pass, run 2 | **4** | **0** | $0.131 | 48 s |

Come leggere questi numeri, onestamente:

- Su una PR di **4 file corti** la diluizione dell'attenzione è minima: la
  baseline trova anche il bug fra file. Il guadagno del multi-pass qui è di
  **stabilità** (4 su 4 in ogni esecuzione, contro 3, 3, 4) e di
  **precisione** (nessun falso positivo), non di capacità.
- Parte di quel guadagno viene dai **criteri espliciti** (sezione 7), non
  solo dall'architettura: la baseline, senza criteri, segnala come
  "fuorviante" una frase di stampa in `report.py`.
- Il multi-pass costa **3-5 volte** di più ed è più lento, perché fa cinque
  chiamate invece di una. Su 14 file, il caso della guida, il rapporto si
  inverte: la passata unica comincia a mancare problemi, e le passate per
  file restano ciascuna piccola.

I distrattori della sample question 12 (14 file, feedback incoerente e
contraddittorio):
- **un modello con una finestra più ampia**: la finestra non è il limite,
  lo è la qualità dell'attenzione su molti file;
- **imporre PR da 3-4 file**: sposta il peso sugli sviluppatori senza
  migliorare il sistema;
- **tre passate sull'intera PR, segnalando solo ciò che compare in almeno
  due**: il consenso **sopprime** proprio i bug che si colgono solo a
  volte, cioè quelli che la passata unica manca.

La causa è la diluizione dell'attenzione, e il rimedio è ridurre ciò che
ogni passata deve guardare.

Anche con criteri espliciti la classificazione non è perfetta: nel run 1 il
multi-pass ha segnato il commento fuorviante come `major`, mentre i criteri
lo indicano come `minor`. Gli esempi per livello **riducono** l'incoerenza,
non la eliminano.

## 5. Rerun dopo un nuovo commit: solo problemi nuovi o ancora aperti

A ogni push la pipeline riparte. Se ripubblica gli stessi commenti, gli
sviluppatori finiscono per silenziare il bot. Il rimedio della guida: i
finding già pubblicati entrano nel **contesto** del rerun, e Claude riporta
solo ciò che è nuovo o ancora non risolto.

In `review_pr.py`:

- ogni finding precedente riceve un id (`F1`, `F2`, ...) e viene passato
  nel prompt (`prior_instruction()`);
- lo schema ha un campo **`prior_id`**: un problema ancora presente torna
  con il suo id, un problema nuovo con `null`;
- il codice pubblica **solo** i finding con `prior_id: null`, e considera
  risolti gli id che non tornano.

**Risultato reale.** Il commit 2 corregge il `float` e introduce un path
costruito con input esterno in `report.py`:

- ancora aperti, **non ripubblicati**: `F1` (SQL), `F4` (commento), `F5`
  (argomenti invertiti);
- risolti: `F2` e `F3`, entrambi sul `float`;
- **un solo commento nuovo pubblicato**: path traversal in `report.py`,
  severità `critical`.

Perché non deduplicare in codice confrontando il testo dei commenti?
Perché il testo generato cambia da un'esecuzione all'altra, e perché il
confronto testuale non sa se un problema è stato **risolto**.

## 6. Misurare una review in modo deterministico

`scoring.py` confronta i finding con i problemi piantati: file giusto più
un pattern nel messaggio. È codice, non un altro prompt, per lo stesso
motivo di `narrow_task_decomposition/scoring.py`: se anche il giudice fosse
un modello, una differenza fra due architetture potrebbe dipendere dal
giudice e non dall'architettura. I test in `test_scoring.py` fissano la
semantica: un messaggio giusto sul file sbagliato è un falso positivo.

## 7. Criteri espliciti contro i falsi positivi

La baseline usa l'istruzione tipica: *"be conservative and only report
high-confidence findings"*. La guida la cita come esempio di ciò che **non**
migliora la precisione. Il modello non sa cosa sia "alta confidenza" per
questo team.

`sample_pr/CLAUDE.md` definisce invece **categorie**:

- cosa segnalare: security, correctness, money, misleading-comment, ognuna
  con una definizione operativa. Ad esempio, un commento si segnala solo se
  dichiara un comportamento **diverso** da quello del codice, non se è solo
  generico;
- cosa **non** segnalare: stile, nomi, lunghezza delle righe, `print`
  (convenzione locale del servizio);
- **esempi concreti per ogni livello di severità**. Sono scelti apposta
  diversi dal codice della PR: mostrano il **tipo** di problema, e non
  suggeriscono la risposta.

Nel mondo reale si aggiunge una leva di gestione: se una categoria ha molti
falsi positivi, la si **disattiva temporaneamente** mentre se ne riscrive il
criterio. Una categoria rumorosa fa perdere fiducia anche in quelle
accurate. Per accorgersene la precisione va misurata **per categoria**: un
85% complessivo può nascondere una categoria al 30% che gli sviluppatori
hanno smesso di leggere.

## 7bis. Few-shot per il formato e per i falsi positivi; `detected_pattern`

*(Task Statement 4.2-S2/S3 e 4.4-K3/S3, sprint del 16/11: teoria, il codice
del task non cambia.)*

**Few-shot per il formato.** Qui il formato è garantito da `--json-schema`.
Senza schema (un commento in Markdown, un report per persone), il modo più
efficace per avere finding sempre nella stessa forma non è descriverla, ma
**mostrarla** con 2-3 esempi completi:

```text
src/refunds.py:42 · correctness · alta
Problema: l'importo è convertito con float(), arrotondamenti sui centesimi.
Correzione: Decimal(str(amount)).quantize(Decimal("0.01"))
```

Ogni esempio ha posizione, categoria, severità, problema e correzione;
il modello copia la struttura molto più fedelmente di quanto segua una
frase come "includi sempre la posizione".

**Few-shot per distinguere l'accettabile dal problema.** I criteri della §7
dicono cosa non segnalare; gli esempi **a coppie** lo mostrano sui casi
che il modello sbaglia:

| Accettabile (non segnalare) | Problema (segnalare) |
|---|---|
| `except KeyError: return None` in un lookup opzionale, documentato | `except Exception: pass` attorno a un addebito |
| `print()` in uno script CLI del servizio | `print(card_number)` in un handler |

Ogni coppia dice **perché**: è il ragionamento, non l'elenco, che il
modello generalizza ai casi nuovi. È lo strumento giusto quando i falsi
positivi si concentrano su un pattern riconoscibile.

**`detected_pattern`: misurare i falsi positivi.** Se ogni finding porta
anche il **costrutto** che l'ha generato (`"detected_pattern":
"bare_except"`, `"float_money"`), quando gli sviluppatori **scartano** un
finding si può contare **quale pattern** produce più scarti. Con un dato
come "`bare_except` scartato 31 volte su 40" si sa quale criterio
riscrivere (o quale categoria disattivare, §7), invece di abbassare la
severità di tutto. È un campo in più nello schema, e non costa nulla alla
review.

## 8. Come si monta in una pipeline

`ci_workflow_example.yml` mostra il flusso completo in GitHub Actions:

1. `claude -p` con `--output-format json --json-schema`, e
   `ANTHROPIC_API_KEY` come segreto della pipeline;
2. i commenti già presenti sulla PR vengono scaricati e passati come
   contesto;
3. `jq` legge `structured_output.findings` e pubblica un commento inline
   per ogni finding con `prior_id == null`.

## 9. Self-review o istanza indipendente (teoria)

Una sessione che ha **generato** del codice conserva il proprio
ragionamento, ed è poco portata a metterlo in discussione. Chiederle "ora
rivedi il tuo codice" produce approvazioni facili. Anche l'extended
thinking nella stessa sessione non cambia il quadro.

La guida indica un'**istanza indipendente**, senza il contesto di
generazione, come più efficace. È ciò che fa `review_pr.py` per
costruzione: ogni `claude -p` è una sessione nuova (`--no-session-persistence`),
che vede solo il codice e i criteri.

**La passata di verifica con la confidenza per finding (4.6-S3).** Dopo le
passate di review se ne può fare una di verifica, in cui il modello
dichiara per ogni finding una confidenza. Serve a **instradare**: i finding
ad alta confidenza vanno direttamente nel commento della PR, quelli incerti
a una persona. Non contraddice quanto detto in §7, perché conta *come* si
usa la confidenza:

| Uso della confidenza dichiarata | Va bene? | Perché |
|---|---|---|
| Instradare i finding fra pubblicazione diretta e revisione umana, con una soglia **calibrata** su un set etichettato | **sì** | è ciò che chiede la guida (4.6-S3, 5.5-S3); la calibrazione dice quanto vale davvero "0,8" |
| "Segnala solo i finding ad alta confidenza" **al posto** dei criteri per categoria | no | il modello non sa che cosa sia rilevante per il team: servono criteri espliciti (4.1) |
| Soglia scelta a occhio, mai confrontata con dati etichettati | no | la confidenza non calibrata è spesso troppo alta proprio sugli errori |
| Criterio per **l'escalation a un umano** nel supporto clienti | no | è un segnale inaffidabile per quella decisione (5.2-K3): si usano richiesta esplicita, policy gap, impossibilità di procedere |

## 10. Generazione di test in CI (teoria)

Due accorgimenti evitano test duplicati o di basso valore:

- passare nel contesto i **file di test esistenti**, così Claude vede cosa
  è già coperto;
- documentare in CLAUDE.md gli **standard di test**, cosa rende un test
  utile, e le **fixture disponibili**.

**Few-shot per i casi ambigui (4.2-K2).** Se i test generati coprono solo il
percorso felice, spesso un'istruzione come "copri tutti i branch" non basta.
Funzionano meglio due o tre esempi che mostrano una funzione con un
`if`/`else` e un'eccezione, e i test che coprono **ciascun branch**, con una
riga che spiega quale branch copre ogni test. Lo stesso vale per la scelta
del tool su richieste ambigue: un esempio per ciascun caso dubbio ("chiede lo
stato *e* il rimborso → prima `lookup_order`") insegna il giudizio meglio di
una regola generica.

---

## 11. Elementi tecnici del codice

- **`asyncio.create_subprocess_exec`**: lancia `claude -p` come processo
  figlio senza bloccare. Con `asyncio.gather` le quattro passate locali
  girano in parallelo.
- **`proc.communicate()`**: aspetta la fine del processo e restituisce
  stdout e stderr. Lo stdout è l'oggetto JSON finale della CLI.
- **`--tools` e `--allowedTools`**: il primo decide quali tool esistono
  nella sessione, il secondo quali possono essere usati senza chiedere il
  permesso (in `-p` non c'è nessuno a cui chiederlo). Le passate locali
  hanno solo `Read`, quella d'integrazione anche `Grep`.
- **`--no-session-persistence`**: la sessione non viene salvata su disco,
  perché in CI non va ripresa.
- **`tempfile.TemporaryDirectory` + `shutil.copytree`**: la baseline e il
  commit 2 lavorano su copie, e `sample_pr/` non cambia mai.
- **JSON Schema con `"type": ["string", "null"]`**: campo obbligatorio ma
  nullable. Il modello deve sempre dire se un finding ripete un problema
  noto, e può dire di no con `null`.

## 12. Mappa concetti → codice

| Concetto | Dove osservarlo |
|---|---|
| `-p`, `--output-format json`, `--json-schema` | `review_pr.py::claude_p` |
| Schema dei finding con enum e `prior_id` | `review_pr.py::FINDINGS_SCHEMA` |
| CLAUDE.md come contesto, `--setting-sources project` | `sample_pr/CLAUDE.md`; `review_pr.py::claude_p` |
| Baseline con istruzione vaga | `review_pr.py::baseline_review` |
| Passate per file in parallelo + integrazione | `review_pr.py::multipass_review`, `LOCAL_PASS_PROMPT`, `INTEGRATION_PASS_PROMPT` |
| Rerun: solo nuovi o ancora aperti | `review_pr.py::prior_instruction`, `run_rerun` |
| Criteri espliciti ed esempi per severità | `sample_pr/CLAUDE.md` |
| Misura deterministica | `scoring.py::score`; `test_scoring.py` |
| Pubblicazione dei commenti inline | `review_pr.py::post_inline_comments`; `ci_workflow_example.yml` |
| Few-shot per formato e per accettabile vs problema; `detected_pattern` | teoria, §7bis (estensione possibile di `FINDINGS_SCHEMA` in `review_pr.py`) |

## Concetto centrale da portarsi a casa

In CI, Claude Code è un comando come un altro, e va trattato come tale:

- non interattivo (`-p`);
- output con un contratto (`--json-schema`);
- configurazione versionata con il codice (`CLAUDE.md`);
- memoria esplicita di ciò che ha già detto (i finding precedenti nel
  contesto).

La qualità della review dipende da **cosa** gli si chiede di cercare (criteri
espliciti, con esempi) e da **quanto** gli si chiede di guardare insieme
(una passata per file, più una per le relazioni fra file). Un modello più
grande o una finestra più ampia non sostituiscono nessuna delle due.
