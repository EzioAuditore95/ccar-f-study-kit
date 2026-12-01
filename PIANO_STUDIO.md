# Piano di studio — CCAR-F

Un piano-modello per arrivare all'esame **Claude Certified Architect –
Foundations** coprendo tutti i 30 Task Statement della guida ufficiale
(`exam-guide.pdf`, da scaricare a parte: vedi il `README.md`).

Il piano è nato dal percorso reale con cui è stato costruito questo
repository, ripulito delle date: le sessioni sono numerate, e il ritmo lo
scegli tu (vedi §4). La versione visuale, con le spunte salvate nel tuo
browser, è la parte **"Piano di studio"** (`#piano`) di
`blueprint-agentico.html`.

---

## 1. Dove si studia ogni Task Statement

Ogni Task Statement della guida ha almeno un task di codice o una sezione
di teoria, e almeno un item di verifica nel blueprint. La copertura
obiettivo per obiettivo è in [`docs/GAP_ANALYSIS.md`](docs/GAP_ANALYSIS.md).

### Domain 1 — Agentic Architecture & Orchestration (27%)

| TS | Argomento | Dove si studia |
|---|---|---|
| 1.1 | Cicli agentici e `stop_reason` | `stop_reason/`, `hello-world/` |
| 1.2 | Coordinator-subagente, hub-and-spoke | `coordinator_agent_basic/`, `narrow_task_decomposition/` |
| 1.3 | Invocazione, contesto, spawning | `research_pipeline_provenance/`, `multi_agent_orchestration_parallel/` |
| 1.4 | Enforcement e handoff | `support_agent_escalation/` |
| 1.5 | Hook per intercettazione e normalizzazione | `support_agent_escalation/` |
| 1.6 | Strategie di decomposizione | `narrow_task_decomposition/`, `dynamic_selection/` |
| 1.7 | Sessioni: resume e fork | `research_pipeline_provenance/` |

### Domain 2 — Tool Design & MCP Integration (18%)

| TS | Argomento | Dove si studia |
|---|---|---|
| 2.1 | Descrizioni che differenziano tool simili | `support_agent_escalation/` |
| 2.2 | Errori strutturati | `support_agent_escalation/` |
| 2.3 | Distribuzione tool e `tool_choice` | `support_agent_escalation/`, `coordinator_agent_basic/` |
| 2.4 | Server MCP, `.mcp.json`, risorse | `claude_code_team_config/` |
| 2.5 | Tool built-in (Grep, Glob, Read, Edit) | `claude_code_team_config/`, `hello-world/` |

### Domain 3 — Claude Code Configuration & Workflows (20%)

| TS | Argomento | Dove si studia |
|---|---|---|
| 3.1 | Gerarchia CLAUDE.md e `@import` | `claude_code_team_config/` |
| 3.2 | Slash command e skill | `claude_code_team_config/` |
| 3.3 | Regole per path con glob | `claude_code_team_config/` |
| 3.4 | Plan mode vs esecuzione diretta | `claude_code_team_config/` |
| 3.5 | Refinement iterativo | `claude_code_team_config/` (solo teoria e item) |
| 3.6 | Claude Code in CI/CD | `ci_code_review/` |

### Domain 4 — Prompt Engineering & Structured Output (20%)

| TS | Argomento | Dove si studia |
|---|---|---|
| 4.1 | Criteri espliciti contro i falsi positivi | `ci_code_review/` |
| 4.2 | Few-shot per i casi ambigui | `structured_extraction_pipeline/` |
| 4.3 | Output strutturato con schemi JSON | `decision_making/`, `structured_extraction_pipeline/` |
| 4.4 | Validazione, retry, feedback | `structured_extraction_pipeline/` |
| 4.5 | Message Batches API | `structured_extraction_pipeline/` |
| 4.6 | Review multi-istanza e multi-pass | `ci_code_review/` |

### Domain 5 — Context Management & Reliability (15%)

