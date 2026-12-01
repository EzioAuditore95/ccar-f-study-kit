# Contesto del progetto

## Scopo

Questo repository è un percorso di apprendimento pratico in preparazione
alla certificazione **Architect Foundations**, con un approccio
**implementativo**: ogni concetto si impara costruendo un esempio di
codice reale e funzionante, non solo leggendo teoria.

## Guida ufficiale all'esame

Il file `exam-guide.pdf`, nella root del repository, è la guida ufficiale
dell'esame **Claude Certified Architect – Foundations** (CCAR-F, versione
1.0, luglio 2026). È il riferimento autoritativo su cosa è davvero testato
all'esame: va usato per dare priorità e focus ai task da costruire, invece di
inseguire concetti generici sull'ecosistema Claude.

La blueprint dell'esame è divisa in 5 domini, con peso approssimativo sul
totale delle domande:

1. Agentic Architecture & Orchestration — 27%
2. Tool Design & MCP Integration — 18%
3. Claude Code Configuration & Workflows — 20%
4. Prompt Engineering & Structured Output — 20%
5. Context Management & Reliability — 15%

Ogni dominio è a sua volta suddiviso in "Task Statement" numerati (es.
"Domain 1, Task Statement 1.1"), ciascuno con conoscenze e competenze
specifiche elencate nella guida. Quando si affronta un nuovo argomento (vedi
"Workflow" più sotto), conviene identificare a quale dominio/Task Statement
della guida il concetto si collega, e citarlo esplicitamente in cima al
`CONCETTI.md` del task — così il percorso resta ancorato agli obiettivi
certificativi reali invece che a un'interpretazione generica del tema.

## Struttura del repository

Ogni sottocartella nella root rappresenta un **task distinto**: un
argomento/concetto specifico affrontato tramite un esempio di codice
eseguibile. Esempio: `stop_reason/` esplora come funziona `stop_reason`
nel Claude Agent SDK tramite un esempio di tool use (meteo).

Quando si affronta un nuovo argomento della certificazione, si crea una
nuova sottocartella dedicata a quel task.

## Convenzione: `CONCETTI.md` per ogni task

**Per ogni cartella-task deve esistere un file `<task>/CONCETTI.md`**,
a taglio didattico, in italiano, che documenta i concetti affrontati in
quello specifico task. Modello di riferimento: `stop_reason/CONCETTI.md`.
Struttura da seguire:

1. Spiegazione dei concetti principali del task, uno per sezione, con
   linguaggio semplice e diretto (analogie quando aiutano)
2. Una sezione **"Elementi tecnici del codice"**: spiegazione breve delle
   funzioni/costrutti specifici usati (di linguaggio o di SDK/libreria —
   es. `async def`, decoratori, funzioni particolari) distinta dai concetti
   "di dominio" del task
3. Una **mappa concetti → codice**: tabella che indica, per ogni concetto,
   dove osservarlo nel codice del task (file + funzione)
4. Un breve **"concetto centrale da portarsi a casa"** in chiusura

Il codice del task deve inoltre contenere commenti guidati in italiano che
rimandano alle sezioni numerate del `CONCETTI.md` locale (es.
`# CONCETTO 2: ...`), così da poter seguire il codice in parallelo alla
teoria, come fatto in `stop_reason/weather_example.py` e
`stop_reason/lib/sdk_parser.py`.

## Convenzione: doppia implementazione SDK + API grezza

Quando il concetto affrontato lo consente (cioè quando ha senso risolvere
lo stesso problema sia con il **Claude Agent SDK** sia con l'**API
Anthropic grezza**, es. tool use, cicli agentici, gestione di
`stop_reason`), ogni task deve fornire **entrambe le versioni**:

- uno script basato sul **Claude Agent SDK** (`query()`, motore gestito)
- uno script "gemello" basato sull'**API Anthropic grezza**
  (`anthropic.Anthropic()`, ciclo agentico scritto a mano), che risolve
  lo stesso problema con lo stesso risultato osservabile

