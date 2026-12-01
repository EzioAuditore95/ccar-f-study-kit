# CCAR-F Study Kit — Claude Certified Architect – Foundations

> **English summary.** A hands-on, unofficial study kit for the *Claude
> Certified Architect – Foundations* (CCAR-F) exam. Twelve runnable tasks
> cover all 30 Task Statements of the official exam guide, most of them
> implemented twice (Claude Agent SDK **and** raw Anthropic API). On top of
> them: an interactive study dossier with 152 practice items, a timed
> 60-item mock exam, a coverage matrix, a study plan and a 6-hour audio
> series. **All study material is written in Italian.**

Un kit di preparazione **pratico** all'esame *Claude Certified Architect –
Foundations* (CCAR-F): ogni concetto si impara costruendo ed eseguendo un
esempio di codice reale, non solo leggendo teoria.

> **Progetto non ufficiale.** Non è affiliato né approvato da Anthropic. Gli
> item di verifica sono scritti per lo studio, sul modello delle sample
> question della guida: **non sono domande reali d'esame**. Per formato,
> regole e iscrizione fa fede solo il materiale ufficiale.

## Cosa trovi qui

| | Cosa | Dove |
|---|---|---|
| 🧭 | **Blueprint agentico**: il dossier interattivo. Briefing d'esame e anatomia dei distrattori, 14 concetti trasversali con snippet SDK/raw affiancati, 152 item di studio, esame simulato (anche prove complete da 60 item in 120 minuti), matrice di copertura dei 30 Task Statement, piano di studio, player audio | [online su GitHub Pages](https://ezioauditore95.github.io/ccar-f-study-kit/) · [`blueprint-agentico.html`](blueprint-agentico.html) |
| 🧪 | **12 task eseguibili**, ciascuno con il proprio `CONCETTI.md` didattico e commenti nel codice che rimandano alle sue sezioni | le cartelle qui sotto |
| 📚 | **Indice dei concetti**: un riassunto per task, con link all'approfondimento | [`CONCETTI.md`](CONCETTI.md) |
| 🗓️ | **Piano di studio** in otto sessioni da un'ora | [`PIANO_STUDIO.md`](PIANO_STUDIO.md) |
| 📊 | **Gap analysis**: i 240 obiettivi della guida, uno per uno, contro codice, teoria e item | [`docs/GAP_ANALYSIS.md`](docs/GAP_ANALYSIS.md) |
| 🎧 | **Serie audio** (38 episodi, ~6 ore): il dossier riletto ad alta voce, più tutti gli item di studio | dal blueprint, o dalla [Release `audio-v1`](https://github.com/EzioAuditore95/ccar-f-study-kit/releases/tag/audio-v1) · [`audiolibri/`](audiolibri/README.md) |

## I cinque domini d'esame

| Dominio | Peso |
|---|---|
| 1. Agentic Architecture & Orchestration | 27% |
| 2. Tool Design & MCP Integration | 18% |
| 3. Claude Code Configuration & Workflows | 20% |
| 4. Prompt Engineering & Structured Output | 20% |
| 5. Context Management & Reliability | 15% |

## I task

Quando il concetto lo consente, ogni task risolve lo stesso problema due
volte: con il **Claude Agent SDK** (`query()`, il motore gestisce il ciclo)
e con l'**API Anthropic grezza** (script `*_raw_api.py`, ciclo agentico
scritto a mano). Il confronto fra le due versioni è spiegato nel
`CONCETTI.md` del task.

| Task | Di cosa parla | Task Statement |
|---|---|---|
| [`stop_reason/`](stop_reason/CONCETTI.md) | Tool use (meteo) e come `stop_reason` guida il ciclo agentico | 1.1 |
| [`hello-world/`](hello-world/CONCETTI.md) | Agente minimo che trova e corregge un bug con i soli tool built-in | 1.1, 2.5 |
| [`decision_making/`](decision_making/CONCETTI.md) | Routing deterministico nel codice contro decisione lasciata al modello | 1.1, 4.3 |
| [`coordinator_agent_basic/`](coordinator_agent_basic/CONCETTI.md) | Coordinator che delega a subagenti specializzati | 1.2, 1.3, 2.3 |
| [`multi_agent_orchestration_parallel/`](multi_agent_orchestration_parallel/CONCETTI.md) | Decomposizione, routing a uno o più agenti in parallelo, aggregazione | 1.2, 1.3 |
| [`narrow_task_decomposition/`](narrow_task_decomposition/CONCETTI.md) | Hub-and-spoke: decomposizione troppo stretta contro ottimale | 1.2, 1.6 |
| [`dynamic_selection/`](dynamic_selection/CONCETTI.md) | Scegliere quale pipeline lanciare per un input, con output strutturato | 1.6 |
| [`support_agent_escalation/`](support_agent_escalation/CONCETTI.md) | Agente di supporto: hook, errori strutturati, escalation a un umano (scenario 1) | 1.4, 1.5, 2.1–2.3, 5.2 |
| [`claude_code_team_config/`](claude_code_team_config/CONCETTI.md) | Configurare Claude Code per un team: CLAUDE.md, rules, skill, MCP (scenari 2 e 4) | 2.4, 2.5, 3.1–3.5, 5.4 |
| [`structured_extraction_pipeline/`](structured_extraction_pipeline/CONCETTI.md) | Estrazione strutturata, validazione e retry, Message Batches API (scenario 6) | 4.2–4.5, 5.5 |
| [`research_pipeline_provenance/`](research_pipeline_provenance/CONCETTI.md) | Ricerca multi-agente con provenienza delle fonti, errori e sessioni (scenario 3) | 1.3, 1.7, 5.1, 5.3, 5.6 |
| [`ci_code_review/`](ci_code_review/CONCETTI.md) | Claude Code in CI: `claude -p`, output JSON, review multi-pass (scenario 5) | 3.6, 4.1, 4.6 |