| TS | Argomento | Dove si studia |
|---|---|---|
| 5.1 | Contesto su interazioni lunghe, «case facts» | `research_pipeline_provenance/` |
| 5.2 | Escalation e ambiguità | `support_agent_escalation/` |
| 5.3 | Propagazione errori fra agenti | `research_pipeline_provenance/` |
| 5.4 | Contesto su codebase grandi | `claude_code_team_config/` |
| 5.5 | Revisione umana e confidence | `structured_extraction_pipeline/` |
| 5.6 | Provenienza e conflitti fra fonti | `research_pipeline_provenance/` |

## 2. I task più ricchi, legati agli esercizi della guida

I cinque task più grandi seguono i **Preparation Exercises** (§8) e gli
**scenari** (§5) della guida: pochi task ricchi invece di uno per Task
Statement.

| Task | Cartella | Base nella guida | TS | Implementazione |
|---|---|---|---|---|
| T7 | `support_agent_escalation/` | Esercizio 1 · Scenario 1 | 1.4, 1.5, 2.1, 2.2, 2.3, 5.2 | SDK + `_raw_api` |
| T8 | `claude_code_team_config/` | Esercizio 2 · Scenari 2 e 4 | 2.4, 2.5, 3.1–3.5, 5.4 | solo file `.claude/` (si configura Claude Code, non si scrive un ciclo) |
| T9 | `structured_extraction_pipeline/` | Esercizio 3 · Scenario 6 | 4.2, 4.3, 4.4, 4.5, 5.5 | SDK + `_raw_api`; il batch solo raw (l'SDK non ha i Batches) |
| T10 | `research_pipeline_provenance/` | Esercizio 4 · Scenario 3 | 1.3, 1.7, 5.1, 5.3, 5.6 | SDK + `_raw_api` |
| T11 | `ci_code_review/` | Scenario 5 | 3.6, 4.1, 4.6 | script CLI `claude -p` |

**Nota pratica.** I gemelli `_raw_api` e la Message Batches API richiedono
`ANTHROPIC_API_KEY`. Senza la chiave puoi comunque leggere il codice, i log
già salvati in `<task>/logs/` e lanciare i test, che usano client mockati.

## 3. Com'è fatta una sessione da 60 minuti

| Minuti | Attività |
|---|---|
| 10' | Leggere nella guida (§6) *Knowledge of* e *Skills in* dei TS della sessione |
| 20' | Le sezioni del blueprint della sessione (concetti `#cNN`) |
| 20' | Il `CONCETTI.md` dei task collegati, con il codice aperto accanto (e, se hai una chiave, un'esecuzione) |
| 10' | Quiz del blueprint sui blocchi di quei task: leggere i razionali anche delle risposte giuste |

Niente quiz a freddo, tranne la diagnostica iniziale: si parte dalla
teoria. Gli item sbagliati si segnano e si rifanno a fine sessione.

## 4. Il calendario

Otto sessioni più l'esame. Due ritmi possibili:

- **compatto** (circa 10 giorni): una sessione al giorno, le due prove
  complete nel weekend;
- **disteso** (circa 3 settimane): tre sessioni a settimana più un giorno
  di recupero.