Naming: lo script raw affianca quello SDK con suffisso `_raw_api`
(es. `weather_example.py` → `weather_example_raw_api.py`,
`main.py` → `main_raw_api.py`).

Non è obbligatorio quando il concetto del task non riguarda il ciclo
agentico o il tool use (es. task su argomenti che non hanno un equivalente
significativo "a basso livello" con l'API grezza) — in quel caso resta
sufficiente la sola versione più adatta, da motivare brevemente in cima al
`CONCETTI.md` del task.

Esempio di riferimento: `stop_reason/` (`weather_example.py` vs
`weather_example_raw_api.py`) e `hello-world/` (`main.py` vs
`main_raw_api.py`).

### Conseguenza per `<task>/CONCETTI.md`

Quando un task ha entrambe le versioni, il `CONCETTI.md` locale deve
includere, oltre alla struttura standard (vedi sopra), una discussione
esplicita delle **differenze tra i due approcci**, tipicamente:

- chi scrive il ciclo agentico (motore vs codice applicativo)
- visibilità di `stop_reason` (nella risposta dell'API grezza vs per
  turno su `AssistantMessage` nell'SDK, dove il ciclo lo consuma il motore)
- chi costruisce i messaggi `assistant`/`user` con `tool_use`/`tool_result`
  (a mano vs automatico)
- autenticazione (API key esplicita vs sessione CLI ereditata)
- cosa fornisce di default l'SDK e manca del tutto nell'API grezza
  (tool built-in, system prompt agentico, permission model/harness)

Questa discussione va inserita come sezioni numerate che proseguono la
numerazione esistente del `CONCETTI.md` del task, non come documento
separato.

## Convenzione: `CONCETTI.md` generale (root)

Alla root del repository esiste **un file `CONCETTI.md` generale**, che
funge da indice/aggregatore di tutti gli argomenti affrontati nei vari
task. Questo file:

- va **aggiornato ogni volta** che si completa un nuovo task, o si estende
  un task esistente con nuovi concetti
- per ogni task contiene: nome del task/cartella, un riassunto breve (poche
  righe) dei concetti chiave affrontati, e un link al `CONCETTI.md`
  specifico di quel task per l'approfondimento
- **non deve duplicare** il contenuto dettagliato dei file per-task: resta
  un indice ad alto livello, per avere una visione d'insieme di tutto il
  percorso di certificazione

## Convenzione: `blueprint-agentico.html` (dossier d'esame, root)

Alla root del repository esiste anche `blueprint-agentico.html`: il
**dossier di preparazione all'esame**, pubblicato come Artifact. Non è
solo una versione visuale del `CONCETTI.md` generale: è lo strumento con
cui si verifica di aver capito, non solo di aver letto. **Non
sostituisce** `CONCETTI.md`, che resta la fonte di verità testuale e
dettagliata; il blueprint è una sintesi ad alto livello organizzata per
concetto trasversale invece che per task, più la parte di verifica.

- File sorgente: `blueprint-agentico.html` (root del repo)
- Versione online: GitHub Pages del repository (vedi `README.md`).
- Se lo pubblichi anche come Artifact su claude.ai, annota il tuo URL in
  `CLAUDE.local.md` (ignorato da git) e **aggiorna sempre quello stesso
  artifact** passandone l'URL come parametro `url` nella chiamata
  Artifact: ripubblicarlo senza `url` crea un duplicato invece di
  aggiornare quello esistente

### Le otto parti del blueprint

1. **Briefing d'esame** (`#esame`) — formato ufficiale (60 item, 120
   minuti, 4 scenari su 6, cut score 720/1000) e la tabella
   "Anatomia di un distrattore": le cinque famiglie ricorrenti di
   risposta sbagliata, ciascuna con il caso in cui invece sarebbe giusta.
   La segue un approfondimento: una scheda per famiglia (esca,
   segnali, varianti, esempi dalla banca per id), "Stessa leva, due
   verdetti", le parole dello stem e un esercizio interattivo su 12
   distrattori presi dagli item di studio (mai dagli inediti)
2. **Concetti trasversali** (`#c01`–`#c14`) — un concetto per
   sezione, con snippet SDK/raw affiancati e il visualizzatore del file
   intero
3. **Scenari ufficiali** (`#scenari`) — i sei scenari della guida
   mappati su cosa il repository copre già e cosa no
4. **Quiz per task** (`#quiz`) — item di verifica, raggruppati per task
5. **Esame simulato** (`#simulazione`) — 12 item estratti a caso,
   cronometrati, con report per Task Statement
6. **Copertura dei domini** (`#copertura`) — barre per dominio più la
   matrice dei 30 Task Statement, uno per uno
7. **Piano di studio** (`#piano`) — le otto sessioni fino
   all'esame, con le pill dei Task Statement colorate per stato e spunte
   locali; è la versione visuale di `PIANO_STUDIO.md` (root), che resta
   la fonte testuale
8. **Ascolta** (`#audio`) — la serie audio generata da
   `audiolibri/`: un episodio per briefing, distrattori, ciascun concetto
   `#cNN` e scenari, più un quiz audio per task con tutti gli item di
   studio (mai gli inediti). I file `.mp4` non sono nel repository: si pubblicano come asset della GitHub Release (e, nell'Artifact, come file serviti accanto alla pagina, `audio/…`);
   la sezione e le pill "▶ ascolta" le scrive `audiolibri/inject_blueprint.py`
   fra i marcatori `<!-- audio:start -->` / `<!-- audio:end -->`: non si
   modificano a mano. Comandi e convenzioni in `audiolibri/README.md`

### Quando aggiornarlo

Ogni volta che si aggiorna il `CONCETTI.md` alla root — nuovo task
completato, o task esistente esteso con nuovi concetti. Stesso trigger,
stesso momento: vedi "Workflow" più sotto.

Un aggiornamento completo tocca **tutte** le parti che il nuovo task
riguarda, non solo la prima:

- **concetti**: nuova sezione `#cNN` se il task introduce un concetto
  trasversale nuovo, oppure estensione di una sezione esistente (con i
  relativi snippet e la pill del task in fondo alla sezione)
- **quiz**: **sempre un nuovo blocco di 6 item per il nuovo task** —
  vedi la convenzione sugli item qui sotto. Se un task esistente viene
  esteso, si aggiungono item al suo blocco invece di crearne uno nuovo.
  (I blocchi `"planned": true` dei task T7-T11 sono stati tutti estesi e
  il flag rimosso: oggi nel JSON non ce n'è più nessuno.)
- **indice dei task**: nuova `task-card`, con numero di foglio
  aggiornato (`Foglio 06 / 06`, e così via su tutte le altre schede) e
  il link al proprio blocco di quiz
- **scenari ufficiali**: aggiornare le colonne "Già costruito qui" e
  "Ancora scoperto" degli scenari che il nuovo task tocca
- **copertura**: stato dei Task Statement interessati nella matrice
  (`cov` / `par` / `gap`), conteggio `Q n` degli item, barre per
  dominio e la percentuale di peso d'esame coperto in cima
- **titleblock**: numero di revisione (`rev. N`), task completati, item
  di verifica totali, peso d'esame coperto
- infine: se lo pubblichi anche come Artifact, **ripubblicazione con
  `url`** come sopra, senza chiedere conferma esplicita ogni volta,
  essendo un artifact già pubblicato

### Convenzione per gli item di verifica

Gli item vivono in un unico `<script type="application/json"
id="quiz-bank">` a fondo file; il renderer li disegna da lì. Un item è:

```json
{"id":"xx1","domain":"1.1","type":"single",
 "stem":"...","opts":[["A","testo","perché è giusta/sbagliata"], ...],
 "answer":["A"]}
```

Regole, calibrate sui 12 sample question della guida ufficiale:

- **sei item per task**, `id` con prefisso di due lettere del task
  (`sr`, `hw`, `dm`, `co`, `ma`, ...) più un progressivo
- **scenario di produzione, non definizione**: lo stem porta dei numeri
  (una percentuale di errore, una latenza, un estratto di log) e chiede
  *l'intervento più efficace*, *la causa più probabile* o *il primo
  passo* — mai "che cos'è X"
- **quattro opzioni tutte plausibili**, e ognuna con il proprio
  razionale nel terzo elemento: perché è corretta, o perché no. È la
  parte che insegna, e va scritta con la stessa cura dello stem
- i distrattori vanno costruiti sulle **cinque famiglie** del briefing
  (prompt al posto di una garanzia, sovra-ingegnerizzazione, risolve un
  altro problema, feature inesistente, sopprime il segnale)
- `type: "multi"` per gli item a risposta multipla (due risposte
  corrette, `answer` con due chiavi): tenerne uno o due per task, come
  nella prova reale
- `domain` è il Task Statement misurato (`"1.1"`, `"4.3"`, ...), e deve
  esistere in `DOMAIN_NAMES` nel campo `domains` del JSON; `"-"` per gli
  item su fondamenti tecnici (Python/asyncio) che non mappano su un
  dominio d'esame
- l'ordine delle opzioni **non va mescolato a mano**: il renderer lo
  mescola in modo stabile per `id`, quindi la corretta può restare `"A"`
  nel JSON
- gli item possono coprire Task Statement **non ancora costruiti** nel
  repository: è voluto, e la matrice di copertura lo segnala
  distinguendo `Q n` dallo stato del codice. Oggi tutti i 30 Task
  Statement hanno almeno un item; i conteggi `Q n` della matrice vanno
  ricalcolati dalla banca a ogni aggiunta, non aggiornati a mano

## Lingua

Tutta la documentazione didattica (`CONCETTI.md`, sia locali che generale)
va scritta in **italiano**, con linguaggio il più possibile semplice e
diretto.

## Workflow quando si lavora su un nuovo task

1. Crea la sottocartella dedicata al task
2. Valuta se il concetto si presta alla doppia implementazione SDK + API
   grezza (vedi convenzione sopra); se sì, implementa entrambi gli script
3. Implementa il codice, con commenti guidati che rimandano ai concetti
4. Crea `<task>/CONCETTI.md` seguendo la struttura sopra descritta
   (incluso, se applicabile, il confronto SDK vs API grezza)
5. Aggiorna il `CONCETTI.md` alla root aggiungendo/aggiornando la sezione
   relativa al task appena completato
6. Aggiorna `blueprint-agentico.html` alla root percorrendo la checklist
   completa di "Quando aggiornarlo" (concetti, **sei nuovi item di
   verifica per il task**, indice dei task, scenari ufficiali, matrice
   di copertura, titleblock); se lo pubblichi anche come Artifact,
   ripubblicalo passando l'`url` esistente (vedi convenzione sopra) —
   senza chiedere conferma esplicita ogni volta
7. Nel blueprint, aggiorna le pill di stato nella parte `#piano` dei
   Task Statement appena chiusi (stesso `cov` / `par` / `gap` della
   matrice), e in `PIANO_STUDIO.md` la tabella "Dove si studia"
8. Aggiorna la serie audio: scrivi o aggiorna il copione del concetto
   toccato in `audiolibri/copioni/`, lancia `build_quiz.py` (nuovi item)
   e `build_audio.py` (rigenera solo ciò che è cambiato), lancia
   `inject_blueprint.py`; carica i soli `.mp4` cambiati nella GitHub
   Release (`gh release upload audio-v1 <file> --clobber`) e, se usi
   l'Artifact, passali nel parametro `files` della ripubblicazione