## Come studiare

1. **Scarica la guida ufficiale** dell'esame (vedi sotto) e leggi la
   struttura dei domini.
2. Apri il **[blueprint](https://ezioauditore95.github.io/ccar-f-study-kit/)**
   e fai la diagnostica a freddo (sessione S1 del piano).
3. Segui il **[piano di studio](PIANO_STUDIO.md)**: per ogni sessione, le
   sezioni del blueprint → il `CONCETTI.md` dei task con il codice aperto
   accanto → i quiz di quei task, leggendo i razionali anche delle
   risposte giuste.
4. Chiudi con le due **prove complete** da 60 item: ognuna usa 15 item
   inediti che non compaiono nella vista di studio. Non cercarli nel
   sorgente della pagina prima della prova.
5. Nei tempi morti, la **serie audio**.

Le spunte del piano, gli item risolti e gli episodi ascoltati restano
salvati nel tuo browser (`localStorage`).

## La guida ufficiale d'esame

Il materiale cita spesso `exam-guide.pdf`: è la guida ufficiale *Claude
Certified Architect – Foundations* (v1.0, luglio 2026), di Anthropic. **Non
è inclusa nel repository**: scaricala dalla pagina ufficiale della
certificazione e salvala alla root del repo come `exam-guide.pdf` (il file
è già in `.gitignore`). I riferimenti come "§6" o "sample question 7"
puntano alle sezioni di quella guida.

## Eseguire il codice

Requisiti: **Python 3.10+**, e per gli script SDK la CLI di Claude Code
(il Claude Agent SDK la usa come motore).

```bash
git clone https://github.com/EzioAuditore95/ccar-f-study-kit.git
cd ccar-f-study-kit
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt       # oppure il requirements.txt di un singolo task
```

**Autenticazione.**

- Script **SDK** (`main.py`, `agent.py`, ...): usano le credenziali già
  configurate per Claude Code (login della CLI `claude`) oppure la
  variabile `ANTHROPIC_API_KEY`.
- Script **`*_raw_api.py`**: chiamano direttamente l'API Anthropic e
  richiedono `export ANTHROPIC_API_KEY=...`.

> ⚠️ Gli script fanno chiamate reali al modello e **consumano credito
> API**. I log di esecuzioni già fatte sono salvati in `<task>/logs/`:
> puoi studiare l'output senza spendere nulla.

**Test offline** (nessuna chiamata a Claude, client finti): si lanciano
dalla cartella del task.

```bash
cd support_agent_escalation && python test_support_backend.py
```

Ogni task ha un `README.md` con i comandi specifici.

## Struttura del repository

```
.
├── README.md                  questo file
├── CONCETTI.md                indice dei concetti, un riassunto per task
├── PIANO_STUDIO.md            piano di studio in otto sessioni
├── blueprint-agentico.html    il dossier interattivo (anche su GitHub Pages)
├── CLAUDE.md                  istruzioni di progetto per Claude Code (esempio reale, dominio 3)
├── docs/GAP_ANALYSIS.md       copertura dei 240 obiettivi della guida
├── audiolibri/                generazione della serie audio (copioni, script)
├── shared/                    logger comuni ai task
└── <task>/                    un task: codice SDK e *_raw_api, CONCETTI.md, README, logs/
```

Il repository è stato costruito lavorando con Claude Code: `CLAUDE.md`
contiene le convenzioni che ha seguito (struttura di ogni task, doppia
implementazione, formato degli item). È anche un esempio concreto di
configurazione di progetto, che è materia d'esame (dominio 3).

## Contribuire

Hai trovato un item ambiguo, una risposta discutibile o un errore nella
teoria? Apri una **issue**: è il contributo più utile. Per proporre
modifiche, leggi [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Licenza

- Codice: [MIT](LICENSE).
- Materiale didattico (`CONCETTI.md`, blueprint, item, copioni e audio):
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.it), puoi
  riusarlo e adattarlo citando la fonte.

La guida ufficiale d'esame e i marchi *Claude* e *Anthropic* appartengono
ad Anthropic.
