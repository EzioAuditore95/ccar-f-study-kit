# research_pipeline_provenance: ricerca multi-agente con provenienza delle fonti — Guida ai concetti

Questo task si collega alla guida ufficiale d'esame (`../exam-guide.pdf`):

- **Task Statement 1.3**: invocazione dei subagenti, passaggio di contesto, spawning parallelo (sezioni 1-2)
- **Task Statement 5.3**: propagazione degli errori fra agenti (sezione 4)
- **Task Statement 5.1**: contesto su interazioni lunghe, riduzione dell'output dei tool (sezione 5)
- **Task Statement 5.6**: provenienza, conflitti fra fonti, formato per tipo di contenuto (sezioni 3, 6, 6bis)
- **Task Statement 1.7**: sessioni, ripresa e fork (sezione 7)
- **Task Statement 5.4**: stato persistente e crash recovery con manifest (sezione 7bis)

Base nella guida: **scenario 3** ("Multi-Agent Research System") e
**Preparation Exercise 4** ("Design and Debug a Multi-Agent Research
Pipeline"). La sample question 8 (timeout del subagente di ricerca) e la 9
(verifiche del sintetizzatore) sono ambientate qui.

Doppia implementazione, due volte:

| Parte | SDK | API grezza |
|---|---|---|
| Pipeline di ricerca | `research.py` | `research_raw_api.py` |
| Sessioni | `sessions.py` | `sessions_raw_api.py` |

Il corpus delle fonti, i tool, i prompt dei tre ruoli e la verifica del
report stanno in `research_backend.py`, **condiviso e importato**. È
un'eccezione motivata, come negli altri task: le due versioni devono
lavorare sulle stesse fonti con gli stessi prompt, altrimenti non sono
confrontabili.

## Le fonti

Il tema è "l'adozione delle pompe di calore in Europa", con quattro
sottotemi. Il corpus finto è costruito per far emergere i casi della guida:

| Sottotema | Fonti | Caso esercitato |
|---|---|---|
| vendite 2024 | EHPA: **−21%** su 21 paesi · EnergyWatch: **−17%** su 14 mercati, paesi nordici esclusi | **conflitto vero** sullo stesso periodo, con una ragione di metodo |
| quota del riscaldamento | IEA 2023: **10%** · IEA 2026: **13%** | valori diversi in **anni diversi**: non è un conflitto |
| costi di installazione | Consumer Energy Council | caso semplice |
| incentivi | la ricerca va sempre in **timeout**, con un solo risultato parziale | propagazione dell'errore, buco di copertura |

In più, ogni risultato di ricerca arriva con 16 campi, di cui solo 4 utili.

---

## 1. Coordinator e subagenti: il contesto va passato esplicitamente

Tre ruoli:

- **coordinator**: Sonnet, perché decompone e orchestra;
- **researcher**: Haiku, cerca **un** sottotema;
- **synthesizer**: Haiku, scrive il report e non ha nessun tool.

Nell'SDK i due subagenti sono `AgentDefinition`, invocati con il tool
built-in **`Agent`** (la guida lo chiama `Task`, il nome delle versioni
precedenti).

La regola da ricordare: **i subagenti non ereditano il contesto del
coordinator**. Il sintetizzatore vede solo il prompt che il coordinator gli
scrive nella delega. Se il coordinator scrive "sintetizza i risultati" senza
i risultati, il sintetizzatore non ha niente da sintetizzare.

Vale anche **fra un'invocazione e l'altra** *(1.3-K2)*: i subagenti non
hanno memoria condivisa. Se il coordinator delega due volte allo stesso
ricercatore, la seconda delega parte da zero e non sa cosa ha trovato la
prima. Ciò che serve alla seconda chiamata, per esempio "hai già coperto le
fonti istituzionali, ora cerca i dati di mercato", va scritto di nuovo nel
prompt.

**Verificato dal vivo.** `research.py` controlla il prompt passato al
sintetizzatore. Conteneva circa 10.000 caratteri, con `21%`, `17%`, `13%` e
anche `timeout` e `partial`: anche i fallimenti, che il sintetizzatore deve
dichiarare. Nella versione raw il passaggio è **strutturale**: i dati sono
l'input del tool `delegate_synthesis`, quindi senza dati la delega non si
può nemmeno fare.

Due note pratiche emerse costruendo il task:

- con questa versione dell'SDK, **`tools=[]` spegne anche il tool `Agent`**.
  Il coordinator ha risposto che non poteva delegare e ha chiesto come
  procedere. Serve `tools=["Agent"]`;
- come in `coordinator_agent_basic/`, i tool MCP registrati sulla sessione
  sono visibili anche al coordinator. `can_use_tool` glieli nega
  (`agent_id is None`), così la ricerca la fanno solo i subagenti.

## 1bis. I quattro ruoli dello scenario 3

Il task ha tre ruoli. Lo scenario d'esame ne ha **quattro**, e gli item lo
danno per scontato: un subagente cerca sul web, uno analizza documenti, uno
sintetizza, uno genera il report. Le domande riguardano quasi sempre che
cosa riceve ciascuno, quali tool ha e che cosa restituisce:

| Ruolo | Riceve nel prompt | Tool | Restituisce |
|---|---|---|---|
| Ricerca web | sottotema e confini ("non coprire X") | ricerca e lettura di pagine | claim, estratto, URL, data |
| Analisi documenti | i documenti o i loro id | lettura vincolata (`load_document`), niente web | claim, estratto, documento, **pagina** |
| Sintesi | i risultati **completi** dei primi due | nessuno, o un `verify_fact` limitato | sintesi con il mapping claim → fonte conservato |
| Report | la sintesi | nessuno | testo nel formato giusto per ogni contenuto, sezioni consolidate e contestate, buchi di copertura |

Tre conseguenze da sapere:
- **Ricerca web e analisi documenti sono indipendenti.** Il coordinator le
  lancia insieme, con più chiamate `Task` nella stessa risposta.
- **Il sintetizzatore non ha i tool di ricerca.** Se li avesse, comincerebbe
  a cercare da solo (2.3-K2, sample question 9).
- **Tutto passa dal coordinator.** L'analisi documenti non chiama la ricerca
  web per completare un dato: lo chiede al coordinator, che vede tutto e
  gestisce gli errori in un punto solo (1.2-S4).

Nella sample question 7 i tre subagenti hanno lavorato bene e il buco è
nella decomposizione del coordinator (§2bis): il ruolo che sbaglia è
quello a monte.

## 2. Ricercatori in parallelo

I quattro sottotemi sono indipendenti, quindi i ricercatori possono girare
insieme.

**API grezza.** Il coordinator emette più chiamate `delegate_research`
nella **stessa risposta**, e il nostro codice le esegue con
`asyncio.gather` sul client asincrono. Il test con il client finto lo
misura: 4 ricercatori da 0,4 s ciascuno finiscono in meno di 1 s, contro
1,6 s in sequenza.

**SDK, dal vivo.** Il coordinator ha emesso le quattro deleghe in quattro
risposte consecutive (a 5, 6, 8 e 10 secondi), non in una sola. I
ricercatori hanno lavorato comunque **in parallelo**: nell'SDK un subagente
lanciato con `Agent` gira in background, e il coordinator riceve prima una
conferma di avvio e solo più tardi la notifica di completamento. Le
finestre di attività si sovrappongono quasi del tutto:

| Ricercatore | Attivo da | a |
|---|---|---|
| vendite 2024 | 7 s | 26 s |
| quota riscaldamento | 9 s | 32 s |
| costi | 11 s | 29 s |
| incentivi | 13 s | 30 s |

Per l'esame vale la formulazione della guida: il parallelismo si ottiene
facendo emettere al coordinator **più chiamate di delega nella stessa
risposta**.

## 2bis. Copertura: partizione dello scope e loop di raffinamento

*(Task Statement 1.2, S2-S3 e K4, e 1.3-S4, sprint del 16/11: teoria e
snippet, nessuna modifica a `research.py`.)*

**Decomposizione "troppo stretta" nel senso della guida.** Un tema ampio
("impatto dell'AI sulle industrie creative") decomposto in tre sottotemi
tutti sulle arti visive produce un report ben fatto ma **incompleto**:
musica, scrittura e cinema mancano. I subagenti hanno lavorato bene sul
loro pezzo; il buco è nella decomposizione del coordinator. È la sample
question 7: la causa è lì, non nei ricercatori né nel sintetizzatore.
(Attenzione: in `narrow_task_decomposition` "troppo stretta" vuol dire
troppo **granulare**, un'altra cosa; vedi lì §17.)

**Partizionare per non duplicare.** Il rischio opposto è la
sovrapposizione: due ricercatori che cercano "costi" e "prezzi" fanno lo
stesso lavoro. La partizione si decide nel coordinator, con confini
espliciti in ogni delega ("solo fonti istituzionali", "solo dati di mercato
2024", "non coprire i costi d'installazione: li copre un altro agente").

**Il prompt del coordinator dà obiettivi e criteri, non procedure.** Un
prompt che elenca i passi ("cerca, poi riassumi, poi cita") produce
sempre la stessa decomposizione. Uno che dice **cosa** deve coprire il
report e **quando** è abbastanza buono ("copri tutti i settori principali,
ogni affermazione con fonte, segnala i settori senza dati") lascia al
coordinator il giudizio sulla decomposizione, e gli dà il criterio per il
punto seguente.

**Loop di raffinamento.** Il report di questo task **dichiara** i buchi di
copertura, ma non li chiude. Il passo che manca è un ciclo nel
coordinator:

```python
# CONCETTO 2bis: valuta la sintesi, ri-delega solo sui buchi, ri-sintetizza
report = await synthesize(findings)
for _ in range(MAX_ROUNDS):                     # limite: il ciclo deve finire
    gaps = report["coverage_gaps"]              # già prodotto dal sintetizzatore
    if not gaps:
        break
    extra = await asyncio.gather(*(delegate_research(g) for g in gaps))
    findings += [f for f in extra if f["status"] == "ok"]
    report = await synthesize(findings)         # sintesi su TUTTO, non solo sul nuovo
```

Tre dettagli: si ri-delega **solo sui buchi** (non si rifà tutto), il
numero di giri è **limitato** e i buchi rimasti restano dichiarati nel
report finale, e la nuova sintesi lavora su tutti i risultati, così i
conflitti fra vecchio e nuovo vengono riconciliati (§6bis).

## 3. Output strutturato con la provenienza di ogni affermazione

Il ricercatore non restituisce un testo: restituisce un JSON con, per ogni
affermazione, **claim, estratto testuale, fonte, editore, URL, data di
pubblicazione e nota di metodo**. Separa il contenuto dai metadati che
servono a valle:

- la **data** serve a distinguere un conflitto da un'evoluzione nel tempo
  (sezione 6);
- la **nota di metodo** ("14 EU markets, Nordics excluded") spiega perché
  due fonti danno numeri diversi;
- l'**estratto** permette di verificare l'affermazione senza rileggere il
  documento.

**Un errore reale, fuori dalla pipeline.** Nella demo delle sessioni
(sezione 7) l'analisi è in testo libero. Il modello ha attribuito a
EnergyWatch il dettaglio "cali più forti in Germania e Italia", che nel
corpus viene dal report EHPA. Senza un mapping strutturato claim → fonte,
l'attribuzione si perde già in un riassunto di quattro righe.

**Dati strutturati invece di testo verboso, quando il contesto a valle è
stretto** *(5.1-S6)*. Se il sintetizzatore riceve i risultati di sei
ricercatori, il suo contesto si riempie in fretta. Gli agenti a monte vanno
quindi modificati perché restituiscano **fatti chiave, citazioni e un
punteggio di rilevanza** per ogni elemento, e **non** il testo integrale
delle pagine né la loro catena di ragionamento ("prima ho cercato X, poi ho
notato Y"). Il ragionamento serve a chi lo produce; a valle serve il
risultato con la sua provenienza. È la stessa idea del taglio dei campi
dei tool (sezione 5), applicata ai messaggi fra agenti.

## 4. Propagazione degli errori: contesto strutturato, risultati parziali

La ricerca sugli incentivi va sempre in timeout. Il tool non restituisce
"search unavailable", ma:

```json
{"errorCategory": "transient", "isRetryable": true, "failure_type": "timeout",
 "attempted_query": "...", "partial_results": [ ...1 risultato... ],
 "alternatives": ["search a single country's scheme by name", "use an official government source directly"]}
```

Il flusso previsto dalla guida:

1. il ricercatore prova un **recupero locale**, ritentando una volta con
   un'altra query;
2. se non basta, **propaga** al coordinator ciò che non ha potuto
   risolvere: tipo di guasto, query tentate, risultati parziali,
   alternative;
3. il coordinator **prosegue** con i risultati parziali, senza fermare
   tutto;
4. il report finale **dichiara il buco di copertura**.

**Verificato dal vivo.** Il ricercatore degli incentivi ha restituito
`status: partial` con `failure_type: timeout`, le query tentate e il
risultato parziale sul Conto Termico. Il report ha una sezione "Coverage
gaps" che lo dichiara.

Gli anti-pattern da riconoscere: restituire un risultato vuoto come
successo (nasconde il guasto), interrompere l'intero flusso per un
sottotema, oppure uno stato generico che non dice cosa è stato tentato.

**Un'imprecisione osservata.** Haiku ha marcato `partial` anche i sottotemi
senza errori, per scrupolo sulla completezza ("mancano i dati per paese").
Il prompt definisce `partial` come "un errore di un tool ha impedito parte
della ricerca": la definizione ha ridotto il problema rispetto al primo
giro, ma non l'ha eliminato. Il campo che conta davvero è `error`, che è
`timeout` solo per gli incentivi.

## 5. Contesto: meno rumore dai tool, informazioni chiave in posizione

**Ridurre l'output dei tool prima che si accumuli.** Un hook `PostToolUse`
su `web_search` (nella versione raw, lo stesso taglio fatto a mano) tiene 4
campi su 16. Dal vivo: 12 ricerche, da 10.220 a 4.550 caratteri (**−55%**).
Nel primo giro, prima del limite di ricerche nel prompt, erano 73 ricerche,
da 50.827 a 23.333 caratteri.

**Limitare il lavoro dei subagenti.** Il primo giro è costato $0,46 perché i
ricercatori facevano fino a 15 ricerche ciascuno. Con "at most 3 web_search
calls" nel prompt il secondo giro è costato **$0,28** e ha impiegato 87 s,
con lo stesso esito del report.

**"Lost in the middle".** In un input lungo il modello elabora in modo più
affidabile l'inizio e la fine che il centro. Il report ha quindi la sintesi
dei risultati chiave **in cima** e sezioni con **intestazioni esplicite**, e
lo stesso vale per l'input aggregato che riceve il sintetizzatore.

**"Case facts" (teoria).** Nelle conversazioni lunghe, i fatti
transazionali (importi, date, id, stati) si estraggono in un blocco
persistente incluso in ogni prompt, **fuori** dalla storia riassunta. Il
riassunto progressivo comprime numeri e date in formule vaghe (vedi la
sezione 7, punto 4, per un esempio dal vivo).

## 6. Sintesi con provenienza: conflitti, tempo, buchi

Il sintetizzatore ha regole precise:

- ogni frase cita `[editore, data]`;
- due valori diversi per lo **stesso periodo** vanno **entrambi** in
  "Contested findings", con fonte e nota di metodo: non se ne sceglie uno;
- valori diversi per **date diverse** vanno in "Changes over time": sono
  un'evoluzione, non una contraddizione;
- i sottotemi falliti o parziali vanno in "Coverage gaps".

`check_report()` verifica queste regole in modo **deterministico** sul
report, con sei controlli. Nei due giri completi dal vivo li ha passati
**tutti e sei**. Dal report reale:

> **Contested findings.** EHPA, tracking 21 European countries: 21% sales
> decline in 2024 [EHPA, 2025-05-12] ... EnergyWatch, tracking 14 EU markets
> (Nordic region excluded): 17% sales decline [EnergyWatch, 2025-06-03]. The
> method note explicitly states Nordic markets are excluded ...
>
> **Changes over time.** 2023: approximately 10% ... [IEA, 2023-11-20];
> 2026: approximately 13% ... [IEA, 2026-03-15]

Il report finale ha quindi due tipi di sezione: quelle che la guida chiama
**consolidate** ("Well-established findings") e quelle **contestate**
("Contested findings"), ciascuna con la propria fonte e la nota di metodo
(5.6-S2). E una sezione "Coverage gaps" che dice, sottotema per sottotema,
quali aree restano scoperte e perché (5.3-S4): chi legge sa quanto fidarsi
di ciascuna parte.

## 6bis. Il coordinator riconcilia i conflitti, il report li mette in tabella

Due regole della guida si aggiungono a quelle della sezione 6.

**Chi decide come trattare un conflitto (5.6-S3).** Il ricercatore non
sceglie fra due valori e non li spiega: li riporta **entrambi**, annotati
in un campo `conflicts` con valore, periodo, fonte, data e nota di metodo.
La decisione spetta al **coordinator**, prima della sintesi: per ogni
conflitto scrive un blocco `RECONCILIATION:` con "contested" (stesso
periodo) o "change_over_time" (periodi diversi), e lo passa al
sintetizzatore insieme ai findings. Nella versione raw la riconciliazione è
un campo **obbligatorio** di `delegate_synthesis`, come i findings: senza
decisioni, la delega non si può fare.

**Ogni contenuto nel suo formato (5.6-S5).** I valori numerici a confronto
vanno in tabella (valore, periodo, fonte, data, nota di metodo), la
narrazione in prosa, i buchi di copertura in elenco. Un formato unico per
tutto nasconde proprio ciò che il lettore deve confrontare. `check_report()`
ha un settimo controllo, `numeric_values_in_tables`.

**Verificato dal vivo** (04/11/2026, `research.py`, 100 s, $0,89):

- il blocco del coordinator nel prompt del sintetizzatore:
  > RECONCILIATION:
  > - Overall heat pump sales decline in Europe in 2024 vs 2023 (EHPA 21%, 21 European countries ... vs EnergyWatch 17%, 14 EU markets excluding Nordics ...): decision = "contested". Both values refer to the same period ...
  > - Heat pump share of building heating needs in Europe (IEA 10% ... period 2023 vs IEA 13% ... period 2026): decision = "change_over_time".
- il report ha "Contested findings" e "Changes over time" in tabella, i
  buchi di copertura in elenco per sottotema, e passa **tutti e sette** i
  controlli di `check_report()`.

Due imprecisioni, riportate come sono: tutti e quattro i ricercatori si sono
dichiarati `partial` anche dove non c'era un errore di tool (lo stesso
difetto già visto in sezione 4), e il coordinator ha emesso le quattro
deleghe in risposte separate, non nella stessa. Il costo è più alto del
giro di settembre ($0,28) perché i ricercatori hanno fatto più ricerche e
il sintetizzatore ha prodotto un report più lungo.

## 7. Sessioni: riprendere, biforcare, ripartire da un riassunto

`sessions.py` fa quattro passi sulla stessa analisi. Risultati reali:

| Passo | Opzione | `session_id` | Documenti letti | Token in input |
|---|---|---|---|---|
| 1. Analisi, rinominata `t10-audit` | nessuna | `1806b608` | tutti e 3 | 15.941 |
| 2. Ripresa, "è cambiato solo EnergyWatch" | `resume=...` | **lo stesso** | **solo** EnergyWatch | 17.868 |
| 3a. Fork "per paese", parola chiave ALPHA | `resume=...`, `fork_session=True` | `3fff44a3` (nuovo) | nessuno | 9.354 |
| 3b. Fork "per fonte" | `resume=...`, `fork_session=True` | `ff1a9307` (nuovo) | nessuno | 9.357 |
| 4. Sessione nuova con riassunto | nessuna | nuovo | nessuno | 7.613 |

Cosa mostrano:

- **Ripresa (`resume`).** La sessione ricorda l'analisi precedente. Informata
  di **quale** documento è cambiato, lo rilegge da sola e aggiorna il
  confronto (da −17% a −18%), senza riesplorare gli altri due. Senza
  quell'informazione avrebbe continuato a ragionare sul vecchio risultato
  del tool. In Claude Code lo stesso si fa con `claude --resume <nome>`;
  il nome si dà all'avvio con `claude -n <nome>` (`--name`) o dentro la
  sessione con `/rename`, l'equivalente CLI di `rename_session()`.
- **Fork (`fork_session=True`; in CLI `claude --resume <nome>
  --fork-session`, oppure `/branch` dentro la sessione).** Entrambi i rami
  conoscono la base comune,
  compreso l'aggiornamento al 18% del passo 2, ma da lì divergono. Il ramo B
  risponde "No codeword was set in this conversation": non vede la parola
  chiave impostata nel ramo A. Serve a confrontare due approcci (due
  strategie di test, due strutture di report) dalla stessa analisi.
- **Ripartire da un riassunto.** Quando i risultati dei tool nella vecchia
  sessione sono in gran parte superati, una sessione nuova con un
  riassunto strutturato è più affidabile e costa meno contesto (7.613
  token contro 17.868). Ma il riassunto deve conservare tutto ciò che
  serve. Quello del passo 4 ometteva "in Europa", e il modello ha scritto
  che le pompe di calore coprono il 13% del riscaldamento "globally". Il
  riassunto aveva perso il perimetro del dato.

Nella versione raw una sessione non esiste sul server, perché l'API è senza
stato. È la lista `messages` che il nostro codice salva in `sessions/`:
riprendere significa ricaricarla, un fork significa copiarla sotto un
nuovo id. È ciò che l'SDK fa per noi con i file JSONL in
`~/.claude/projects/`.

## 7bis. Crash recovery: stato per agente e manifest

Le sessioni della sezione 7 riprendono una **conversazione**. Se invece cade
il **processo** a metà di un lavoro multi-agente, la conversazione del
coordinator può non servire più a nulla: ciò che conta è quali subagenti
avevano già finito, e con quale risultato. La guida (5.4-K4, 5.4-S4) chiede
uno stato strutturato per agente e un manifest:

1. ogni agente **esporta il proprio stato** in un posto noto appena finisce
   (`state/<sottotema>.json`), non alla fine dell'intero lavoro;
2. un **manifest** (`state/manifest.json`) elenca cosa è completo. Si scrive
   in un file temporaneo e poi si rinomina, così un crash a metà scrittura
   non lascia un JSON troncato;
3. alla ripartenza il coordinator **carica il manifest**: i risultati salvati
   entrano nel suo prompt, e delega solo ciò che manca;
4. i risultati salvati arrivano al sintetizzatore insieme a quelli nuovi.

Il codice condiviso è in `state_store.py`; l'esperimento è
`recovery.py` (SDK) e `recovery_raw_api.py` (raw).

**Verificato dal vivo** (05/11/2026, `recovery.py`):

| | Prima esecuzione | Ripartenza |
|---|---|---|
| Ricercatori lanciati | tutti e 4 | **2**: costi di installazione, incentivi |
| Salvati prima del crash | quota del riscaldamento, vendite 2024 | — |
| Esito | **crash simulato** dopo 2 ricercatori completati | report completo, 7 controlli su 7 |

I risultati salvati sono arrivati al sintetizzatore (gli estratti di IEA ed
EHPA compaiono nel suo prompt), e la ripartenza è costata $0,32.

**Chi garantisce che il lavoro salvato non venga rifatto.** Il prompt lo
chiede; nell'SDK un hook `PreToolUse` sul tool `Agent` lo garantisce,
negando una delega su un sottotema già nel manifest. Dal vivo l'hook non è
scattato: il coordinator ha rispettato il manifest. Come per la soglia dei
rimborsi in `support_agent_escalation/` (sezione 4 di quel documento), un
controllo che non scatta in una prova non è inutile, ma non è nemmeno
verificato da quella prova. Nella versione raw la garanzia è strutturale:
le deleghe le esegue il nostro codice, che per un sottotema nel manifest
restituisce il JSON salvato senza lanciare il ricercatore. Il test
`test_resume_does_not_redo_saved_work_even_if_the_coordinator_asks` usa un
coordinator finto che chiede di nuovo **tutti** i sottotemi.

Perché non bastano `resume` o `fork_session`: riprendono la storia di una
sessione, non lo stato di quattro subagenti che lavoravano in background.
E dopo un crash la storia può fermarsi a metà di una tool call.

---

## 8. SDK contro API grezza

| | `research.py` (SDK) | `research_raw_api.py` (API grezza) |
|---|---|---|
| Subagente | `AgentDefinition` + tool built-in `Agent` | una funzione con il proprio ciclo e i propri `messages` |
| Esecuzione della delega | in background: conferma, poi notifica | `await` diretto, sincrono rispetto al coordinator |
| Parallelismo | dal motore, anche con deleghe in risposte separate | `asyncio.gather` sulle deleghe della stessa risposta |
| Passaggio al sintetizzatore | il prompt che il coordinator scrive nella delega | l'input del tool `delegate_synthesis` |
| Il coordinator non deve cercare | `can_use_tool` nega i tool MCP se `agent_id is None` | strutturale: i tool di ricerca non sono nel suo `tools=` |
| Riduzione dell'output di ricerca | hook `PostToolUse` | `trim_search_results()` prima di appendere a `messages` |
| Sessione | file JSONL gestiti dall'SDK, `resume` e `fork_session` | lista `messages` salvata da noi in JSON |
| Crash recovery: niente lavoro rifatto | prompt con il manifest + hook `PreToolUse` sul tool `Agent` | strutturale: il codice restituisce il JSON salvato invece di lanciare il ricercatore |

Le versioni raw non sono state eseguite contro l'API vera, perché nello
spazio di lavoro manca `ANTHROPIC_API_KEY`. Sono verificate offline:
`test_research_raw_api.py` (parallelismo, taglio, timeout, passaggio al
sintetizzatore) e `test_sessions_raw_api.py` (ripresa e fork come
operazioni su file).

## 9. Elementi tecnici del codice

- **`AgentDefinition(description, prompt, tools, model)`**: definisce un
  subagente. `description` è ciò che il coordinator legge per sceglierlo.
- **`parent_tool_use_id`**: lega i messaggi di un subagente alla chiamata
  `Agent` che lo ha lanciato. È così che `research.py` misura le finestre
  di attività.
- **`ResultMessage` multipli**: nell'SDK ne arriva uno anche a ogni
  ripresa del coordinator dopo la notifica di un subagente, e vale
  l'ultimo.
- **`resume=<session_id>`**, **`fork_session=True`**,
  **`rename_session()`**, **`delete_session()`**: gestione delle sessioni
  dall'SDK.
- **`time.monotonic()`**: orologio per misurare intervalli, che non salta
  se cambia l'ora di sistema.
- **`re.search(..., re.S | re.I)`** in `check_report`: estrae una sezione
  del report in markdown, su più righe e senza distinguere maiuscole.
- **`uuid.uuid4()`**: id delle sessioni nella versione raw.
- **`os.replace(tmp, path)`**: rinomina atomica. Chi legge il manifest vede
  il file vecchio o quello nuovo, mai uno scritto a metà.
- **`HookMatcher(matcher="Agent", ...)`**: gli hook valgono anche per i tool
  built-in, compreso quello di delega; `tool_input` contiene
  `subagent_type` e `prompt`.
- **Eccezione per simulare il crash** (`SimulatedCrash`): esce dal ciclo
  senza alcuna pulizia, come un processo che cade.

## 10. Mappa concetti → codice

| Concetto | SDK | API grezza | Condiviso |
|---|---|---|---|
| Ruoli e passaggio esplicito del contesto | `AGENTS`, `summarize` (controllo del prompt) | `DELEGATION_TOOLS`, `run_synthesizer` | `COORDINATOR_PROMPT`, `SYNTHESIZER_PROMPT` |
| Parallelismo | finestre di attività in `run` | `asyncio.gather` in `run` | — |
| Il coordinator non cerca | `can_use_tool` | `tools=DELEGATION_TOOLS` | — |
| Output con provenienza | — | — | `RESEARCHER_PROMPT` |
| Errore strutturato, risultati parziali | — | backstop in `run_researcher` | `web_search` (`TIMEOUT_TOPICS`) |
| Riduzione dell'output dei tool | `trim_search_output` (hook) | `run_researcher` | `trim_search_results` |
| Conflitti, tempo, buchi di copertura | report finale | report finale | `check_report` |
| Conflitti annotati, riconciliati dal coordinator | `summarize` (blocco `RECONCILIATION`) | campo `reconciliation` di `delegate_synthesis`, `run_synthesizer` | `RESEARCHER_PROMPT` (`conflicts`), `COORDINATOR_PROMPT` (passo 3) |
| Formato per tipo di contenuto | report finale | report finale | `SYNTHESIZER_PROMPT`, `check_report` (`numeric_values_in_tables`) |
| Ripresa, fork, riassunto | `sessions.py` | `sessions_raw_api.py` (`turn`, `fork`) | — |
| Crash recovery con manifest | `recovery.py` (`run_once`, `skip_completed`) | `recovery_raw_api.py` (`research_or_reuse`, `run_recoverable`) | `state_store.py` |
| Test offline | — | `test_research_raw_api.py`, `test_sessions_raw_api.py`, `test_recovery_raw_api.py` | `test_research_backend.py` |
| Copertura incompleta, partizione dello scope, loop di raffinamento | teoria e snippet, §2bis (da innestare su `research.py`, coordinator) | — | — |
| I quattro ruoli dello scenario 3 (ricerca, analisi documenti, sintesi, report) | teoria, §1bis (il codice ha tre ruoli) | — | — |

## Concetto centrale da portarsi a casa

In un sistema multi-agente l'informazione si perde nei **passaggi**: dal
coordinator al subagente (che non vede niente che non gli venga passato),
dal tool al modello (che affoga nei campi inutili), dal ricercatore al
sintetizzatore (che, senza fonte e data accanto a ogni affermazione, non
può distinguere un conflitto da un aggiornamento), da una sessione
all'altra (che, senza sapere cosa è cambiato, ragiona su dati vecchi).

Ogni tecnica del task protegge uno di questi passaggi:

- contesto esplicito nella delega;
- output dei tool ridotto all'essenziale;
- mapping claim → fonte con le date, e conflitti annotati che il
  coordinator riconcilia prima della sintesi;
- errori strutturati con i risultati parziali;
- sessioni riprese dicendo cosa è cambiato;
- stato per agente e manifest, per ripartire dopo un crash senza rifare il
  lavoro già fatto.

Il report finale è affidabile solo se lo sono tutti i passaggi.