Prenota l'esame dopo la sessione 1, quando sai da dove parti: in genere la
data si può spostare senza costi fino a 24 ore prima (verifica le
condizioni attuali del fornitore d'esame).

### Fase 1 — diagnostica

- [ ] **S1 · Diagnostica a freddo** — le 12 sample question della guida
  (§9) e una simulazione da 12 item del blueprint, senza teoria prima.
  Annota il punteggio per dominio: è la tua baseline. *(tutti i TS)*

### Fase 2 — teoria in ordine (concetti 01 → 14)

- [ ] **S2 · Fondamenti, concetti 01–06** — briefing d'esame, ciclo
  agentico e `stop_reason`, tool, output strutturato, chi decide,
  coordinator-subagente, decompose → route → aggregate. `CONCETTI.md` di
  `stop_reason`, `hello-world`, `decision_making`,
  `coordinator_agent_basic`, `multi_agent_orchestration_parallel`,
  `narrow_task_decomposition`, `dynamic_selection`; poi i loro blocchi di
  quiz. *(1.1, 1.2, 1.3, 1.6, 2.1, 2.3, 2.5, 4.3)*
- [ ] **S3 · Garanzie e Claude Code, concetti 07–11** — sicurezza e
  permessi, affidabilità del modello, SDK vs API raw, Python/asyncio
  (veloce), configurare Claude Code. `CONCETTI.md` di
  `claude_code_team_config` e `ci_code_review`; poi i blocchi `tc` e `ci`.
  *(1.4, 1.5, 2.4, 3.1-3.6, 4.1, 4.6, 5.4)*
- [ ] **S4 · Produzione e affidabilità, concetti 12–14** — garanzie fra
  modello e tool, estrazione a strati, informazione nei passaggi fra
  agenti; poi gli scenari ufficiali e le cinque famiglie di distrattore.
  `CONCETTI.md` di `support_agent_escalation`,
  `structured_extraction_pipeline` e `research_pipeline_provenance`; poi
  i blocchi `se`, `ex`, `rp`. *(1.7, 2.2, 4.2, 4.4, 4.5, 5.1, 5.2, 5.3,
  5.5, 5.6)*

### Fase 3 — prove complete

- [ ] **S5 · Prova completa 1** — 60 item in 120 minuti, in un colpo
  solo, con 15 item inediti. Annota il punteggio per dominio.
- [ ] **S6 · Errori della prova 1** — solo gli item sbagliati: per
  ciascuno, quale famiglia di distrattore ha funzionato e quale sezione di
  `CONCETTI.md` lo spiega.
- [ ] **S7 · Prova completa 2** — altri 15 inediti. Poi gli errori, e il
  confronto con la prova 1 e con la diagnostica.
- [ ] **S8 · Ripasso finale** — il giorno prima dell'esame: briefing,
  esercizio sui distrattori, gli errori segnati. Niente item nuovi.
- [ ] **★ ESAME** — 30' di ripasso leggero al mattino.

### Ascolto abbinato

La serie audio (parte "Ascolta" del blueprint, file nella GitHub Release)
è il dossier riletto ad alta voce: si usa nei tempi morti, non al posto
della sessione. Regola: **niente quiz audio (18–36) nelle 24 ore prima di
una prova completa**: le prove estraggono anche item di studio, e
riascoltarli gonfierebbe il punteggio.

| Sessione | Prima | Dopo / nei tempi morti |
|---|---|---|
| S2 | 01 briefing | 03–08 e quiz audio 18–23, 36 |
| S3 | — | 09–13 e quiz audio 24–28 |
| S4 | — | 14–17, 02, 37; quiz audio 29–35 solo se la prova 1 non è il giorno dopo |
| S5 | 01 briefing, 37 ripasso distrattori | niente quiz audio se la prova 2 è il giorno dopo |
| S7 | 01 briefing | quiz audio dei domini più deboli nelle due prove |
| S8 / esame | 37 ripasso distrattori (8′) | — |

**Le prove complete.** Nel blueprint, parte "Esame simulato": "Prova
completa 1" e "Prova completa 2". Ognuna estrae 60 item ripartiti come i
domini d'esame (16 · 11 · 12 · 12 · 9): prima i 15 inediti di quella prova,
poi item mai risolti nella vista di studio, poi il resto. Gli inediti non
compaiono nella vista di studio: **non vanno letti nel sorgente** del
blueprint prima della prova. La soglia di riferimento è il 72% (cut score
720/1000).

## 5. Regole di slittamento

- **Una sessione di teoria persa** si recupera prima della prova 1, non
  dopo: le prove misurano poco se la teoria non è stata fatta.
- **Le prove complete non si saltano.** Se ne salta una, sposta l'esame
  e fai la prova nel tempo guadagnato.
- **Soglia d'allarme:** sotto il 65% nella prova 1, la sessione S6 si
  concentra sul dominio più basso invece che su tutti gli errori, e
  conviene valutare di spostare l'esame di una settimana.
- **Niente materiale nuovo nelle ultime 48 ore:** se una prova rivela un
  item sbagliato, si corregge quell'item (e si apre una issue sul repo!)
  e basta.
