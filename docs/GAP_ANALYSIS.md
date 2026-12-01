# Gap analysis — materiale di studio contro la guida CCAR-F

> **Cos'è questo documento.** È l'analisi con cui il materiale del
> repository è stato confrontato, obiettivo per obiettivo, con la guida
> ufficiale CCAR-F (i 240 obiettivi *Knowledge of* / *Skills in* dei 30
> Task Statement). Serve a capire **quanto e come** è coperto ogni
> obiettivo: da codice eseguito, da teoria, da item di verifica. Le date e i
> "pacchetti di sessione" che compaiono sotto sono la cronologia di come il
> materiale è stato costruito; i riferimenti a `PIANO_STUDIO.md` puntano al
> calendario originale, oggi sostituito da un piano-modello senza date.


Analisi del 04/11/2026, aggiornata dopo la chiusura dei pacchetti delle sessioni #2, #3 e #4 (§8.1) e ricalcolata obiettivo per obiettivo il 24/11 sui 152 item attuali. Riferimento: `exam-guide.pdf` (Claude Certified Architect – Foundations, v1.0, luglio 2026), §5 scenari, §6 obiettivi, §8 esercizi, §9 sample question, §17 appendice. Materiale analizzato: i 12 task del repository (codice, README, log, test), i 12 `CONCETTI.md` locali e i 91 item della banca quiz di `blueprint-agentico.html`.

Le affermazioni tecniche del materiale sono state verificate anche contro la documentazione ufficiale attuale di Claude Code, Agent SDK e Claude API (§6).

---

## 0. Sintesi

> **Revisione completa del 23-24/11/2026.** Quattro revisori indipendenti (D1, D2+D3, D4+D5, banca e documenti) hanno riletto il materiale contro la guida. Risultati e correzioni:
> - **Banca:** la risposta corretta era l'opzione più lunga nel 91% degli item di studio e nel 93% degli inediti. Tutte le opzioni sono state riscritte a lunghezza pari: oggi la corretta è la più lunga nel 24% degli item di studio e nel 16% degli inediti, cioè circa quanto il caso (25%). 22 inediti su 30 ripetevano scenari di studio: sono stati riscritti da zero, e ora sono codificati in base64 nel sorgente.
> - **Teoria corretta in quattro punti che portavano a sbagliare:** skill scelte anche da Claude, non solo invocate (tc §4, §6, sample Q6); `Task` in `allowedTools` del coordinator (co §6, 1.3-K1); confidenza per finding valida per instradare dopo una calibrazione (ci §9, 4.6-S3); finestre batch di 4 ore (ex §5, 4.5-S2). Aggiunti strict mode (ex §1), misure informali (ex §3), few-shot per i test (ci §10), Explore (tc §9), precisione per categoria (ci §7). La nota sui "400" di `tool_choice` è stata ridotta a nota pratica non verificata.
> - **16 item nuovi** (banca a 148) su obiettivi che avevano item solo a parole: 1.4-S1 (sample Q1), 2.2-S2, 2.2-S3, 1.7 (×2), 1.3-K1, 1.3-S4, 2.4-K3, 2.4-K4, 3.3, 3.4, 4.1, 4.2-K2, 4.2-K4, 4.3 strict, 4.6-S3. Riclassificati `rp10`→1.7, `hw4`→2.3, `co1`→2.3, `nt8`→1.3, `dm3` e `ma4`→"-".
> - **Sovrastime trovate:** diversi punteggi Q contavano item etichettati su un altro TS (es. 1.7-K4 su `rp10`, 1.6-K2 su `ci7`, 1.4-K3 su `se4`), oppure obiettivi toccati solo di sfuggita (3.2-K2, 4.2-K2, 4.2-K4, 4.6).
> - **Ricalcolo obiettivo per obiettivo (24/11).** Le 240 righe sono state rilette contro i 148 item di allora, con una regola esplicita: un item conta ● anche se è etichettato su un altro TS, purché la sua risposta corretta dipenda proprio da quella sfumatura. Se l'obiettivo compare solo in un distrattore o di lato, conta ◐. I file, le funzioni e le 286 sezioni di teoria citati sono stati verificati con uno script: esistono tutti.
>   - **Salgono 11 obiettivi**, chiusi dagli item nuovi: 1.3-S4 (`rp22`), 1.4-S1 (`se18`), 2.2-S2 (`se19`), 2.2-S3 e 5.3-S3 (`rp19`), 2.3-K2 (`co1`, `se15`), 2.4-K3 (`tc26`), 2.4-K4 e 2.4-S5 (`tc25`), 4.2-K4 (`ex17`), 4.3-K1 (`ex16`). Sale anche 4.6-S3, che con la tabella di ci §9 e `ci14` passa da 1 a 2,5.
>   - **Scendono 2 obiettivi:** 1.6-K2, perché `ci7` misura quando passare al multi-pass e non il prompt chaining in sé, e 4.1-K2, perché «sii conservativo» compare solo come distrattore.
>   - **Confermate** le altre sovrastime segnalate: 1.7-K4 (oggi `rp20` è su 1.7), 1.4-K3 (`se4` misura l'handoff strutturato nella seconda risposta), 3.2-K2 (`tc3` e `tc4` misurano i campi del frontmatter), 4.2-K2 (`ci13` è sui gap di copertura per branch).
>   - **Risultato del ricalcolo:** copertura pesata 94,8% (era 93,9%). Restavano senza item 1.2-S2 e 4.3-S6, e mezzo punto sotto 1.6-K2 e 4.1-K2.
>   - **Gap chiusi lo stesso giorno** con quattro item (banca a 152): `rp23` (1.2-S2, partizione dello scope), `ex18` (4.3-S6, regole di formato accanto allo schema), `ci16` (1.6-K2, catena fissa per file più integrazione), `ci17` (4.1-K2, «sii conservativo» contro criteri espliciti). Copertura pesata **95,3%**: pieni 194, a 2-2,5 46, nessuno sotto 2. Oggi ogni obiettivo ha almeno un item centrato. Resta parziale solo 3.5 (81%): manca il codice, non gli item.
> - **Verifica della teoria (24/11).** Circa novanta sfumature degli obiettivi sono state cercate nei dodici `CONCETTI.md`, e le sezioni con riscontro debole sono state rilette per intero. Nessun errore trovato; otto aggiunte brevi dove la guida nomina un dettaglio che la teoria non diceva: memoria non condivisa fra invocazioni (rp §1, 1.3-K2), codici di stato numerici (se §5, 1.5-S1), esempi di richieste nelle descrizioni (se §1, 2.1-K2), perché i tool fuori ruolo vengono usati male (se §1ter, 2.3-K2: da 2,5 a 3), esempi di cataloghi come risorse e menzioni `@` (tc §8, 2.4-K4), comprensione incrementale con gli import (tc §12, 2.5-S4), sezione di metodo contro dettagli sparsi (ex §3, 4.2-S4), dati strutturati con punteggio di rilevanza invece di testo verboso (rp §3, 5.1-S6). Copertura pesata **95,4%**.
> - **Secondo giro sulla teoria (24/11), con le 12 sample question.** Per ogni sample question si è controllato che la teoria spieghi non solo la risposta corretta ma il motivo di ogni distrattore. Mancavano cinque spiegazioni, ora aggiunte: Q1-D, il classificatore di routing decide quali tool sono disponibili e non l'ordine (se §3); Q2, few-shot, routing a parole chiave e consolidamento come «primo passo» (se §1); Q5, le tre varianti di esecuzione diretta (tc §9); Q9-B/D, verifiche accumulate e cache speculativa (se §1ter); Q12-B/C/D, finestra più ampia, PR più piccole e consenso fra passate (ci §4). Controllo di coerenza fra i file sui punti corretti il 23/11 (skill, `allowedTools`, finestre batch, confidenza, «troppo stretta»): un solo residuo, nel concetto centrale di tc (skill «solo se invocato»), corretto. La copertura non cambia.
> - **Terzo giro sulla teoria (24/11): i sei scenari e i quattro esercizi della guida.** Gli scenari 1, 2, 5 e 6 e gli esercizi sono coperti. Mancavano due cornici, ora aggiunte: i **quattro ruoli** dello scenario 3 (ricerca web, analisi documenti, sintesi, report), con input, tool e output di ciascuno (rp §1bis); una **mappa dello scenario 4** (Developer Productivity), che collega esplorazione, legacy, boilerplate e task ripetitivi ai concetti già spiegati, con la trappola di `setting_sources` nell'SDK (hw §2bis). La copertura non cambia.
>
> **Aggiornamento del 23/11/2026 (rifiniture).** I quattro obiettivi rimasti a 1,5/3 (1.4-S2, 2.3-S2, 4.2-S4, 4.2-S5) hanno ora un item regolare (`se16`, `se17`, `ex14`, `ex15`) e passano a 2,5: copertura pesata **93,9%**, 2.3 e 4.2 diventano *coperti*. Banca a 132 item. Annotate nei `CONCETTI.md` anche le correzioni U4, U5, U6, U9, U10 (§6.2). Distribuzione oggi: **184** pieni, **55** a 2-2,5, **1** a 1-1,5, **0** sotto 1. Resta parziale solo 3.5 (81%).
>
> **Aggiornamento del 16/11/2026 (sprint prima del lock-in).** Chiusi in teoria e item i pacchetti delle sessioni #5-#9 (§8.1): copertura pesata da 85,2% a **93,3%**. Nessun codice nuovo: gli obiettivi *Skills in* chiusi solo con teoria e item valgono 2 su 3, e restano sotto il pieno per scelta. Gli item della banca passano da 107 a 128, più 30 item inediti riservati alle due simulazioni complete (non contano nei punteggi). La lista dei "dieci gap più pesanti" qui sotto è quella del 05/11: sono tutti chiusi in teoria e item, tranne 1.4-S2 (solo teoria). Distribuzione oggi: **184** pieni, **51** a 2-2,5, **5** a 1-1,5, **0** sotto 1.

**Copertura pesata sul peso d'esame: 95,4%**, ricalcolata obiettivo per obiettivo il 24/11, con gli ultimi gap chiusi e la teoria rivista (94,8% dopo il ricalcolo, 93,9% al 23/11, 93,3% al 16/11, 85,2% al 05/11). È calcolata sui 240 obiettivi della guida. Fino al 04/11 il blueprint dichiarava "≈95%", calcolato per Task Statement intero; dal 05/11 mostra questi stessi numeri (§7).

| Dominio | Peso | Obiettivi | Copertura | Coperti pienamente (3/3) | Sotto 1,5/3 |
|---|---|---|---|---|---|
| 1 · Agentic Architecture & Orchestration | 27% | 48 | **97%** | 42 | 0 |
| 2 · Tool Design & MCP Integration | 18% | 43 | **94%** | 32 | 0 |
| 3 · Claude Code Configuration & Workflows | 20% | 49 | **94%** | 38 | 0 |
| 4 · Prompt Engineering & Structured Output | 20% | 47 | **93%** | 32 | 0 |
| 5 · Context Management & Reliability | 15% | 53 | **99%** | 51 | 0 |
| **Totale** | 100% | 240 | **95,4%** (pesata) | 195 | 0 |

Distribuzione dei 240 obiettivi: **195** pieni (3), **45** a 2-2,5, **0** a 1-1,5, **0** a 0-0,5.

**Per Task Statement** (stato: coperto ≥ 85%, parziale 50-84%, scoperto < 50%):

| TS | Argomento | Obiettivi | Copertura | Stato | Cartelle principali |
|---|---|---|---|---|---|
| 1.1 | Cicli agentici e `stop_reason` | 6 | 100% | coperto | `stop_reason`, `decision_making`, `hello-world` |
| 1.2 | Coordinator-subagente, hub-and-spoke | 8 | 96% | coperto | `multi_agent_orchestration_parallel`, `coordinator_agent_basic`, `narrow_task_decomposition` |
| 1.3 | Invocazione dei subagenti, contesto, spawning | 8 | 96% | coperto | `research_pipeline_provenance`, `coordinator_agent_basic`, `multi_agent_orchestration_parallel` |
| 1.4 | Workflow multi-step con enforcement e handoff | 6 | 97% | coperto | `support_agent_escalation` |
| 1.5 | Hook per intercettare e normalizzare | 6 | 100% | coperto | `support_agent_escalation`, `research_pipeline_provenance`, `coordinator_agent_basic` |
| 1.6 | Strategie di decomposizione | 6 | 92% | coperto | `ci_code_review`, `narrow_task_decomposition`, `dynamic_selection` |
| 1.7 | Sessioni: ripresa e fork | 8 | 100% | coperto | `research_pipeline_provenance` |
| 2.1 | Descrizioni che differenziano i tool | 8 | 92% | coperto | `support_agent_escalation`, `decision_making` |
| 2.2 | Errori strutturati nei tool MCP | 8 | 100% | coperto | `support_agent_escalation`, `stop_reason`, `research_pipeline_provenance` |
| 2.3 | Distribuzione dei tool e `tool_choice` | 9 | 91% | coperto | `coordinator_agent_basic`, `decision_making`, `research_pipeline_provenance` |
| 2.4 | Server MCP in Claude Code e negli agenti | 9 | 96% | coperto | `claude_code_team_config` |
| 2.5 | Tool built-in (Read, Write, Edit, Bash, Grep, Glob) | 9 | 93% | coperto | `claude_code_team_config`, `hello-world` |
| 3.1 | Gerarchia di CLAUDE.md, `@import`, rules | 8 | 100% | coperto | `claude_code_team_config` |
| 3.2 | Slash command e skill | 9 | 96% | coperto | `claude_code_team_config` |
| 3.3 | Regole per path con glob | 6 | 100% | coperto | `claude_code_team_config` |
| 3.4 | Plan mode o esecuzione diretta | 8 | 96% | coperto | `claude_code_team_config` |
| 3.5 | Raffinamento iterativo | 9 | 81% | parziale | `claude_code_team_config` |
| 3.6 | Claude Code in CI/CD | 9 | 93% | coperto | `ci_code_review` |
| 4.1 | Criteri espliciti contro i falsi positivi | 6 | 94% | coperto | `ci_code_review` |
| 4.2 | Few-shot | 9 | 89% | coperto | `structured_extraction_pipeline`, `support_agent_escalation`, `coordinator_agent_basic` |
| 4.3 | Output strutturato con tool use e schemi JSON | 10 | 92% | coperto | `structured_extraction_pipeline`, `decision_making` |
| 4.4 | Validazione, retry, feedback | 8 | 96% | coperto | `structured_extraction_pipeline` |
| 4.5 | Batch processing | 8 | 92% | coperto | `structured_extraction_pipeline` |
| 4.6 | Review multi-istanza e multi-pass | 6 | 94% | coperto | `ci_code_review`, `structured_extraction_pipeline` |
| 5.1 | Contesto nelle conversazioni lunghe | 10 | 100% | coperto | `research_pipeline_provenance`, `support_agent_escalation`, `stop_reason` |
| 5.2 | Escalation e ambiguità | 9 | 100% | coperto | `support_agent_escalation` |
| 5.3 | Propagazione degli errori fra agenti | 8 | 100% | coperto | `research_pipeline_provenance`, `support_agent_escalation` |
| 5.4 | Contesto su codebase grandi | 9 | 100% | coperto | `claude_code_team_config`, `research_pipeline_provenance` |
| 5.5 | Revisione umana e calibrazione della confidenza | 8 | 96% | coperto | `structured_extraction_pipeline` |
| 5.6 | Provenienza e incertezza nella sintesi | 9 | 100% | coperto | `research_pipeline_provenance` |

**I dieci gap più pesanti** (priorità = peso del dominio × punti mancanti):

1. **1.2-S3** · Loop di raffinamento: il coordinator valuta la sintesi, ri-delega sui buchi, ri-sintetizza (0/3)
2. **1.6-S3** · Task aperti ("aggiungi test a un legacy"): mappare, priorità, piano che si adatta (0/3)
3. **4.2-S2** · Few-shot che mostrano il formato (posizione, problema, severità, correzione) (0/3)
4. **1.4-S2** · Richieste multiple: scomporre, indagare **in parallelo** con contesto condiviso, sintesi unica (1/3)
5. **2.1-K4** · Il system prompt con parole chiave può creare associazioni involontarie con i tool (0/3)
6. **2.1-S4** · Rivedere il system prompt per istruzioni che scavalcano le descrizioni (0/3)
7. **2.5-S5** · Tracciare l'uso di una funzione attraverso moduli wrapper (nomi esportati, poi ricerca) (0/3)
8. **4.4-K3** · Feedback loop: campo `detected_pattern` per analizzare i finding scartati (0,5/3)
9. **4.4-S3** · Aggiungere `detected_pattern` ai finding per studiare i falsi positivi (0,5/3)
10. **1.2-K4** · Rischio di decomposizione troppo **stretta** → copertura incompleta di un tema ampio (1,5/3)

**Tre problemi di affidabilità** trovati dall'analisi (§6), **corretti il 04/11** (§8.0):

1. Due item della banca hanno una risposta "corretta" smentita dalla documentazione attuale: `sr2` (`stop_reason` su `AssistantMessage`) e `tc10` (default di `setting_sources`). In `tc4` la risposta segue la guida, ma oggi `allowed-tools` pre-approva i tool invece di limitarli. `ma4` si regge su un comportamento interno dell'SDK osservato, non documentato.
2. Il significato di "decomposizione troppo stretta" nel repository (troppo granulare) è diverso da quello della guida (copertura incompleta del tema). Sulla sample question 7 è una trappola concreta.
3. `allowed_tools` / `allowedTools` è descritto ovunque come "whitelist". Nella documentazione attuale pre-approva i tool, non li limita. All'esame vale la formulazione della guida, ma la distinzione va saputa.

---

## 1. Metodo e scala

**Unità di misura.** La guida (§6) scrive gli item d'esame contro gli obiettivi elencati sotto ogni Task Statement: 113 *Knowledge of* e 127 *Skills in*, 240 in tutto. Ogni obiettivo ha un id stabile: `1.1-K1` è il primo *Knowledge of* del TS 1.1, `1.1-S3` il terzo *Skills in*, nell'ordine della guida. Il testo originale si ritrova nella guida con lo stesso ordine.

**Tre livelli di evidenza**, ciascuno con un riferimento verificabile:

| Livello | Cosa conta | ● pieno (1) | ◐ parziale (0,5) |
|---|---|---|---|
| **C**, codice | L'obiettivo si osserva in un file del repo (file e funzione) | eseguito dal vivo, oppure verificato da test o client simulato | codice presente ma non eseguito, solo un commento, oppure il tema c'è ma senza la sfumatura dell'obiettivo |
| **T**, teoria | Spiegato in un `CONCETTI.md` locale (sezione) | spiegato | accennato in una riga, oppure solo il tema generale |
| **Q**, quiz | Un item della banca misura *quella* sfumatura | item centrato | l'obiettivo compare solo in un distrattore o di lato |

**Punteggio per obiettivo**, da 0 a 3: la somma dei tre livelli. Per gli obiettivi *Knowledge of* il codice non è necessario: teoria piena più quiz pieno valgono già 3. Copertura di un TS = punti / (3 × obiettivi). Copertura di dominio: idem sui suoi obiettivi. Copertura complessiva: media dei domini pesata con 27/18/20/20/15.

**Controlli fatti** con uno script, oltre alla lettura: tutti i 240 obiettivi sono presenti una sola volta; ogni file citato esiste e ogni funzione citata compare nel file; ogni id di item esiste nella banca.

**Limiti.**

- "Dal vivo" significa eseguito contro il modello, come riportato dai `CONCETTI.md`, dai README e dai log. Le versioni `_raw_api` non sono mai state eseguite contro l'API vera (manca `ANTHROPIC_API_KEY`): contano come verificate offline.
- Il punteggio misura la **presenza** del materiale, non quanto lo ricordi. La diagnostica del 04/11 (16/20) e le simulazioni del piano misurano l'altra metà.
- La scelta fra ● e ◐ è un giudizio, documentato riga per riga nella colonna "Cosa manca".

---

## 2. Obiettivi per dominio

Legenda: C codice · T teoria · Q quiz; ● pieno, ◐ parziale, ○ assente. Le abbreviazioni nei riferimenti sono le cartelle: `sr` stop_reason, `hw` hello-world, `dm` decision_making, `co` coordinator_agent_basic, `ma` multi_agent_orchestration_parallel, `nt` narrow_task_decomposition, `tc` claude_code_team_config, `ci` ci_code_review, `se` support_agent_escalation, `ex` structured_extraction_pipeline, `rp` research_pipeline_provenance, `ds` dynamic_selection.

### Domain 1 — Agentic Architecture & Orchestration (27%) · copertura 97%

#### 1.1 · Cicli agentici e `stop_reason` — 100% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 1.1-K1 | Ciclo di vita del loop: richiesta, `stop_reason`, esecuzione tool, risultato | `stop_reason`, `hello-world` | ● `sr/weather_example_raw_api.py::run` | ● sr §1, §3, §7 | ● `sr1` `sr3` | **3** | — |
| 1.1-K2 | I `tool_result` appesi alla storia per il turno successivo | `stop_reason` | ● `sr/weather_example_raw_api.py::run` (`messages.append`) | ● sr §9 | ● `sr3` | **3** | — |
| 1.1-K3 | Decisione guidata dal modello vs albero di decisione pre-configurato | `decision_making` | ● `dm/decision_tree.py::route` vs `model_driven_example.py::decide` | ● dm §14 | ● `dm1` | **3** | — |
| 1.1-S1 | Continuare su `tool_use`, terminare su `end_turn` | `stop_reason`, `decision_making` | ● `sr/weather_example_raw_api.py::run` | ● sr §7 | ● `sr1` | **3** | — |
| 1.1-S2 | Aggiungere i risultati dei tool al contesto fra iterazioni | `stop_reason`, `hello-world` | ● `sr/weather_example_raw_api.py::run` | ● sr §9, hw §8 | ● `sr3` | **3** | — |
| 1.1-S3 | Anti-pattern: parsing del testo, cap di iterazioni come criterio, testo come segnale di fine | `stop_reason`, `decision_making`, `coordinator_agent_basic` | ● `sr/...raw_api.py::run` (`for...else`), `co/main.py::decide` | ● sr §7, co §7 | ● `sr1` `co4` | **3** | — |

#### 1.2 · Coordinator-subagente, hub-and-spoke — 96% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 1.2-K1 | Hub-and-spoke: il coordinator gestisce comunicazione, errori, routing | `coordinator_agent_basic`, `narrow_task_decomposition` | ● `co/main.py`, `nt/optimal.py::route_and_screen` | ● co §1, nt intro | ● `co6` | **3** | — |
| 1.2-K2 | I subagenti hanno contesto isolato, non ereditano la storia | `coordinator_agent_basic`, `research_pipeline_provenance` | ● `rp/research.py::summarize` (controllo del prompt) | ● rp §1, co §9 | ● `nt6` `rp1` `co2` | **3** | — |
| 1.2-K3 | Ruolo del coordinator: decompone, delega, aggrega, sceglie i subagenti per complessità | `multi_agent_orchestration_parallel`, `narrow_task_decomposition` | ● `ma/main.py::decompose`, `route_and_execute`, `aggregate` | ● ma §1-6 | ● `ma1` `nt4` | **3** | — |
| 1.2-K4 | Rischio di decomposizione troppo **stretta** → copertura incompleta di un tema ampio | `multi_agent_orchestration_parallel` | ○ | ● rp §2bis, nt §17 | ● `rp18` | **3** | Sprint 16/11: teoria (copertura incompleta) e item. |
| 1.2-S1 | Selezione dinamica dei subagenti invece della pipeline completa | `multi_agent_orchestration_parallel`, `narrow_task_decomposition`, `dynamic_selection` | ● `ma/main.py::route_and_execute`, `nt/optimal.py::route_and_screen`, `ds/dynamic_selection.py::select_and_screen` | ● ma §4, nt §2, ds §1-3 | ● `nt1` `ds1` `ds2` | **3** | — |
| 1.2-S2 | Partizionare lo scope fra subagenti per evitare duplicazioni | `research_pipeline_provenance`, `multi_agent_orchestration_parallel` | ● `rp/research_backend.py` (4 sottotemi distinti) | ● rp §2bis | ● `rp23` | **3** | Chiuso il 24/11 con l'item `rp23`. |
| 1.2-S3 | Loop di raffinamento: il coordinator valuta la sintesi, ri-delega sui buchi, ri-sintetizza | — | ○ | ● rp §2bis, con snippet | ● `rp17` | **2** | Sprint 16/11: teoria e item; il loop non è nel codice eseguito. |
| 1.2-S4 | Tutta la comunicazione passa dal coordinator (osservabilità, errori) | `coordinator_agent_basic` | ● `co/main.py::_can_use_tool` | ● co §1, §6 | ● `co6` | **3** | — |

#### 1.3 · Invocazione dei subagenti, contesto, spawning — 96% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 1.3-K1 | Il tool `Task`/`Agent` per lo spawning; deve essere fra gli `allowedTools` | `coordinator_agent_basic`, `research_pipeline_provenance` | ● `co/main.py` (`allowed_tools=["Agent"]`), `rp/research.py` | ● co §5-6, rp §1 | ● `co3` `co7` `rp9` | **3** | Vedi §6: oggi `allowed_tools` pre-approva e non abilita. All'esame vale la formulazione della guida. |
| 1.3-K2 | Il contesto del subagente va passato esplicitamente nel prompt | `research_pipeline_provenance`, `coordinator_agent_basic` | ● `rp/research.py::summarize` | ● rp §1 | ● `rp1` `co2` | **3** | — |
| 1.3-K3 | `AgentDefinition`: descrizione, system prompt, restrizione dei tool | `coordinator_agent_basic`, `research_pipeline_provenance` | ● `co/main.py::SUBAGENTS` | ● co §3 | ◐ `co3` `nt9` | **2,5** | Nessun item mirato su `description` come criterio di scelta o su `tools` come restrizione del subagente. |
| 1.3-K4 | Sessioni in fork per esplorare approcci divergenti da una base comune | `research_pipeline_provenance` | ● `rp/sessions.py` (`fork_session=True`, dal vivo) | ● rp §7 | ● `rp4` | **3** | — |
| 1.3-S1 | Passare i risultati completi degli agenti precedenti al subagente | `research_pipeline_provenance` | ● `rp/research.py`, `rp/research_raw_api.py::run_synthesizer` | ● rp §1 | ● `rp1` `co2` | **3** | — |
| 1.3-S2 | Formati strutturati che separano contenuto e metadati (URL, documento, pagina) | `research_pipeline_provenance` | ● `rp/research_backend.py::RESEARCHER_PROMPT` | ● rp §3 | ● `co2` | **3** | — |
| 1.3-S3 | Subagenti paralleli: più chiamate `Task` nella **stessa** risposta | `research_pipeline_provenance`, `multi_agent_orchestration_parallel` | ● `rp/research_raw_api.py::run` (offline) | ● rp §2 | ● `rp2` `ma2` | **3** | Dal vivo con l'SDK il coordinator ha emesso le deleghe in risposte separate: il caso "stessa risposta" è provato solo offline. |
| 1.3-S4 | Prompt del coordinator con obiettivi e criteri di qualità, non procedure passo-passo | `narrow_task_decomposition` | ◐ `nt/coordinator_strong_prompt.py` (criteri, non procedure) | ● rp §2bis | ● `rp22` `nt8` | **2,5** | Ricalcolo 24/11: `rp22` misura obiettivi e criteri contro procedure passo-passo. Il codice resta parziale. |

#### 1.4 · Workflow multi-step con enforcement e handoff — 97% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 1.4-K1 | Enforcement programmatico (hook, prerequisiti) vs guida nel prompt | `support_agent_escalation` | ● `se/support_backend.py::check_prerequisite` | ● se §3-4 | ● `se18` `se4` `se7` | **3** | — |
| 1.4-K2 | Con requisiti deterministici, il prompt ha un tasso di errore non nullo | `support_agent_escalation` | ● `se/test_support_backend.py` (`test_without_controls_...`) | ● se §3-4 | ● `se18` `se7` | **3** | — |
| 1.4-K3 | Protocolli di handoff strutturato: dati cliente, causa, azione raccomandata | `support_agent_escalation` | ● `escalate_to_human` in `se/support_backend.py::TOOL_SPECS` (dal vivo) | ● se §6 | ● `se4` | **3** | — |
| 1.4-S1 | Prerequisiti che bloccano i tool a valle finché il cliente non è verificato | `support_agent_escalation` | ● `se/support_backend.py::check_prerequisite` (offline + dal vivo) | ● se §3 | ● `se18` | **3** | — |
| 1.4-S2 | Richieste multiple: scomporre, indagare **in parallelo** con contesto condiviso, sintesi unica | `support_agent_escalation` | ◐ scenario `multi` in `se/agent.py` (dal vivo, ma in sequenza) | ● se §8 | ● `se16` | **2,5** | Sprint 16/11: teoria; parallelismo non nel codice, item solo fra gli inediti; item regolare aggiunto il 23/11. |
| 1.4-S3 | Riepilogo di handoff (id cliente, causa, importo, azione) per chi non vede la conversazione | `support_agent_escalation` | ● `se/agent.py::report`, schema `escalate_to_human` | ● se §6 | ● `se4` | **3** | — |

#### 1.5 · Hook per intercettare e normalizzare — 100% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 1.5-K1 | Hook (`PostToolUse`) che trasformano i risultati prima del modello | `support_agent_escalation`, `research_pipeline_provenance` | ● `se/agent.py` hook `post_tool_use`; `rp/research.py::trim_search_output` | ● se §5, rp §5 | ● `se3` | **3** | — |
| 1.5-K2 | Hook che intercettano le tool call in uscita per far rispettare una regola | `support_agent_escalation`, `coordinator_agent_basic`, `hello-world` | ● `se/agent.py` hook `pre_tool_use` | ● se §4 | ● `se4` `hw1` | **3** | — |
| 1.5-K3 | Hook = garanzia deterministica, prompt = conformità probabilistica | `support_agent_escalation` | ● `--without-hooks` in `se/agent.py` | ● se §4 | ● `se7` | **3** | — |
| 1.5-S1 | `PostToolUse` per normalizzare formati eterogenei (Unix, ISO 8601, codici) | `support_agent_escalation` | ● `se/support_backend.py::normalize_dates` via hook (dal vivo) | ● se §5 | ● `se3` | **3** | — |
| 1.5-S2 | Bloccare un'azione oltre soglia e reindirizzare all'escalation | `support_agent_escalation` | ● `se/support_backend.py::check_refund_threshold` (dal vivo) | ● se §4 | ● `se4` | **3** | — |
| 1.5-S3 | Scegliere gli hook al posto del prompt quando serve una garanzia | `support_agent_escalation` | ● `se/agent.py` con e senza hook | ● se §4 | ● `se7` `se4` | **3** | — |

#### 1.6 · Strategie di decomposizione — 92% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 1.6-K1 | Pipeline fisse (prompt chaining) vs decomposizione adattiva sui risultati intermedi | `narrow_task_decomposition`, `dynamic_selection`, `ci_code_review` | ● `nt/optimal.py` vs `nt/coordinator_*_prompt.py`; `ds/pipelines.py` | ● nt §10, ds §1 | ● `nt7` `ds2` | **3** | — |
| 1.6-K2 | Prompt chaining: analisi per file, poi passata d'integrazione | `ci_code_review` | ● `ci/review_pr.py::multipass_review` (dal vivo) | ● ci §4 | ● `ci16` `ci7` | **3** | Chiuso il 24/11 con l'item `ci16`. |
| 1.6-K3 | Piani d'indagine adattivi che generano sotto-task da ciò che scoprono | `narrow_task_decomposition` | ◐ `nt/coordination_sdk.py::run_candidate` (deleghe decise turno per turno) | ● nt §17 | ● `nt10` | **3** | Sprint 16/11: teoria e item. |
| 1.6-S1 | Scegliere il pattern: chaining per review prevedibili, dinamico per indagini aperte | `dynamic_selection`, `ci_code_review`, `narrow_task_decomposition` | ● `ds/pipelines.py`, `ci/review_pr.py` | ● nt §17 | ◐ `ds2` `ci7` | **2,5** | Sprint 16/11: regola chaining vs adattivo scritta. |
| 1.6-S2 | Review grandi: passate locali per file + passata cross-file | `ci_code_review` | ● `ci/review_pr.py::multipass_review` | ● ci §4 | ● `ci7` | **3** | — |
| 1.6-S3 | Task aperti ("aggiungi test a un legacy"): mappare, priorità, piano che si adatta | — | ○ | ● nt §17 | ● `nt10` | **2** | Sprint 16/11: teoria e item; nessun codice. |

#### 1.7 · Sessioni: ripresa e fork — 100% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 1.7-K1 | Ripresa di una sessione con nome: `--resume <nome>` | `research_pipeline_provenance` | ● `rp/sessions.py` (`rename_session`, `resume`) | ● rp §7 | ● `rp3` | **3** | — |
| 1.7-K2 | `fork_session` per rami indipendenti da una base comune | `research_pipeline_provenance` | ● `rp/sessions.py` (dal vivo) | ● rp §7 | ● `rp4` | **3** | — |
| 1.7-K3 | Informare l'agente dei file cambiati quando si riprende | `research_pipeline_provenance` | ● `rp/sessions.py`, passo 2 | ● rp §7 | ● `rp3` | **3** | — |
| 1.7-K4 | Sessione nuova con riassunto strutturato > ripresa con risultati vecchi | `research_pipeline_provenance` | ● `rp/sessions.py`, passo 4 | ● rp §7 | ● `rp10` `rp20` | **3** | — |
| 1.7-S1 | `--resume` con nomi per sessioni d'indagine su più giorni | `research_pipeline_provenance` | ● `rp/sessions.py` (SDK; il flag CLI solo citato) | ● rp §7 | ● `rp3` | **3** | — |
| 1.7-S2 | `fork_session` per confrontare due strategie dalla stessa analisi | `research_pipeline_provenance` | ● `rp/sessions.py` passi 3a/3b | ● rp §7 | ● `rp4` | **3** | — |
| 1.7-S3 | Scegliere fra ripresa (contesto valido) e ripartenza con riassunto (risultati superati) | `research_pipeline_provenance` | ● `rp/sessions.py` | ● rp §7 | ● `rp3` `rp10` | **3** | — |
| 1.7-S4 | Dire alla sessione ripresa quali file sono cambiati, invece di riesplorare tutto | `research_pipeline_provenance` | ● `rp/sessions.py`, passo 2 | ● rp §7 | ● `rp3` | **3** | — |

### Domain 2 — Tool Design & MCP Integration (18%) · copertura 94%

#### 2.1 · Descrizioni che differenziano i tool — 92% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 2.1-K1 | La descrizione è il meccanismo primario di scelta del tool | `support_agent_escalation` | ● `se/support_backend.py::TOOL_SPECS` | ● se §1 | ● `se1` | **3** | — |
| 2.1-K2 | Nella descrizione: formati d'input, esempi, casi limite, confini | `support_agent_escalation` | ● `se/support_backend.py::TOOL_SPECS` | ● se §1 | ● `se1` | **3** | — |
| 2.1-K3 | Descrizioni sovrapposte causano misrouting (`analyze_content` vs `analyze_document`) | `support_agent_escalation` | ● `search_customers` vs `get_customer` | ● se §1 | ● `se1` | **3** | — |
| 2.1-K4 | Il system prompt con parole chiave può creare associazioni involontarie con i tool | — | ○ | ● se §1bis | ● `se13` | **3** | Sprint 16/11: teoria e item. |
| 2.1-S1 | Descrizioni che differenziano scopo, input, output e quando usarlo | `support_agent_escalation` | ● `se/support_backend.py::TOOL_SPECS` (dal vivo: scelta sempre corretta) | ● se §1 | ● `se1` | **3** | — |
| 2.1-S2 | Rinominare i tool ed eliminare la sovrapposizione funzionale | `support_agent_escalation` | ◐ nomi già distinti, nessuna rinomina mostrata | ● se §1bis | ● `se1` | **2,5** | Sprint 16/11: rinomina spiegata. |
| 2.1-S3 | Spezzare un tool generico in tool specifici con contratti di I/O | `decision_making` | ◐ `dm/model_driven_example.py` (8 tool separati invece di un enum) | ● se §1bis | ● `se14` | **2,5** | Sprint 16/11: separare vs consolidare, item. |
| 2.1-S4 | Rivedere il system prompt per istruzioni che scavalcano le descrizioni | — | ○ | ● se §1bis | ● `se13` | **2** | Sprint 16/11: teoria e item; nessun codice. |

#### 2.2 · Errori strutturati nei tool MCP — 100% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 2.2-K1 | Il flag MCP `isError` per comunicare i fallimenti | `claude_code_team_config`, `support_agent_escalation`, `stop_reason` | ● `tc/demo_repo/tools/tickets_mcp_server.py` (`CallToolResult(isError=True)`, dal vivo) | ● tc §13, se §9 | ● `se2` | **3** | — |
| 2.2-K2 | Errori transitori, di validazione, di business, di permesso | `support_agent_escalation` | ● `se/support_backend.py::tool_error` | ● se §2 | ● `se2` | **3** | — |
| 2.2-K3 | Un errore generico ("Operation failed") impedisce un recupero corretto | `support_agent_escalation` | ● `se/support_backend.py::tool_error` | ● se §2 | ● `se2` | **3** | — |
| 2.2-K4 | Ritentabile vs non ritentabile: i metadati evitano tentativi sprecati | `support_agent_escalation` | ● scenario `multi` (un solo nuovo tentativo, dal vivo) | ● se §2 | ● `se2` | **3** | — |
| 2.2-S1 | Restituire `errorCategory`, `isRetryable` e una descrizione leggibile | `support_agent_escalation`, `stop_reason` | ● `se/support_backend.py::tool_error` | ● se §2 | ● `sr4` `se2` | **3** | — |
| 2.2-S2 | `retriable: false` e spiegazione per il cliente sulle violazioni di regole di business | `support_agent_escalation` | ● `customer_message` nello scenario `late` (dal vivo) | ● se §2 | ● `se19` | **3** | — |
| 2.2-S3 | Recupero locale nei subagenti; propagare solo ciò che non si risolve, con risultati parziali | `research_pipeline_provenance`, `support_agent_escalation` | ● `rp/research_backend.py::RESEARCHER_PROMPT` ("retry ONCE with a different query", poi propagazione; dal vivo) | ● rp §4 | ● `rp19` | **3** | — |
| 2.2-S4 | Fallimento d'accesso vs risultato vuoto valido | `support_agent_escalation`, `research_pipeline_provenance` | ● `get_customer` → `{"customer": null}` | ● se §2, rp §4 | ● `rp7` | **3** | — |

#### 2.3 · Distribuzione dei tool e `tool_choice` — 91% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 2.3-K1 | Troppi tool (18 invece di 4-5) peggiorano la scelta | `coordinator_agent_basic`, `decision_making` | ● `co/main.py::SUBAGENT_ACTIONS` (2-3 tool per subagente) | ● co §1 | ● `dm6` | **3** | — |
| 2.3-K2 | Agenti con tool fuori specializzazione li usano male (sintesi che cerca sul web) | `research_pipeline_provenance` | ● sintetizzatore senza tool in `rp/research.py::AGENTS` | ● se §1ter, rp §1 | ● `co1` `se15` | **3** | Teoria completata il 24/11 (perché i tool fuori ruolo vengono usati male). |
| 2.3-K3 | Accesso ai tool per ruolo, più tool trasversali limitati per bisogni frequenti | `coordinator_agent_basic` | ◐ sottoinsiemi per ruolo; nessun tool trasversale | ● se §1ter | ● `co6` | **3** | Sprint 16/11: tool trasversale limitato in teoria. |
| 2.3-K4 | Opzioni di `tool_choice`: `auto`, `any`, tool forzato | `decision_making`, `structured_extraction_pipeline` | ● `dm/code_driven_example_raw_api.py` (forzato), `model_driven_example_raw_api.py` (`auto`) | ● dm §15, ex §8 | ● `dm2` | **3** | Vedi §6: sui modelli più recenti `any` e il tool forzato rispondono 400. |
| 2.3-S1 | Limitare i tool di ogni subagente al suo ruolo | `coordinator_agent_basic`, `multi_agent_orchestration_parallel`, `research_pipeline_provenance` | ● `co/main.py::SUBAGENTS`, `ma/main.py::_worker_options` | ● co §3, ma §5 | ● `dm6` `co5` | **3** | — |
| 2.3-S2 | Sostituire tool generici con alternative vincolate (`fetch_url` → `load_document`) | `hello-world` | ◐ `hw/main_raw_api.py::_resolve_safe_path` (vincolo sull'input, non sostituzione del tool) | ● se §1ter | ● `se17` | **2,5** | Sprint 16/11: teoria; item solo fra gli inediti; item regolare aggiunto il 23/11. |
| 2.3-S3 | Tool trasversali limitati per bisogni frequenti, casi complessi via coordinator | `coordinator_agent_basic` | ○ | ● se §1ter | ● `se15` `co6` | **2** | Sprint 16/11: teoria e item. |
| 2.3-S4 | Tool forzato per garantire un primo passo, poi i passi successivi nei turni dopo | `decision_making` | ◐ `dm/code_driven_example_raw_api.py` (forzato, ma passo unico) | ● se §1ter, ex §1bis | ● `ex11` | **2,5** | Sprint 16/11: teoria e item. |
| 2.3-S5 | `tool_choice: "any"` per garantire una chiamata invece del testo | `structured_extraction_pipeline`, `decision_making` | ◐ solo un commento in `ex/extract_raw_api.py` | ● ex §8, dm §15 | ● `dm2` | **2,5** | — |

#### 2.4 · Server MCP in Claude Code e negli agenti — 96% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 2.4-K1 | Scope MCP: progetto (`.mcp.json`) vs utente (`~/.claude.json`) | `claude_code_team_config` | ● `tc/demo_repo/.mcp.json`, `user_level_examples/claude.json.example` | ● tc §7 | ● `tc8` | **3** | Vedi §6: esiste anche lo scope **local**. |
| 2.4-K2 | Espansione delle variabili d'ambiente in `.mcp.json` (`${GITHUB_TOKEN}`) | `claude_code_team_config` | ● `tc/verify_live.py::verify_mcp` (dal vivo) | ● tc §7 | ● `tc8` `tc11` | **3** | — |
| 2.4-K3 | I tool di tutti i server sono scoperti alla connessione e disponibili insieme | `claude_code_team_config` | ◐ due server in `.mcp.json`, ma `github` non avviato (`strict_mcp_config`) | ● tc §8 | ● `tc26` | **2,5** | Ricalcolo 24/11: item `tc26`; nel codice `github` non è mai stato connesso dal vivo. |
| 2.4-K4 | Risorse MCP per esporre cataloghi di contenuti e ridurre le chiamate esplorative | `claude_code_team_config` | ● risorsa `tickets://open` (dal vivo) | ● tc §8 | ● `tc25` | **3** | — |
| 2.4-S1 | Server condivisi in `.mcp.json` con espansione per i token | `claude_code_team_config` | ● `tc/demo_repo/.mcp.json` | ● tc §7 | ● `tc8` | **3** | — |
| 2.4-S2 | Server personali/sperimentali in `~/.claude.json` | `claude_code_team_config` | ◐ `user_level_examples/claude.json.example` (non installato) | ● tc §7 | ● `tc8` | **2,5** | — |
| 2.4-S3 | Descrizioni MCP dettagliate perché l'agente non preferisca Grep | `claude_code_team_config` | ● descrizione di `get_ticket` in `tickets_mcp_server.py` | ● tc §8 | ● `tc23` | **3** | Sprint 16/11: item. |
| 2.4-S4 | Server della community per integrazioni standard, custom per i flussi del team | `claude_code_team_config` | ● `github` (community) + `tickets` (custom) in `.mcp.json` | ● tc §7 | ● `tc23` | **3** | Sprint 16/11: item. |
| 2.4-S5 | Esporre cataloghi come risorse MCP | `claude_code_team_config` | ● `tickets_mcp_server.py` `@server.resource` | ● tc §8 | ● `tc25` | **3** | — |

#### 2.5 · Tool built-in (Read, Write, Edit, Bash, Grep, Glob) — 93% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 2.5-K1 | Grep per cercare contenuti | `claude_code_team_config`, `hello-world` | ● log di `tc/verify_live.py::verify_skill` | ● tc §12 | ● `hw2` | **3** | — |
| 2.5-K2 | Glob per cercare file per nome/estensione | `claude_code_team_config`, `hello-world` | ● log di `tc/verify_live.py::verify_skill` | ● tc §12 | ● `hw2` | **3** | — |
| 2.5-K3 | Read/Write per file interi, Edit per modifiche su testo univoco | `hello-world`, `claude_code_team_config` | ● `hw/main.py` (Edit dal vivo), `tc/verify_live.py::verify_plan` | ● tc §12, hw §2 | ● `hw3` | **3** | — |
| 2.5-K4 | Se Edit fallisce per ancora non univoca, ripiego Read + Write | `claude_code_team_config` | ○ | ● tc §12 | ● `hw3` | **3** | — |
| 2.5-S1 | Grep per trovare tutti i chiamanti, i messaggi d'errore | `claude_code_team_config` | ● log di `verify_skill` | ● tc §12 | ● `hw2` | **3** | — |
| 2.5-S2 | Glob per pattern di nome (`**/*.test.tsx`) | `claude_code_team_config` | ● log di `verify_skill` | ● tc §12 | ● `hw2` | **3** | — |
| 2.5-S3 | Read del file intero + Write quando Edit non trova un'ancora univoca | `claude_code_team_config` | ○ | ● tc §12 | ● `hw3` | **2** | — |
| 2.5-S4 | Comprensione incrementale: Grep per gli entry point, poi Read seguendo gli import | `claude_code_team_config` | ● sequenza Glob → Grep → Read nei log (dal vivo) | ● tc §12 | ● `hw6` | **3** | — |
| 2.5-S5 | Tracciare l'uso di una funzione attraverso moduli wrapper (nomi esportati, poi ricerca) | — | ○ | ● tc §12 | ● `tc22` | **2** | Sprint 16/11: teoria e item; nessun codice. |

### Domain 3 — Claude Code Configuration & Workflows (20%) · copertura 94%

#### 3.1 · Gerarchia di CLAUDE.md, `@import`, rules — 100% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 3.1-K1 | Gerarchia: utente, progetto, directory | `claude_code_team_config` | ● `tc/demo_repo/CLAUDE.md`, `packages/*/CLAUDE.md`; `tc/inspect_config.py::sources_for` | ● tc §1 | ● `tc1` | **3** | Vedi §6: i CLAUDE.md di sottocartella si caricano su richiesta; esistono `CLAUDE.local.md` e il livello managed. |
| 3.1-K2 | Le impostazioni utente valgono solo per quell'utente | `claude_code_team_config` | ● `user_level_examples/CLAUDE.md` | ● tc §1 | ● `tc1` | **3** | — |
| 3.1-K3 | Sintassi `@import` per CLAUDE.md modulari | `claude_code_team_config` | ● `tc/demo_repo/packages/payments/CLAUDE.md`; `inspect_config.py::resolve_imports` | ● tc §2 | ● `tc2` | **3** | — |
| 3.1-K4 | `.claude/rules/` come alternativa a un CLAUDE.md monolitico | `claude_code_team_config` | ● `tc/demo_repo/.claude/rules/` | ● tc §3 | ● `tc2` | **3** | — |
| 3.1-S1 | Diagnosticare la gerarchia (collega che non riceve le istruzioni) | `claude_code_team_config` | ● `tc/verify_live.py::verify_config` (`setting_sources=[]`, dal vivo) | ● tc §1 | ● `tc1` `tc10` | **3** | — |
| 3.1-S2 | `@import` selettivo per package | `claude_code_team_config` | ● `payments` vs `catalog` | ● tc §2 | ● `tc2` | **3** | — |
| 3.1-S3 | Spezzare un CLAUDE.md grande in file tematici in `.claude/rules/` | `claude_code_team_config` | ● `tc/demo_repo/.claude/rules/*.md` | ● tc §3 | ● `tc2` | **3** | — |
| 3.1-S4 | `/memory` per verificare i file caricati | `claude_code_team_config` | ● `tc/verify_live.py::verify_scopes` (lista della memoria con `get_context_usage`, come `/memory`, dal vivo) | ● tc §1 | ● `tc17` `tc2` | **3** | La lista dell'avvio non contiene i CLAUDE.md di sottocartella, che arrivano su richiesta. |

#### 3.2 · Slash command e skill — 96% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 3.2-K1 | Command di progetto (`.claude/commands/`) vs utente (`~/.claude/commands/`) | `claude_code_team_config` | ● `tc/verify_live.py::verify_scopes` (il collega vede `/review`, io anche `/standup`, dal vivo) | ● tc §4 | ● `tc14` | **3** | Vedi §6: i command sono confluiti nelle skill. |
| 3.2-K2 | Skill in `.claude/skills/` con `SKILL.md` e frontmatter | `claude_code_team_config` | ● `tc/demo_repo/.claude/skills/*/SKILL.md` | ● tc §5 | ● `tc3` `tc4` | **3** | — |
| 3.2-K3 | `context: fork` isola la skill in un sub-agente | `claude_code_team_config` | ● `tc/verify_live.py::verify_skill` (0 tool result nel contesto, dal vivo) | ● tc §5 | ● `tc3` | **3** | — |
| 3.2-K4 | Varianti personali in `~/.claude/skills/` con un altro nome | `claude_code_team_config` | ● `tc/verify_live.py::verify_scopes` (`/review-strict` solo per chi ha la cartella personale, dal vivo) | ● tc §4 | ● `tc15` | **3** | — |
| 3.2-S1 | Command di progetto per tutto il team via git | `claude_code_team_config` | ● `review.md`, visto da entrambi gli sviluppatori in `tc/verify_live.py::verify_scopes` | ● tc §4 | ● `tc14` | **3** | — |
| 3.2-S2 | `context: fork` per skill verbose o esplorative | `claude_code_team_config` | ● `analyze-deps/SKILL.md` (dal vivo) | ● tc §5 | ● `tc3` | **3** | — |
| 3.2-S3 | `allowed-tools` nel frontmatter per limitare i tool della skill | `claude_code_team_config` | ◐ `scaffold-migration/SKILL.md` (non verificata dal vivo) | ● tc §5 | ● `tc4` | **2,5** | Vedi §6: nella documentazione attuale `allowed-tools` **pre-approva**, non limita. All'esame vale la guida. |
| 3.2-S4 | `argument-hint` per chiedere il parametro mancante | `claude_code_team_config` | ◐ `scaffold-migration/SKILL.md` (non verificata dal vivo) | ● tc §5 | ● `tc4` | **2,5** | — |
| 3.2-S5 | Skill (su richiesta) vs CLAUDE.md (sempre caricato) | `claude_code_team_config` | ● `tc/verify_live.py::verify_scopes` (CLAUDE.md fra i file di memoria, skill solo come nome) | ● tc §6 | ● `tc16` | **3** | — |

#### 3.3 · Regole per path con glob — 100% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 3.3-K1 | `.claude/rules/` con frontmatter `paths` e glob | `claude_code_team_config` | ● `tc/demo_repo/.claude/rules/`; `inspect_config.py::glob_to_regex` | ● tc §3 | ● `tc5` | **3** | — |
| 3.3-K2 | Le regole con path si caricano solo sui file corrispondenti | `claude_code_team_config` | ● `tc/verify_live.py::verify_config` (dal vivo) | ● tc §3 | ● `tc5` | **3** | — |
| 3.3-K3 | Glob > CLAUDE.md di directory per convenzioni sparse in più cartelle | `claude_code_team_config` | ● `testing.md` con `**/tests/**/*.py` | ● tc §3 | ● `tc5` | **3** | — |
| 3.3-S1 | File di regole con `paths: ["terraform/**/*"]` | `claude_code_team_config` | ● `terraform.md` | ● tc §3 | ● `tc5` | **3** | — |
| 3.3-S2 | Glob per tipo di file ovunque si trovi (`**/*.test.tsx`) | `claude_code_team_config` | ● `testing.md` | ● tc §3 | ● `tc5` | **3** | — |
| 3.3-S3 | Regole per path al posto di CLAUDE.md di sottocartella | `claude_code_team_config` | ● `testing.md` vs `packages/*/CLAUDE.md` | ● tc §3 | ● `tc5` | **3** | — |

#### 3.4 · Plan mode o esecuzione diretta — 96% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 3.4-K1 | Plan mode per modifiche ampie, più approcci, decisioni architetturali | `claude_code_team_config` | ● `tc/verify_live.py::verify_plan` (dal vivo) | ● tc §9 | ● `tc6` | **3** | — |
| 3.4-K2 | Esecuzione diretta per modifiche semplici e delimitate | `claude_code_team_config` | ● `verify_plan`, ramo diretto | ● tc §9 | ● `tc6` | **3** | — |
| 3.4-K3 | Il plan mode esplora senza toccare il codice ed evita il rework | `claude_code_team_config` | ● hash di `demo_repo/` invariato | ● tc §9 | ● `tc6` | **3** | — |
| 3.4-K4 | Il subagente Explore isola la scoperta verbosa | `claude_code_team_config` | ◐ osservato nel plan mode (tool `Agent`) | ● tc §9, §11 | ● `tc27` `tc9` | **3** | — |
| 3.4-S1 | Plan mode per implicazioni architetturali (45+ file, microservizi) | `claude_code_team_config` | ● `verify_plan` | ● tc §9 | ● `tc6` | **3** | — |
| 3.4-S2 | Esecuzione diretta per bug con stack trace chiaro | `claude_code_team_config` | ● `verify_plan`, ramo diretto | ● tc §9 | ● `tc6` | **3** | — |
| 3.4-S3 | Explore per le fasi di scoperta, per non esaurire il contesto | `claude_code_team_config` | ◐ osservato nel plan mode | ● tc §9, §11 | ● `tc27` `tc9` | **2,5** | — |
| 3.4-S4 | Plan mode per indagare, poi esecuzione diretta del piano | `claude_code_team_config` | ◐ due esperimenti separati, non in sequenza | ● tc §9 | ● `tc21` | **2,5** | Sprint 16/11: esempio in teoria e item. |

#### 3.5 · Raffinamento iterativo — 81% (parziale)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 3.5-K1 | Esempi concreti di input/output quando la prosa è interpretata male | `claude_code_team_config` | ○ | ● tc §10 | ● `tc7` | **3** | Solo teoria. |
| 3.5-K2 | Iterazione guidata dai test: suite prima, poi i fallimenti a Claude | `claude_code_team_config` | ○ | ● tc §10.2 | ● `tc18` | **3** | Sprint 16/11: teoria e item. |
| 3.5-K3 | Interview pattern: Claude fa domande prima di implementare | `claude_code_team_config` | ○ | ● tc §10.3 | ● `tc19` | **3** | Sprint 16/11: teoria e item. |
| 3.5-K4 | Un solo messaggio per problemi che interagiscono, in sequenza se indipendenti | `claude_code_team_config` | ○ | ● tc §10.4 | ● `tc20` | **3** | Sprint 16/11: teoria e item. |
| 3.5-S1 | 2-3 esempi di input/output per chiarire la trasformazione | `claude_code_team_config` | ○ | ● tc §10 | ● `tc7` | **2** | — |
| 3.5-S2 | Suite di test (comportamento, casi limite, prestazioni) prima dell'implementazione | `claude_code_team_config` | ○ | ● tc §10.2 | ● `tc18` | **2** | Sprint 16/11: item; tecnica d'uso, nessun codice. |
| 3.5-S3 | Interview pattern su invalidazione della cache, modi di fallire | `claude_code_team_config` | ○ | ● tc §10.3 | ● `tc19` | **2** | Sprint 16/11: item; tecnica d'uso, nessun codice. |
| 3.5-S4 | Casi di test con input e output attesi per i casi limite (null nelle migrazioni) | `claude_code_team_config` | ○ | ● tc §10.1 | ● `tc18` | **2** | Sprint 16/11: esempio null in migrazione, item. |
| 3.5-S5 | Problemi che interagiscono in un messaggio unico vs iterazione sequenziale | `claude_code_team_config` | ○ | ● tc §10.4 | ● `tc20` | **2** | Sprint 16/11: item; tecnica d'uso, nessun codice. |

#### 3.6 · Claude Code in CI/CD — 93% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 3.6-K1 | Il flag `-p` / `--print` per la modalità non interattiva | `ci_code_review` | ● `ci/review_pr.py::claude_p` (dal vivo) | ● ci §1 | ● `ci9` | **3** | Sprint 16/11: item su `-p` (sample Q10). |
| 3.6-K2 | `--output-format json` e `--json-schema` per l'output strutturato in CI | `ci_code_review` | ● `ci/review_pr.py::claude_p`, `FINDINGS_SCHEMA` | ● ci §2 | ● `ci1` | **3** | — |
| 3.6-K3 | CLAUDE.md come contesto di progetto per la CI | `ci_code_review` | ● `ci/sample_pr/CLAUDE.md` (dal vivo) | ● ci §3 | ● `ci8` `ci6` | **3** | — |
| 3.6-K4 | Isolamento: la sessione che ha generato il codice lo rivede peggio di un'istanza indipendente | `ci_code_review` | ◐ ogni `claude -p` è una sessione nuova (`--no-session-persistence`) | ● ci §9 | ● `ci3` | **3** | — |
| 3.6-S1 | `-p` in CI per non restare appesi | `ci_code_review` | ● `ci/review_pr.py::claude_p`, `ci_workflow_example.yml` | ● ci §1 | ● `ci9` | **3** | Sprint 16/11: item. |
| 3.6-S2 | JSON + schema per pubblicare i finding come commenti inline | `ci_code_review` | ● `ci/review_pr.py::post_inline_comments` | ● ci §2, §8 | ● `ci1` | **3** | — |
| 3.6-S3 | Rerun con i finding precedenti: solo problemi nuovi o ancora aperti | `ci_code_review` | ● `ci/review_pr.py::prior_instruction`, `run_rerun` (dal vivo) | ● ci §5 | ● `ci2` | **3** | — |
| 3.6-S4 | File di test esistenti nel contesto per non generare test duplicati | `ci_code_review` | ○ | ● ci §10 | ● `ci6` | **2** | Solo teoria. |
| 3.6-S5 | Standard di test e fixture in CLAUDE.md per test di valore | `ci_code_review` | ○ | ● ci §10 | ● `ci6` | **2** | Solo teoria. |

### Domain 4 — Prompt Engineering & Structured Output (20%) · copertura 93%

#### 4.1 · Criteri espliciti contro i falsi positivi — 94% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 4.1-K1 | Criteri espliciti invece di istruzioni vaghe | `ci_code_review` | ● `ci/sample_pr/CLAUDE.md` (dal vivo) | ● ci §7 | ● `ci4` `nt8` | **3** | — |
| 4.1-K2 | "Sii conservativo" / "solo alta confidenza" non migliora la precisione | `ci_code_review` | ● `ci/review_pr.py::baseline_review` (dal vivo) | ● ci §7 | ● `ci17` `ci4` | **3** | Chiuso il 24/11 con l'item `ci17`. |
| 4.1-K3 | Categorie con molti falsi positivi minano la fiducia anche in quelle accurate | `ci_code_review` | ○ | ● ci §7 | ● `ci4` | **3** | — |
| 4.1-S1 | Criteri su cosa segnalare (bug, sicurezza) e cosa no (stile), non filtri di confidenza | `ci_code_review` | ● `ci/sample_pr/CLAUDE.md` | ● ci §7 | ● `ci4` | **3** | — |
| 4.1-S2 | Disattivare temporaneamente le categorie rumorose mentre si migliora il prompt | `ci_code_review` | ○ | ● ci §7 | ● `ci4` | **2** | — |
| 4.1-S3 | Criteri di severità con esempi di codice per livello | `ci_code_review` | ● `ci/sample_pr/CLAUDE.md` (dal vivo) | ● ci §7 | ● `ci5` | **3** | — |

#### 4.2 · Few-shot — 89% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 4.2-K1 | Few-shot come tecnica più efficace per un output coerente nel formato | `structured_extraction_pipeline`, `coordinator_agent_basic` | ● `ex/extraction_core.py::FEW_SHOT` | ● ex §3, ci §7bis (formato) | ● `dm5` | **3** | Sprint 16/11: few-shot per il formato spiegato. |
| 4.2-K2 | Few-shot per i casi ambigui (scelta del tool, lacune di copertura dei test) | `structured_extraction_pipeline`, `support_agent_escalation` | ● `ex/extraction_core.py::FEW_SHOT`, few-shot di escalation in `se` | ● ex §3, se §7 | ● `dm5` `ci13` | **3** | — |
| 4.2-K3 | Few-shot per generalizzare a casi nuovi, non solo a quelli previsti | `structured_extraction_pipeline` | ● nota di credito riconosciuta da un esempio di preventivo (dal vivo) | ● ex §3 | ◐ `ex8` | **2,5** | — |
| 4.2-K4 | Few-shot per ridurre le allucinazioni nell'estrazione (misure informali, strutture varie) | `structured_extraction_pipeline` | ● `ex/extraction_core.py::FEW_SHOT` | ● ex §3 | ● `ex17` `ex14` | **3** | — |
| 4.2-S1 | 2-4 esempi mirati che mostrano perché una scelta batte le alternative plausibili | `structured_extraction_pipeline`, `support_agent_escalation` | ● `FEW_SHOT`, few-shot di escalation in `se` | ● ex §3, se §7 | ● `dm5` | **3** | — |
| 4.2-S2 | Few-shot che mostrano il formato (posizione, problema, severità, correzione) | — | ○ | ● ci §7bis | ● `ci10` | **2** | Sprint 16/11: teoria e item; nessun codice. |
| 4.2-S3 | Few-shot che distinguono pattern accettabili da problemi veri (meno falsi positivi) | `ci_code_review` | ◐ "cosa non segnalare" in `ci/sample_pr/CLAUDE.md` (criteri, non esempi a coppie) | ● ci §7bis | ● `ci11` | **2,5** | Sprint 16/11: esempi a coppie, item. |
| 4.2-S4 | Few-shot su strutture documentali diverse (citazioni inline vs bibliografie) | `structured_extraction_pipeline` | ◐ `inv_002` narrativo vs `inv_001` in tabella | ● ex §3 | ● `ex14` | **2,5** | Sprint 16/11: teoria; item solo fra gli inediti; item regolare aggiunto il 23/11. |
| 4.2-S5 | Few-shot su formati vari contro le estrazioni vuote/null di campi obbligatori | `structured_extraction_pipeline` | ◐ `FEW_SHOT` | ● ex §3 | ● `ex15` | **2,5** | Sprint 16/11: teoria; nessun item; item regolare aggiunto il 23/11. |

#### 4.3 · Output strutturato con tool use e schemi JSON — 92% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 4.3-K1 | `tool_use` con schema JSON: output conforme, nessun errore di sintassi | `decision_making`, `structured_extraction_pipeline` | ● `dm/code_driven_example_raw_api.py`, `ex/extract_raw_api.py::EXTRACT_TOOL` | ● dm §3, ex §1 | ● `ex16` `dm4` | **3** | — |
| 4.3-K2 | `auto` (può rispondere in testo), `any` (deve chiamare un tool), forzato (quel tool) | `decision_making`, `structured_extraction_pipeline` | ● `dm/*_raw_api.py` | ● dm §15, ex §8 | ● `dm2` | **3** | — |
| 4.3-K3 | Lo schema elimina gli errori di sintassi, non quelli semantici | `structured_extraction_pipeline`, `decision_making` | ● `ex/extraction_core.py::ExtractedDocument` | ● dm §3, ex §1-2 | ● `dm4` | **3** | — |
| 4.3-K4 | Campi obbligatori vs opzionali, enum con "other" + dettaglio | `structured_extraction_pipeline` | ● `ex/extraction_core.py::EXTRACTION_SCHEMA` | ● ex §1 | ● `ex1` `ex2` | **3** | — |
| 4.3-S1 | Tool di estrazione con schema come input, dati letti dal `tool_use` | `structured_extraction_pipeline`, `decision_making` | ● `ex/extract_raw_api.py::make_extract` (offline) | ● ex §8 | ◐ `dm2` `dm3` | **2,5** | — |
| 4.3-S2 | `tool_choice: "any"` con più schemi e tipo di documento ignoto | `structured_extraction_pipeline` | ○ solo un commento in `ex/extract_raw_api.py` | ● ex §8 | ● `dm2` | **2** | — |
| 4.3-S3 | Forzare `extract_metadata` prima dei passi di arricchimento | `decision_making`, `structured_extraction_pipeline` | ◐ tool forzato, ma passo unico | ● ex §1bis | ● `ex11` | **2,5** | Sprint 16/11: teoria e item. |
| 4.3-S4 | Campi nullable perché il modello non inventi valori | `structured_extraction_pipeline` | ● `vat_number`, `renewal_date` nullable (dal vivo) | ● ex §1 | ● `ex1` | **3** | — |
| 4.3-S5 | Enum `"unclear"` per i casi ambigui e `"other"` + dettaglio | `structured_extraction_pipeline` | ◐ `other` presente, `unclear` assente | ● ex §1bis | ● `ex10` | **2,5** | Sprint 16/11: `unclear` vs `other`, item. |
| 4.3-S6 | Regole di normalizzazione dei formati nel prompt, accanto allo schema | `structured_extraction_pipeline` | ● "Dates in YYYY-MM-DD, whatever format..." in `ex/extraction_core.py::build_prompt` | ● ex §1bis | ● `ex18` | **3** | Chiuso il 24/11 con l'item `ex18`. |

#### 4.4 · Validazione, retry, feedback — 96% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 4.4-K1 | Retry con feedback: l'errore di validazione specifico nel prompt | `structured_extraction_pipeline` | ● `ex/extraction_core.py::extract_with_retry` (offline) | ● ex §4 | ● `ex3` `dm4` | **3** | — |
| 4.4-K2 | Il retry non serve se l'informazione manca nella fonte | `structured_extraction_pipeline` | ● `inv_004` (partita IVA assente) | ● ex §4 | ● `ex3` | **3** | — |
| 4.4-K3 | Feedback loop: campo `detected_pattern` per analizzare i finding scartati | `structured_extraction_pipeline` | ○ | ● ci §7bis | ● `ci12` | **3** | Sprint 16/11: teoria e item. |
| 4.4-K4 | Errori semantici (somme, campi sbagliati) vs errori di sintassi | `structured_extraction_pipeline` | ● `ExtractedDocument` | ● ex §1-2 | ● `dm4` | **3** | — |
| 4.4-S1 | Follow-up con documento originale, estrazione fallita, errori specifici | `structured_extraction_pipeline` | ● `ex/extraction_core.py::build_retry_prompt` | ● ex §4 | ● `ex3` | **3** | — |
| 4.4-S2 | Riconoscere quando il retry non serve (dato in un documento esterno) e quando sì | `structured_extraction_pipeline` | ● `inv_004`, simulazione del batch | ● ex §4 | ● `ex3` | **3** | — |
| 4.4-S3 | Aggiungere `detected_pattern` ai finding per studiare i falsi positivi | `structured_extraction_pipeline` | ○ | ● ci §7bis | ● `ci12` | **2** | Sprint 16/11: teoria e item; nessun codice. |
| 4.4-S4 | `calculated_total` vs `stated_total`, booleano `conflict_detected` | `structured_extraction_pipeline` | ● `EXTRACTION_SCHEMA`, `inv_003` (dal vivo) | ● ex §1 | ● `dm4` | **3** | — |

#### 4.5 · Batch processing — 92% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 4.5-K1 | Message Batches: −50%, fino a 24 ore, nessuno SLA di latenza | `structured_extraction_pipeline` | ● `ex/batch_raw_api.py` (simulato) | ● ex §5 | ● `ex4` `ex9` | **3** | — |
| 4.5-K2 | Batch per lavori non bloccanti, non per i controlli pre-merge | `structured_extraction_pipeline` | ○ | ● ex §5 | ● `ex12` | **3** | Sprint 16/11: item (sample Q11). |
| 4.5-K3 | Niente tool calling multi-turno dentro una richiesta batch | `structured_extraction_pipeline` | ○ | ● ex §5 | ● `ex9` | **3** | — |
| 4.5-K4 | `custom_id` per correlare richieste e risposte | `structured_extraction_pipeline` | ● `ex/batch_raw_api.py::request_for`, `collect` | ● ex §5 | ● `ex5` | **3** | — |
| 4.5-S1 | API sincrona per i controlli bloccanti, batch per le analisi notturne | `structured_extraction_pipeline` | ○ | ● ex §5 | ● `ex12` | **2** | Sprint 16/11: item. |
| 4.5-S2 | Calcolare la frequenza d'invio dallo SLA (4 h per 30 h con batch da 24 h) | `structured_extraction_pipeline` | ● `ex/batch_raw_api.py::max_submission_interval_hours` | ● ex §5 | ● `ex4` | **3** | — |
| 4.5-S3 | Reinviare solo i falliti (per `custom_id`), con modifiche come il chunking | `structured_extraction_pipeline` | ● `ex/batch_raw_api.py::resubmission_requests` (simulato) | ● ex §5 | ● `ex5` | **3** | — |
| 4.5-S4 | Raffinare il prompt su un campione prima del batch su grandi volumi | `structured_extraction_pipeline` | ○ | ● ex §5 | ● `ex13` | **2** | Sprint 16/11: item. |

#### 4.6 · Review multi-istanza e multi-pass — 94% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 4.6-K1 | Limiti della self-review: il modello conserva il ragionamento della generazione | `ci_code_review` | ○ | ● ci §9 | ● `ci3` | **3** | — |
| 4.6-K2 | Istanze indipendenti più efficaci di self-review o extended thinking | `ci_code_review` | ○ | ● ci §9 | ● `ci3` | **3** | — |
| 4.6-K3 | Multi-pass: passate per file + passata d'integrazione | `ci_code_review` | ● `ci/review_pr.py::multipass_review` (dal vivo) | ● ci §4 | ● `ci7` | **3** | — |
| 4.6-S1 | Una seconda istanza indipendente rivede il codice senza il contesto del generatore | `ci_code_review` | ◐ le sessioni di `review_pr.py` sono indipendenti, ma non c'è una coppia generatore/revisore | ● ci §9 | ● `ci3` | **2,5** | — |
| 4.6-S2 | Passate locali per file + passata d'integrazione sui flussi fra file | `ci_code_review` | ● `multipass_review`, `INTEGRATION_PASS_PROMPT` | ● ci §4 | ● `ci7` | **3** | — |
| 4.6-S3 | Passate di verifica con confidenza auto-dichiarata per ogni finding, per instradare | `structured_extraction_pipeline` | ◐ `field_confidence` nell'estrazione, non nella review | ● ci §9 | ● `ci14` | **2,5** | Ricalcolo 24/11: teoria (tabella in ci §9) e item `ci14`; nel codice c'è solo `field_confidence` dell'estrazione. |

### Domain 5 — Context Management & Reliability (15%) · copertura 99%

#### 5.1 · Contesto nelle conversazioni lunghe — 100% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 5.1-K1 | Rischi del riassunto progressivo: numeri, date, aspettative diventano vaghi | `research_pipeline_provenance` | ● `rp/sessions.py`, passo 4 (perimetro perso, dal vivo) | ● rp §5, §7 | ● `rp5` `se12` | **3** | — |
| 5.1-K2 | "Lost in the middle": il centro di un input lungo viene trascurato | `research_pipeline_provenance` | ◐ struttura del report in `rp/research_backend.py` | ● rp §5 | ● `rp6` | **3** | — |
| 5.1-K3 | I risultati dei tool consumano token sproporzionati (40 campi, 5 utili) | `research_pipeline_provenance` | ● `rp/research.py::trim_search_output` (−55%, dal vivo) | ● rp §5 | ● `rp6` | **3** | — |
| 5.1-K4 | Passare la storia completa nelle richieste successive per la coerenza | `support_agent_escalation`, `stop_reason`, `research_pipeline_provenance` | ● `se/agent_raw_api.py::run_scenario` (storia completa a ogni messaggio, test offline), `se/agent.py` con `ClaudeSDKClient` (dal vivo) | ● se §7bis | ● `se11` `sr3` | **3** | — |
| 5.1-S1 | Blocco "case facts" persistente in ogni prompt, fuori dalla storia riassunta | `support_agent_escalation`, `research_pipeline_provenance` | ● `se/support_backend.py::case_facts_block`, iniettato con un hook `UserPromptSubmit` in `se/agent.py` (dal vivo) e nel system prompt di `se/agent_raw_api.py::run_agent_turn` (offline) | ● se §7ter, rp §5 | ● `rp5` | **3** | — |
| 5.1-S2 | Dati strutturati per ogni problema in un livello di contesto separato (sessioni multi-problema) | `support_agent_escalation` | ● `se/support_backend.py::record_case_facts` (un elemento per ordine) | ● se §7ter | ● `se12` | **3** | — |
| 5.1-S3 | Ridurre l'output dei tool ai campi rilevanti prima che si accumuli | `research_pipeline_provenance` | ● `rp/research_backend.py::trim_search_results` | ● rp §5 | ● `rp6` | **3** | — |
| 5.1-S4 | Sintesi dei risultati chiave in cima, sezioni con intestazioni esplicite | `research_pipeline_provenance` | ● `rp/research_backend.py::SYNTHESIZER_PROMPT` | ● rp §5 | ● `rp6` | **3** | — |
| 5.1-S5 | I subagenti includono metadati (date, fonti, contesto di metodo) | `research_pipeline_provenance` | ● `RESEARCHER_PROMPT` | ● rp §3 | ● `ma5` `rp8` | **3** | — |
| 5.1-S6 | Agenti a monte che restituiscono dati strutturati, non contenuto verboso | `research_pipeline_provenance` | ● `RESEARCHER_PROMPT` (JSON per affermazione) | ● rp §3 | ● `co2` | **3** | — |

#### 5.2 · Escalation e ambiguità — 100% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 5.2-K1 | Trigger: richiesta di un umano, eccezioni o lacune di policy, impossibilità di procedere | `support_agent_escalation` | ● `se/support_backend.py::SYSTEM_PROMPT` (dal vivo) | ● se §7 | ● `se5` `se6` | **3** | — |
| 5.2-K2 | Escalation immediata se il cliente la chiede, offrire la soluzione se il caso è semplice | `support_agent_escalation` | ● scenario `human` (dal vivo) | ● se §7 | ● `se5` | **3** | — |
| 5.2-K3 | Sentiment e confidenza auto-dichiarata sono indicatori inaffidabili della complessità | `support_agent_escalation` | ○ | ● se §7 (perché non misurano la complessità) | ● `se10` | **3** | — |
| 5.2-K4 | Più clienti corrispondenti: chiedere altri identificativi, non scegliere a euristica | `support_agent_escalation` | ● scenario `ambiguous` (dal vivo) | ● se §7 | ● `se6` | **3** | — |
| 5.2-S1 | Criteri espliciti di escalation con esempi few-shot nel system prompt | `support_agent_escalation` | ● `SYSTEM_PROMPT`, correzione dello scenario `late` | ● se §7 | ● `se8` | **3** | — |
| 5.2-S2 | Onorare subito la richiesta esplicita di un umano, senza indagare prima | `support_agent_escalation` | ● scenario `human` (`customer_id: null`) | ● se §7 | ● `se5` | **3** | — |
| 5.2-S3 | Riconoscere la frustrazione e offrire la soluzione; escalare solo se il cliente insiste | `support_agent_escalation` | ● scenario `frustrated` a due messaggi in `se/agent.py::run_scenario` (dal vivo) | ● se §7bis | ● `se9` | **3** | — |
| 5.2-S4 | Escalare quando la policy è ambigua o tace (adeguamento ai prezzi dei concorrenti) | `support_agent_escalation` | ● scenario `policy_gap` (dal vivo) | ● se §7 | ● `se6` | **3** | — |
| 5.2-S5 | Chiedere altri identificativi quando la ricerca dà più risultati | `support_agent_escalation` | ● scenario `ambiguous` | ● se §7 | ● `se6` | **3** | — |

#### 5.3 · Propagazione degli errori fra agenti — 100% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 5.3-K1 | Contesto d'errore strutturato (tipo, query, parziali, alternative) per il recupero | `research_pipeline_provenance` | ● `rp/research_backend.py::web_search` (`TIMEOUT_TOPICS`) | ● rp §4 | ● `ma6` | **3** | — |
| 5.3-K2 | Fallimento d'accesso vs risultato vuoto valido | `research_pipeline_provenance`, `support_agent_escalation` | ● `rp/research_backend.py::web_search` | ● rp §4, se §2 | ● `rp7` | **3** | — |
| 5.3-K3 | Uno stato generico ("search unavailable") nasconde il contesto | `research_pipeline_provenance` | ○ | ● rp §4 | ● `ma6` | **3** | — |
| 5.3-K4 | Anti-pattern: sopprimere gli errori o fermare tutto per un solo guasto | `research_pipeline_provenance` | ○ | ● rp §4 | ● `rp7` | **3** | — |
| 5.3-S1 | Restituire contesto d'errore strutturato per il recupero del coordinator | `research_pipeline_provenance` | ● `web_search` → `status: partial` (dal vivo) | ● rp §4 | ● `ma6` | **3** | — |
| 5.3-S2 | Distinguere fallimenti d'accesso e risultati vuoti nel report d'errore | `research_pipeline_provenance` | ● `web_search` | ● rp §4 | ● `rp7` | **3** | — |
| 5.3-S3 | Recupero locale dei guasti transitori, propagazione solo di ciò che resta | `research_pipeline_provenance` | ● `rp/research_backend.py::RESEARCHER_PROMPT` (un nuovo tentativo con un'altra query) | ● rp §4 | ● `rp19` `ma6` | **3** | — |
| 5.3-S4 | Sintesi con annotazioni di copertura: risultati solidi vs aree scoperte | `research_pipeline_provenance` | ● sezione "Coverage gaps", `rp/research_backend.py::check_report` (dal vivo) | ● rp §6 | ● `rp13` | **3** | — |

#### 5.4 · Contesto su codebase grandi — 100% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 5.4-K1 | Degrado del contesto: "pattern tipici" invece delle classi trovate | `claude_code_team_config` | ○ | ● tc §11 | ● `tc9` `hw6` | **3** | — |
| 5.4-K2 | File scratchpad per conservare i risultati chiave | `claude_code_team_config` | ● `tc/verify_live.py::verify_context` (scratchpad scritto dal vivo) | ● tc §11 | ● `tc9` `tc13` | **3** | — |
| 5.4-K3 | Delegare ai subagenti l'esplorazione verbosa | `claude_code_team_config` | ● `tc/verify_live.py::verify_skill` (skill in fork, dal vivo) | ● tc §11 | ● `tc9` `tc3` | **3** | — |
| 5.4-K4 | Persistenza dello stato per il crash recovery: export per agente, manifest al ripristino | `research_pipeline_provenance` | ● `rp/state_store.py::save_agent_state`, `load_completed`; `rp/recovery.py::run_once` (dal vivo) | ● rp §7bis | ● `rp15` `rp16` | **3** | — |
| 5.4-S1 | Subagenti per domande specifiche, l'agente principale coordina | `claude_code_team_config` | ● plan mode con subagenti `Agent` (dal vivo) | ● tc §9, §11 | ● `hw6` `tc9` | **3** | — |
| 5.4-S2 | Scratchpad aggiornato e riletto per le domande successive | `claude_code_team_config` | ● `tc/verify_live.py::verify_context` (scritto in fase 1, iniettato in fase 2) | ● tc §11 | ● `tc9` `tc13` | **3** | Dopo `/compact` il modello ha risposto senza rileggere il file (il contenuto era nel riassunto). |
| 5.4-S3 | Riassumere una fase prima dei subagenti della fase successiva | `claude_code_team_config` | ● `tc/verify_live.py::verify_context`, fase 2 con riassunto (0 tool contro 2, dal vivo) | ● tc §11 | ● `tc12` | **3** | — |
| 5.4-S4 | Crash recovery con manifest caricati dal coordinator | `research_pipeline_provenance` | ● `rp/recovery.py::run_once` (crash simulato e ripartenza dal vivo), `rp/recovery_raw_api.py::research_or_reuse` (offline) | ● rp §7bis | ● `rp15` `rp16` | **3** | — |
| 5.4-S5 | `/compact` per ridurre il contesto nelle esplorazioni lunghe | `claude_code_team_config` | ● `tc/verify_live.py::verify_context` (misurato con `get_context_usage`, dal vivo) | ● tc §11 | ● `tc13` | **3** | Su 5 file l'effetto è piccolo (−10% nei messaggi). |

#### 5.5 · Revisione umana e calibrazione della confidenza — 96% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 5.5-K1 | Un'accuratezza aggregata (97%) può nascondere segmenti deboli | `structured_extraction_pipeline` | ● `ex/extraction_core.py::accuracy_by` (dal vivo) | ● ex §7 | ● `ex6` `ex8` | **3** | — |
| 5.5-K2 | Campionamento casuale stratificato delle estrazioni ad alta confidenza | `structured_extraction_pipeline` | ● `ex/extraction_core.py::stratified_sample` | ● ex §7 | ● `ex7` `ex8` | **3** | — |
| 5.5-K3 | Confidenza per campo calibrata su set etichettati | `structured_extraction_pipeline` | ● `ex/extraction_core.py::calibrate_threshold` | ● ex §7 | ● `ex7` | **3** | — |
| 5.5-K4 | Validare per tipo di documento e per campo prima di automatizzare | `structured_extraction_pipeline` | ● `accuracy_by` | ● ex §7 | ● `ex6` | **3** | — |
| 5.5-S1 | Implementare il campionamento stratificato | `structured_extraction_pipeline` | ● `stratified_sample` | ● ex §7 | ● `ex7` | **3** | — |
| 5.5-S2 | Analizzare l'accuratezza per tipo e per campo prima di ridurre la revisione | `structured_extraction_pipeline` | ● `accuracy_by` | ● ex §7 | ● `ex6` | **3** | — |
| 5.5-S3 | Confidenza per campo, poi soglie calibrate su dati etichettati | `structured_extraction_pipeline` | ◐ `field_confidence` + `calibrate_threshold` (soglia unica, non per campo) | ● ex §7 | ● `ex7` | **2,5** | — |
| 5.5-S4 | Mandare in revisione la bassa confidenza e le fonti contraddittorie | `structured_extraction_pipeline` | ● `ex/extraction_core.py::review_reasons` (dal vivo) | ● ex §6 | ◐ `ex8` | **2,5** | — |

#### 5.6 · Provenienza e incertezza nella sintesi — 100% (coperto)

| ID | Obiettivo | Cartelle | C | T | Q | Punti | Cosa manca |
|---|---|---|---|---|---|---|---|
| 5.6-K1 | L'attribuzione si perde nei riassunti senza mapping claim → fonte | `research_pipeline_provenance` | ● `rp/sessions.py` (EnergyWatch attribuito male, dal vivo) | ● rp §3 | ● `ma5` | **3** | — |
| 5.6-K2 | Mapping claim → fonte strutturati, conservati e uniti nella sintesi | `research_pipeline_provenance` | ● `RESEARCHER_PROMPT`, `SYNTHESIZER_PROMPT` | ● rp §3, §6 | ● `ma5` | **3** | — |
| 5.6-K3 | Statistiche in conflitto: annotare con le fonti, non sceglierne una | `research_pipeline_provenance` | ● "Contested findings" verificato da `check_report` | ● rp §6, §6bis | ● `rp11` `ma5` | **3** | — |
| 5.6-K4 | Date di pubblicazione/raccolta per non scambiare un'evoluzione per un conflitto | `research_pipeline_provenance` | ● IEA 2023 vs 2026, "Changes over time" | ● rp §6 | ● `rp8` | **3** | — |
| 5.6-S1 | I subagenti restituiscono mapping claim → fonte (URL, documento, estratto) | `research_pipeline_provenance` | ● `RESEARCHER_PROMPT` | ● rp §3 | ● `ma5` | **3** | — |
| 5.6-S2 | Report con sezioni distinte per risultati consolidati e contestati, con il contesto di metodo | `research_pipeline_provenance` | ● `check_report` (dal vivo) | ● rp §6 | ● `rp14` | **3** | — |
| 5.6-S3 | Analisi completata con i valori in conflitto annotati; il coordinator decide come riconciliarli | `research_pipeline_provenance` | ● `conflicts` in `rp/research_backend.py::RESEARCHER_PROMPT`, blocco `RECONCILIATION` in `COORDINATOR_PROMPT` (dal vivo), campo obbligatorio in `rp/research_raw_api.py::run_synthesizer` | ● rp §6bis | ● `rp11` | **3** | — |
| 5.6-S4 | I subagenti includono le date di pubblicazione o di raccolta | `research_pipeline_provenance` | ● `RESEARCHER_PROMPT` | ● rp §3 | ● `rp8` | **3** | — |
| 5.6-S5 | Rendere ogni tipo di contenuto nel formato adatto (tabelle, prosa, elenchi) | `research_pipeline_provenance` | ● `rp/research_backend.py::SYNTHESIZER_PROMPT`, controllo `numeric_values_in_tables` in `check_report` (dal vivo) | ● rp §6bis | ● `rp12` | **3** | — |

---


## 3. Appendice: tecnologie e In-Scope Topics

Legenda: ✅ coperto (codice o teoria più item) · 🟡 parziale · ❌ assente.

### 3.1 "Technologies and Concepts" (§17)

| Voce della guida | Stato | Dove |
|---|---|---|
| Agent SDK: definizione di agenti, cicli agentici, `stop_reason` | ✅ | `coordinator_agent_basic`, `stop_reason` |
| Agent SDK: hook `PostToolUse`, intercettazione delle tool call | ✅ | `support_agent_escalation` |
| Agent SDK: spawning con il tool Task, `allowedTools` | ✅ | `coordinator_agent_basic`, `research_pipeline_provenance` (semantica di `allowedTools`: §6) |
| MCP: server, tool, risorse, `isError` | ✅ | `claude_code_team_config` (`tickets_mcp_server.py`) |
| MCP: descrizioni dei tool, distribuzione dei tool | ✅ | `support_agent_escalation`, `coordinator_agent_basic` |
| MCP: `.mcp.json`, espansione delle variabili d'ambiente | ✅ | `claude_code_team_config` |
| Claude Code: gerarchia CLAUDE.md, `.claude/rules/` con `paths` | ✅ | `claude_code_team_config` |
| Claude Code: `.claude/commands/` | ✅ | `claude_code_team_config` (`verify_live.py scopes`, dal vivo), item `tc14` |
| Claude Code: `.claude/skills/` con `context: fork`, `allowed-tools`, `argument-hint` | ✅ | `claude_code_team_config` |
| Claude Code: plan mode, esecuzione diretta | ✅ | `claude_code_team_config` |
| Claude Code: `/memory` | ✅ | lista della memoria letta con `get_context_usage()` in `verify_live.py scopes`, item `tc17` |
| Claude Code: `/compact` | ✅ | `claude_code_team_config` (`verify_live.py context`, dal vivo), item `tc13` |
| Claude Code: `--resume`, `fork_session` | ✅ | `research_pipeline_provenance` (con le API dell'SDK; il flag CLI è solo citato) |
| Claude Code: subagente Explore | 🟡 | osservato nel plan mode, teoria e item `tc9` |
| CLI: `-p` / `--print` | 🟡 | codice dal vivo in `ci_code_review`, nessun item (sample question 10) |
| CLI: `--output-format json`, `--json-schema` | ✅ | `ci_code_review` |
| API: `tool_use` con schemi JSON | ✅ | `decision_making`, `structured_extraction_pipeline` |
| API: `tool_choice` `"auto"`, `"any"`, forzato | 🟡 | `auto` e forzato nel codice; `any` solo in teoria e nell'item `dm2` |
| API: valori di `stop_reason`, `max_tokens`, system prompt | ✅ | `stop_reason` (`max_tokens` solo nell'item `sr5`) |
| Batches: −50%, finestra di 24 h, `custom_id`, polling, niente multi-turno | ✅ | `structured_extraction_pipeline` (simulato) |
| JSON Schema: obbligatori vs opzionali, enum, nullable, "other" + dettaglio | ✅ | `structured_extraction_pipeline` |
| JSON Schema: **strict mode** per eliminare gli errori di sintassi | ❌ | mai trattato (`strict: true` nella definizione del tool) |
| Pydantic: validazione, errori semantici, ciclo di retry | ✅ | `structured_extraction_pipeline` |
| Tool built-in: scopi e criteri di scelta | ✅ | `claude_code_team_config`, `hello-world` |
| Few-shot: casi ambigui, generalizzazione | ✅ | `structured_extraction_pipeline`, `support_agent_escalation` |
| Few-shot: **dimostrazione del formato** | ❌ | il repo usa lo schema per il formato, mai il few-shot |
| Prompt chaining | ✅ | `ci_code_review` (il termine compare poco) |
| Context window: budget di token, riassunto progressivo, lost in the middle, estrazione, scratchpad | ✅ | `research_pipeline_provenance`, `support_agent_escalation` (case facts), `claude_code_team_config` (scratchpad dal vivo) |
| Sessioni: ripresa, `fork_session`, sessioni con nome, isolamento del contesto | ✅ | `research_pipeline_provenance`, `ci_code_review` §9 |
| Confidence scoring: per campo, calibrazione, campionamento stratificato | ✅ | `structured_extraction_pipeline` |

### 3.2 "In-Scope Topics" (§17)

| Tema | Sotto-voce | Stato | Dove / cosa manca |
|---|---|---|---|
| Ciclo agentico | controllo su `stop_reason`, risultati dei tool, condizioni di uscita | ✅ | `stop_reason` |
| Orchestrazione multi-agente | coordinator-subagente, decomposizione, esecuzione parallela | ✅ | `coordinator_agent_basic`, `multi_agent_orchestration_parallel`, `research_pipeline_provenance` |
| | **loop di raffinamento iterativo** | ❌ | nessun coordinator ri-delega sui buchi della sintesi (1.2-S3) |
| Contesto dei subagenti | passaggio esplicito del contesto | ✅ | `research_pipeline_provenance` |
| | persistenza dello stato, crash recovery con manifest | ✅ | `research_pipeline_provenance` (`recovery.py`, dal vivo, dal 05/11) |
| Interfacce dei tool | descrizioni efficaci | ✅ | `support_agent_escalation` |
| | separare vs consolidare i tool, nomi che riducono l'ambiguità | 🟡 | `decision_making` §12 ne parla di lato; nessun item |
| Design di tool e risorse MCP | risorse per i cataloghi, tool per le azioni, qualità delle descrizioni | ✅ | `claude_code_team_config` (descrizioni senza item) |
| Configurazione dei server MCP | progetto vs utente, espansione delle variabili | ✅ | `claude_code_team_config` |
| | accesso simultaneo a più server | 🟡 | una riga di teoria; il server `github` non è mai stato avviato |
| Gestione e propagazione degli errori | errori strutturati, transitori vs business vs permessi | ✅ | `support_agent_escalation` |
| | recupero locale prima dell'escalation | 🟡 | `research_pipeline_provenance`, nessun item centrato |
| Escalation | criteri espliciti, preferenza del cliente, lacune di policy | ✅ | `support_agent_escalation` |
| CLAUDE.md | gerarchia, `@import`, `.claude/rules/` con glob | ✅ | `claude_code_team_config` |
| Command e skill | `context: fork`, `allowed-tools`, `argument-hint` | ✅ | `claude_code_team_config` |
| | scope progetto vs utente | ✅ | `verify_live.py scopes` (dal vivo, dal 05/11), item `tc14`, `tc15` |
| Plan mode | valutazione della complessità, decisioni architetturali, modifiche a un file | ✅ | `claude_code_team_config` |
| Raffinamento iterativo | esempi di I/O | 🟡 | teoria più item `tc7` |
| | iterazione guidata dai test, interview pattern, problemi in sequenza o insieme | 🟡 | solo teoria (tc §10), nessun item |
| Output strutturato con `tool_use` | schema, `tool_choice`, campi nullable | ✅ | `structured_extraction_pipeline`, `decision_making` |
| Few-shot | casi ambigui | ✅ | `structured_extraction_pipeline` |
| | coerenza del formato, riduzione dei falsi positivi | ❌ / 🟡 | 4.2-S2, 4.2-S3 |
| Batch | quando usare la Batches API, tolleranza alla latenza | 🟡 | teoria, nessun item (sample question 11) |
| | gestione dei fallimenti per `custom_id` | ✅ | `structured_extraction_pipeline` |
| Ottimizzazione della context window | taglio dell'output dei tool, ordine sensibile alla posizione | ✅ | `research_pipeline_provenance` |
| | estrazione strutturata dei fatti | ✅ | case facts in `support_agent_escalation` (dal 05/11) |
| Revisione umana | calibrazione, campionamento stratificato, accuratezza per segmento | ✅ | `structured_extraction_pipeline` |
| Provenienza | claim → fonte, dati temporali, conflitti annotati, buchi di copertura | ✅ | `research_pipeline_provenance` |

### 3.3 Fuori perimetro (§17, Out-of-Scope)

Parti del materiale che la guida esclude dall'esame. Non vanno rimosse, ma non meritano tempo di ripasso:

- **Autenticazione** (sezione "API key vs sessione CLI" in `stop_reason`, `decision_making` e negli altri confronti SDK/raw). È fuori perimetro, e in più l'affermazione è imprecisa (§6, A19).
- **Streaming** (`include_partial_messages`, `StreamEvent` in `stop_reason`): "Streaming API implementation" è fuori perimetro.
- **Costi e confronti di spesa** fra varianti (`narrow_task_decomposition`, `dynamic_selection`): "API pricing calculations" è fuori perimetro. Fanno eccezione il −50% dei batch e il ragionamento sulle chiamate evitate, che sono in perimetro.
- **Fondamenti di asyncio** (item `hw5`, `ma3`, dominio "-"): utili per il codice, non misurati all'esame.

---

## 4. Scenari ed esercizi

### 4.1 I sei scenari d'esame (§5)

All'esame ne escono 4 su 6.

| Scenario | Cartelle | Copertura dei TS primari | Cosa resta scoperto |
|---|---|---|---|
| 1 · Customer Support Resolution Agent | `support_agent_escalation` (stessi tool della guida: `get_customer`, `lookup_order`, `process_refund`, `escalate_to_human`), `decision_making`, `coordinator_agent_basic` | alta (1.4, 1.5, 2.1, 2.2, 5.2) | indagine in parallelo sulle richieste multiple (1.4-S2: teoria e item `se16`, nessun codice). Chiuso il 16/11 in teoria e item: parole chiave del system prompt (2.1-K4) |
| 2 · Code Generation with Claude Code | `claude_code_team_config` | alta su 3.1-3.4, media su 3.5 (81% dal 16/11) | raffinamento iterativo chiuso in teoria e item, senza esercizio dal vivo |
| 3 · Multi-Agent Research System | `research_pipeline_provenance`, `multi_agent_orchestration_parallel`, `narrow_task_decomposition` | alta su 1.3, 1.7, 5.3, 5.6 | la guida ha **quattro** ruoli (ricerca web, analisi documenti, sintesi, report), il codice tre; dal 24/11 la teoria li spiega tutti e quattro (rp §1bis). Loop di raffinamento (1.2-S3), copertura incompleta (1.2-K4, sample question 7) e `verify_fact` (2.3-S3, sample question 9): chiusi il 16/11 in teoria e item, non nel codice |
| 4 · Developer Productivity with Claude | `claude_code_team_config`, `hello-world` | media-alta | piano adattivo (1.6-S3) e moduli wrapper (2.5-S5) chiusi il 16/11 in teoria e item; boilerplate e automazione di task ripetitivi: dal 24/11 mappati sui concetti esistenti in hw §2bis, senza codice |
| 5 · Claude Code for Continuous Integration | `ci_code_review` | alta (3.6, 4.1, 4.6) | chiusi il 16/11 in teoria e item: `-p`, few-shot per formato e falsi positivi, `detected_pattern`. Generazione di test solo in teoria |
| 6 · Structured Data Extraction | `structured_extraction_pipeline`, `decision_making` | alta (4.3, 4.4, 5.5) | strict mode. Chiusi il 16/11 in teoria e item: `unclear`, tool forzato prima dell'arricchimento, batch vs sincrono (sample question 11), campione prima del batch |

### 4.2 I quattro Preparation Exercises (§8)

| Esercizio | Cartella | Passi coperti | Passi scoperti o parziali |
|---|---|---|---|
| 1 · Multi-tool agent con escalation | `support_agent_escalation` | 4 su 5: tool con descrizioni distinte (due simili), ciclo su `stop_reason`, errori strutturati, hook con reindirizzamento | 🟡 richieste multiple: gestite dal vivo, ma senza scomposizione esplicita né indagine in parallelo |
| 2 · Claude Code per un team | `claude_code_team_config` | 4 su 5: CLAUDE.md di progetto, rules con glob, skill con `context: fork` e `allowed-tools`, plan mode vs diretto | 🟡 server MCP personale in `~/.claude.json`: solo un file d'esempio, non installato; la verifica "entrambi disponibili insieme" non è stata fatta |
| 3 · Pipeline di estrazione | `structured_extraction_pipeline` | 5 su 5 | 🟡 batch solo simulato (manca la chiave); few-shot su "citazioni inline vs bibliografie" non presente (usati narrativo vs tabella) |
| 4 · Pipeline di ricerca multi-agente | `research_pipeline_provenance` | 5 su 5 | 🟡 la latenza parallelo vs sequenziale è misurata solo offline; con l'SDK le deleghe sono arrivate in risposte separate |

---

## 5. Le dodici sample question (§9)

| # | TS | Trappola | Il materiale ti prepara? | Item gemello nella banca |
|---|---|---|---|---|
| 1 | 1.4 | prompt al posto del prerequisito programmatico | sì in teoria e codice (se §3) | **nessuno** (1.4-S1) |
| 2 | 2.1 | descrizioni minime | sì | `se1` |
| 3 | 5.2 | sentiment e confidenza come criterio di escalation | sì (se §7, esteso il 04/11) | `se10` |
| 4 | 3.2 | dove mettere un command condiviso | sì (tc §4, dal vivo dal 05/11) | `tc14` |
| 5 | 3.4 | plan mode per una ristrutturazione | sì | `tc6` |
| 6 | 3.3 | glob in `.claude/rules/` vs CLAUDE.md di directory | sì | `tc5` |
| 7 | 1.2 | decomposizione stretta = copertura incompleta | **no**: nel repo "stretta" vuol dire troppo granulare | `ma1` |
| 8 | 5.3 | errore strutturato vs stato generico | sì | `ma6`, `rp7` |
| 9 | 2.3 | tool trasversale ristretto (`verify_fact`) | no in teoria né in codice | `co6` (simile) |
| 10 | 3.6 | `-p` contro `CLAUDE_HEADLESS` | sì (ci §1) | **nessuno** |
| 11 | 4.5 | batch sì per il report notturno, no per il pre-merge | sì in teoria (ex §5) | **nessuno** |
| 12 | 4.6 / 1.6 | multi-pass contro un contesto più grande | sì | `ci7` |

Al 04/11 quattro sample question non avevano un item gemello nella banca (1, 4, 10, 11), e tre di queste (Q1, Q10, Q11) erano fra gli errori della baseline del 30/09. Dal 05/11 la 4 ha `tc14`; le altre tre arrivano con i pacchetti #5, #6 e #9.

---

## 6. Correttezza tecnica

Ogni affermazione è stata verificata il 04/11/2026 contro la documentazione ufficiale attuale (code.claude.com/docs, platform.claude.com/docs, sorgente di `claude-agent-sdk-python`, specifica MCP). Le righe sono ordinate per impatto sull'esame.

**Regola per l'esame.** La guida è di luglio 2026. Dove la documentazione è cambiata dopo, all'esame vale la formulazione della guida. Ma il materiale non deve insegnare come fatto ciò che oggi è falso.

### 6.1 Da correggere: il materiale dice una cosa che la documentazione smentisce

| # | Affermazione nel materiale | Dove | Cosa dice la documentazione | Impatto |
|---|---|---|---|---|
| E1 | Senza `setting_sources` l'SDK non carica nessuna configurazione; CLAUDE.md richiede anche il preset `claude_code` | `claude_code_team_config/CONCETTI.md` §1, §13; item **`tc10`** | Con `setting_sources` non impostato l'SDK carica user, project e local, come la CLI. Per spegnere tutto si passa `[]`. CLAUDE.md dipende dalla sorgente `project`, non dal preset | **alto**: la risposta "corretta" di `tc10` è sbagliata oggi. Era anche la domanda Q8 della diagnostica del 04/11 |
| E2 | `AssistantMessage` non espone `stop_reason`; per vederlo servono `include_partial_messages=True` e `StreamEvent` | `stop_reason/CONCETTI.md` §4, §8, concetto centrale; item **`sr2`** | `AssistantMessage` ha un proprio campo `stop_reason` per turno | medio: `sr2` insegna un workaround che non serve più (era vero nella versione dell'SDK usata il 27/08) |
| E3 | `allowed_tools` è una whitelist: limita l'agente ai tool elencati | `hello-world/CONCETTI.md` §3, §9, concetto centrale | `allowed_tools` **pre-approva** (niente richiesta di permesso); i tool non elencati restano disponibili. Si limita con `tools`, `disallowed_tools` o `AgentDefinition.tools` | medio. La guida (1.3-K1, esercizio 4) usa "allowedTools must include Task": all'esame vale quella frase |
| E4 | `allowed-tools` nel frontmatter della skill limita i tool | `claude_code_team_config/CONCETTI.md` §5; item `tc4` | Pre-approva i tool per la durata della skill; la restrizione è `disallowed-tools` | basso per l'esame: la guida (3.2-S3) dice "restrict", quindi `tc4` resta corretto per l'esame. Va annotato |
| E5 | L'Agent SDK riusa la sessione della CLI `claude`, l'API grezza richiede `ANTHROPIC_API_KEY` | `stop_reason` §10, `decision_making` §9 e tutti i confronti SDK/raw | La documentazione chiede `ANTHROPIC_API_KEY` (o Bedrock, Vertex, Foundry) anche per l'SDK, e vieta ai prodotti di terze parti il login claude.ai | nullo per l'esame (fuori perimetro). Nel repo ha funzionato in locale, ma non è il percorso documentato |
| E6 | `disallowed_tools` "verificato inefficace" con tool MCP + `agents` | `coordinator_agent_basic/CONCETTI.md` §10 | Un nome nudo in `disallowed_tools` rimuove il tool dalla richiesta | basso. Probabile effetto della versione usata il 04/09: da riverificare prima di insegnarlo come regola |

### 6.2 Da aggiornare: corretto per la guida, superato o incompleto nella documentazione

| # | Tema | Materiale | Documentazione attuale |
|---|---|---|---|
| U1 | MCP: tool di tutti i server disponibili insieme (2.4-K3) | tc §7 | Con la tool search attiva (default) gli schemi vengono caricati su richiesta. All'esame vale la guida |
| U2 | Scope MCP | progetto e utente | esiste anche lo scope **local** (default, in `~/.claude.json` per progetto); precedenza local > project > user |
| U3 | `tool_choice` `any` / forzato | `decision_making`, `structured_extraction_pipeline` | sui modelli più recenti (Opus 5.5, Sonnet 5.5, Fable 5.1) `any` e il tool forzato rispondono 400; con extended thinking manuale sono rifiutati. All'esame vale la guida (4.3-K2) |
| U4 | Output strutturato nell'API grezza | `output_config={"format": ...}` (dm §15) | confermato: `output_config.format` è GA, `output_format` è deprecato nell'API. Nell'Agent SDK l'opzione resta `output_format` |
| U5 | Hook `PostToolUse` | `updatedMCPToolOutput` (se §5) | funziona ancora, ma il campo attuale è `updatedToolOutput`, valido per ogni tool |
| U6 | `permission_mode` | `plan`, `acceptEdits` | sei valori: `default`, `acceptEdits`, `plan`, `dontAsk`, `bypassPermissions`, `auto` |
| U7 | Command | separati dalle skill (tc §4) | i command sono confluiti nelle skill: `.claude/commands/x.md` e `.claude/skills/x/SKILL.md` creano entrambi `/x`; i vecchi file funzionano ancora |
| U8 | CLAUDE.md di sottocartella | "si aggiunge" (tc §1) | corretto, e si carica **su richiesta** quando Claude tocca un file della cartella; esistono anche `CLAUDE.local.md` e un CLAUDE.md di policy gestita. `@import` ha profondità massima 4 |
| U9 | Sessioni con nome | `rename_session()` dell'SDK (rp §7) | in CLI il nome si dà con `claude -n/--name` o `/rename`; `--fork-session` con `--resume`; `/branch` per biforcare dentro la sessione |
| U10 | Message Batches | 24 ore, `custom_id`, niente multi-turno | confermato. Precisazioni: i risultati restano scaricabili 29 giorni; il tool use è ammesso nei batch, ma i tool client non vengono eseguiti a metà richiesta |

### 6.3 Confermato dalla documentazione

Naming `mcp__<server>__<tool>`; `output_format` e `ResultMessage.structured_output`; nessun `tool_choice` in `ClaudeAgentOptions`; `can_use_tool` con `ToolPermissionContext.agent_id` (`None` per l'agente principale); `allowed_tools` approva prima di `can_use_tool`; `tools=[]` spegne anche il tool `Agent`; firma degli hook e `permissionDecision: "deny"`; `resume` + `fork_session=True`, `rename_session`, `delete_session`; `isError` nei tool MCP; subagenti in background con `TaskStartedMessage` / `TaskNotificationMessage` e `parent_tool_use_id`; `total_cost_usd`, `num_turns`, `session_id`; il tool di spawning si chiama `Agent` (prima `Task`); `-p`, `--output-format json`, `--json-schema` → `structured_output`; `--setting-sources`, `--no-session-persistence`, `--tools` vs `--allowedTools`; `.claude/rules/` con `paths`; `/memory`; `${VAR}` e `${VAR:-default}`; `ListMcpResourcesTool` / `ReadMcpResourceTool`; subagente Explore; `/compact`; `CLAUDE_HEADLESS` e `--batch` inesistenti; GitHub Action `anthropics/claude-code-action`.

### 6.4 Non verificabile

- `output_format` implementato con un tool interno `StructuredOutput` che può richiedere 2 turni (`max_turns=1` fallisce): osservato nei log di tre task, ma assente dalla documentazione e dal sorgente pubblico. L'item **`ma4`** ne fa la risposta corretta: tenerlo come osservazione, non come regola d'esame.

### 6.5 Temi vicini che la documentazione aggiunge e il materiale non tratta

Non sono nella guida, quindi non sono prioritari: memoria automatica (`MEMORY.md`), `AGENTS.md`, `/context`, `--bare` e `--permission-prompts none` per la CI, `/clear` vs `/compact`, `disallowed-tools` nelle skill, il campo `subtype` di `ResultMessage` (es. `error_max_structured_output_retries`).

---

## 7. Discrepanze con le coperture dichiarate

Coperture scritte nel repository che questa analisi non conferma. Sono solo segnalate: le correzioni sono nel §8.

| Dove | Cosa dice | Cosa risulta qui |
|---|---|---|
| Blueprint, titleblock e `#copertura` | "≈95% del peso d'esame"; tutti i TS `cov` tranne 3.5, 4.5, 5.4 | **Riallineato il 05/11** (rev. 17): il blueprint mostra ora la copertura per obiettivo e lo stato di ogni TS con le soglie di questo documento. Al 04/11 era 81,9% pesato per obiettivo. Con la soglia dell'85% sono parziali anche **1.2, 1.4, 1.6, 2.1, 2.3, 2.4, 3.2, 4.2, 4.3, 4.4, 5.6**; **3.5** è scoperto (44%). 4.5 arriva al 75%, 5.4 al 59% |
| `CONCETTI.md` (root), "Copertura" | crash recovery con manifest "solo in teoria" | al 04/11 nessun file ne parlava. **Corretto il 05/11**: crash recovery costruito in `research_pipeline_provenance`, e la sezione rimanda a questo documento |
| `PIANO_STUDIO.md` §2 | 1.2 ✅ "coperto" | 1.2-S3 (raffinamento iterativo) è a 0, e 1.2-K4 è inteso in un altro senso |
| `narrow_task_decomposition` (nome e §1) | "narrow" = troppo granulare | nella guida "overly narrow" = copertura incompleta (1.2-K4, sample question 7) |
| `dynamic_selection/CONCETTI.md`, nota iniziale | "il PDF della guida non era leggibile": mappatura non verificata | verificata qui: 1.6 e 1.2 sono corretti; la nota si può togliere |
| Matrice `Q n` | ogni TS ha almeno un item | vero, ma 2.1, 3.3, 3.4, 3.5, 4.2 hanno **un solo** item, e 35 obiettivi su 240 non ne hanno nessuno |

---

## 8. Gap prioritizzati e rimedi

Priorità = peso del dominio × punti mancanti. Il rimedio è il più piccolo che chiude il gap: una sezione di teoria più un item, quasi sempre; codice nuovo solo dove la guida chiede di saperlo **fare**. Ogni pacchetto è assegnato a una sessione di `PIANO_STUDIO.md`.

### 8.0 Prima della sessione #4 (correzioni di affidabilità) — ✅ fatto il 04/11/2026

- [x] **E1** `setting_sources`: `claude_code_team_config/CONCETTI.md` §13, `verify_live.py` (docstring e commento sul preset), `PIANO_STUDIO.md`; item **`tc10`** riscritto (ora lo script passa `["user"]`).
- [x] **E2** `stop_reason` su `AssistantMessage`: `stop_reason/CONCETTI.md` §4, §6, §8, §12 e concetto centrale; commenti di `weather_example.py`, `lib/sdk_parser.py`, `shared/raw_api_logger.py`; `stop_reason/README.md`; righe "Visibilità di `stop_reason`" in `narrow_task_decomposition` e `dynamic_selection`; item **`sr2`** riscritto.
- [x] **E3** `allowed_tools` non è una whitelist: `hello-world/CONCETTI.md` §3, §6, §9, tabelle e concetto centrale; commento di `hello-world/main.py`; `CONCETTI.md` alla root.
- [x] **E4** `allowed-tools` delle skill annotato (guida vs documentazione): `claude_code_team_config/CONCETTI.md` §5, `scaffold-migration/SKILL.md`, razionali di `tc4`.
- [x] **U1-U2** scope local e tool search annotati in `claude_code_team_config/CONCETTI.md` §7; **U3** limiti di `tool_choice` annotati in `decision_making` §8 e `structured_extraction_pipeline` §8.
- [x] **`ma4`** e i testi su `StructuredOutput` (`decision_making` §8, `multi_agent_orchestration_parallel` §7, `structured_extraction_pipeline` §8) riformulati come osservazione non documentata.
- [x] Nota di non verificabilità di `dynamic_selection/CONCETTI.md` sostituita dalla mappatura verificata.
- [x] Blueprint: testi dei concetti, snippet, sorgenti incorporati e i quattro item, rev. 15.
- [x] **23/11:** U4 (`output_config` GA, `output_format` deprecato nell'API) in `decision_making` §8 e `structured_extraction_pipeline` §8; U5 (`updatedToolOutput`) in `support_agent_escalation` §5 e §elementi tecnici; U6 (i sei `permission_mode`) in `claude_code_team_config`, elementi tecnici; U9 (`-n`/`/rename`, `--fork-session`, `/branch`) in `research_pipeline_provenance` §7; U10 (29 giorni, tool client nei batch) in `structured_extraction_pipeline` §5; riga di `CLAUDE.md` su `stop_reason` corretta. (U7 e U8 erano già nella teoria dal 05/11.)
- [ ] Non fatto, fuori perimetro d'esame: E5 (autenticazione), E6 (`disallowed_tools`, da riverificare dal vivo).

### 8.1 Pacchetti per sessione

> Dal 16/11 tutti i pacchetti sono chiusi. Per #5-#9 il rimedio è stato più piccolo di quello previsto qui sotto: teoria nei `CONCETTI.md` e item, **senza** il codice indicato (loop di raffinamento, `detected_pattern`, few-shot in `ci_code_review`), per lasciare il tempo allo studio. Il 23/11 anche gli ultimi quattro obiettivi a 1,5/3 (1.4-S2, 2.3-S2, 4.2-S4, 4.2-S5) hanno avuto un item regolare e sono a 2,5.

| Sessione | Obiettivi | Rimedio proporzionato |
|---|---|---|
| **#2** · ven 06/11 · D5 (1) — ✅ chiuso il 04/11 | 5.2-S3, 5.2-K3, 5.3-S4, 5.6-S2, 5.6-S3, 5.6-S5 (+ 5.1-K4, 5.6-K3) | fatto: scenario `frustrated` a due messaggi in `support_agent_escalation` (SDK dal vivo, raw offline); conflitti annotati e riconciliati dal coordinator, valori in tabella in `research_pipeline_provenance` (dal vivo, 7/7 controlli); sezioni se §7, §7bis e rp §6, §6bis; 7 item (`se9`-`se11`, `rp11`-`rp14`) |
| **#3** · lun 09/11 · D5 (2) — ✅ chiuso il 05/11 | 5.4-K4, 5.4-S4, 5.4-S3, 5.4-S5, 5.1-S2 (+ 5.4-S2, 5.1-S1) | fatto: crash recovery con stato per agente e manifest (`recovery.py` dal vivo, `recovery_raw_api.py` offline); scratchpad, `/compact` e riassunto fra fasi misurati dal vivo (`verify_live.py context`); case facts per ordine in `support_agent_escalation` (hook `UserPromptSubmit`, system prompt raw), con la correzione della finestra di reso decisa dal backend; sezioni rp §7bis, tc §11, se §7ter; 5 item (`rp15`, `rp16`, `tc12`, `tc13`, `se12`) |
| **#4** · mer 11/11 · D3 (1) — ✅ chiuso il 05/11 | 3.2-K1, 3.2-S1, 3.2-K4, 3.2-S5, 3.1-S4 | fatto: `verify_live.py scopes` dal vivo (due cartelle `~/.claude` con `CLAUDE_CONFIG_DIR`: command e skill visti da ciascuno; memoria dell'avvio con `get_context_usage()`; CLAUDE.md di sottocartella caricato su richiesta); U7 e U8 nella teoria (tc §1, §4, §6); 4 item (`tc14`-`tc17`) |
| **#5** · ven 13/11 · D3 (2) — ✅ chiuso il 16/11 (teoria + item) | **3.5 intero**, 3.6-K1, 3.6-S1, 3.4-S4 | TS più scoperto del D3: un piccolo esercizio dal vivo in Claude Code (TDD con i test che falliscono, interview pattern) più 3-4 item; item su `-p` (sample Q10); item "plan, poi esecuzione" |
| **#6** · lun 16/11 · D1 — ✅ chiuso il 16/11 (teoria + item) | **1.2-S3, 1.6-S3**, 1.2-K4, 1.4-S1, 1.4-S2, 1.2-S2, 1.3-S4, 1.6-K3 | loop di raffinamento nel coordinator di `research_pipeline_provenance` (ri-delega sui coverage gap); teoria su "stretta = copertura" con la sample Q7; item sul prerequisito (sample Q1); teoria sul piano adattivo per un legacy |
| **#7** · mer 18/11 · D2 — ✅ chiuso il 16/11 (teoria + item) | **2.1-K4, 2.1-S4, 2.5-S5**, 2.1-S3, 2.3-S2, 2.3-S3, 2.3-S4, 2.4-K3, 2.4-S3, 2.4-S4 | teoria e item sulle parole chiave del system prompt che scavalcano le descrizioni; split vs consolidamento dei tool; `verify_fact` (sample Q9); `fetch_url` → `load_document`; tracciamento attraverso i wrapper |
| **#8** · ven 20/11 · D4 (1) — ✅ chiuso il 16/11 (teoria + item) | **4.2-S2**, 4.2-S3, 4.2-S4, 4.2-S5, 4.3-S3, 4.3-S5, 4.3-S6, strict mode | few-shot per il formato dei finding (estensione di `ci_code_review`); few-shot "accettabile vs problema"; enum `unclear`; strict mode; tool forzato e poi arricchimento |
| **#9** · lun 23/11 · D4 (2) — ✅ chiuso il 16/11 (teoria + item) | **4.4-K3, 4.4-S3**, 4.5-K2, 4.5-S1, 4.5-S4, 4.6-S3 | campo `detected_pattern` nei finding di `ci_code_review`; item batch vs pre-merge (sample Q11); item sul campione prima del batch; confidenza per finding |

### 8.2 Classifica completa degli obiettivi sotto 3/3

Ricalcolata il 24/11 sui punteggi attuali (priorità = peso del dominio × punti mancanti). Fino al 23/11 qui c'era la classifica del 05/11. Tutti gli obiettivi qui sotto hanno già un item: quello che manca è soprattutto codice eseguito.

| # | ID | Obiettivo | Punti | Priorità |
|---|---|---|---|---|
| 1 | 1.2-S3 | Loop di raffinamento: il coordinator valuta la sintesi, ri-delega sui buchi, ri-sintetizza | 2/3 | 27 |
| 2 | 1.6-S3 | Task aperti ("aggiungi test a un legacy"): mappare, priorità, piano che si adatta | 2/3 | 27 |
| 3 | 3.5-S1 | 2-3 esempi di input/output per chiarire la trasformazione | 2/3 | 20 |
| 4 | 3.5-S2 | Suite di test (comportamento, casi limite, prestazioni) prima dell'implementazione | 2/3 | 20 |
| 5 | 3.5-S3 | Interview pattern su invalidazione della cache, modi di fallire | 2/3 | 20 |
| 6 | 3.5-S4 | Casi di test con input e output attesi per i casi limite (null nelle migrazioni) | 2/3 | 20 |
| 7 | 3.5-S5 | Problemi che interagiscono in un messaggio unico vs iterazione sequenziale | 2/3 | 20 |
| 8 | 3.6-S4 | File di test esistenti nel contesto per non generare test duplicati | 2/3 | 20 |
| 9 | 3.6-S5 | Standard di test e fixture in CLAUDE.md per test di valore | 2/3 | 20 |
| 10 | 4.1-S2 | Disattivare temporaneamente le categorie rumorose mentre si migliora il prompt | 2/3 | 20 |
| 11 | 4.2-S2 | Few-shot che mostrano il formato (posizione, problema, severità, correzione) | 2/3 | 20 |
| 12 | 4.3-S2 | `tool_choice: "any"` con più schemi e tipo di documento ignoto | 2/3 | 20 |
| 13 | 4.4-S3 | Aggiungere `detected_pattern` ai finding per studiare i falsi positivi | 2/3 | 20 |
| 14 | 4.5-S1 | API sincrona per i controlli bloccanti, batch per le analisi notturne | 2/3 | 20 |
| 15 | 4.5-S4 | Raffinare il prompt su un campione prima del batch su grandi volumi | 2/3 | 20 |
| 16 | 2.1-S4 | Rivedere il system prompt per istruzioni che scavalcano le descrizioni | 2/3 | 18 |
| 17 | 2.3-S3 | Tool trasversali limitati per bisogni frequenti, casi complessi via coordinator | 2/3 | 18 |
| 18 | 2.5-S3 | Read del file intero + Write quando Edit non trova un'ancora univoca | 2/3 | 18 |
| 19 | 2.5-S5 | Tracciare l'uso di una funzione attraverso moduli wrapper (nomi esportati, poi ricerca) | 2/3 | 18 |
| 20 | 1.3-K3 | `AgentDefinition`: descrizione, system prompt, restrizione dei tool | 2,5/3 | 13,5 |
| 21 | 1.3-S4 | Prompt del coordinator con obiettivi e criteri di qualità, non procedure passo-passo | 2,5/3 | 13,5 |
| 22 | 1.4-S2 | Richieste multiple: scomporre, indagare **in parallelo** con contesto condiviso, sintesi unica | 2,5/3 | 13,5 |
| 23 | 1.6-S1 | Scegliere il pattern: chaining per review prevedibili, dinamico per indagini aperte | 2,5/3 | 13,5 |
| 24 | 3.2-S3 | `allowed-tools` nel frontmatter per limitare i tool della skill | 2,5/3 | 10 |
| 25 | 3.2-S4 | `argument-hint` per chiedere il parametro mancante | 2,5/3 | 10 |
| 26 | 3.4-S3 | Explore per le fasi di scoperta, per non esaurire il contesto | 2,5/3 | 10 |
| 27 | 3.4-S4 | Plan mode per indagare, poi esecuzione diretta del piano | 2,5/3 | 10 |
| 28 | 4.2-K3 | Few-shot per generalizzare a casi nuovi, non solo a quelli previsti | 2,5/3 | 10 |
| 29 | 4.2-S3 | Few-shot che distinguono pattern accettabili da problemi veri (meno falsi positivi) | 2,5/3 | 10 |
| 30 | 4.2-S4 | Few-shot su strutture documentali diverse (citazioni inline vs bibliografie) | 2,5/3 | 10 |
| 31 | 4.2-S5 | Few-shot su formati vari contro le estrazioni vuote/null di campi obbligatori | 2,5/3 | 10 |
| 32 | 4.3-S1 | Tool di estrazione con schema come input, dati letti dal `tool_use` | 2,5/3 | 10 |
| 33 | 4.3-S3 | Forzare `extract_metadata` prima dei passi di arricchimento | 2,5/3 | 10 |
| 34 | 4.3-S5 | Enum `"unclear"` per i casi ambigui e `"other"` + dettaglio | 2,5/3 | 10 |
| 35 | 4.6-S1 | Una seconda istanza indipendente rivede il codice senza il contesto del generatore | 2,5/3 | 10 |
| 36 | 4.6-S3 | Passate di verifica con confidenza auto-dichiarata per ogni finding, per instradare | 2,5/3 | 10 |
| 37 | 2.1-S2 | Rinominare i tool ed eliminare la sovrapposizione funzionale | 2,5/3 | 9 |
| 38 | 2.1-S3 | Spezzare un tool generico in tool specifici con contratti di I/O | 2,5/3 | 9 |
| 39 | 2.3-K2 | Agenti con tool fuori specializzazione li usano male (sintesi che cerca sul web) | 2,5/3 | 9 |
| 40 | 2.3-S2 | Sostituire tool generici con alternative vincolate (`fetch_url` → `load_document`) | 2,5/3 | 9 |
| 41 | 2.3-S4 | Tool forzato per garantire un primo passo, poi i passi successivi nei turni dopo | 2,5/3 | 9 |
| 42 | 2.3-S5 | `tool_choice: "any"` per garantire una chiamata invece del testo | 2,5/3 | 9 |
| 43 | 2.4-K3 | I tool di tutti i server sono scoperti alla connessione e disponibili insieme | 2,5/3 | 9 |
| 44 | 2.4-S2 | Server personali/sperimentali in `~/.claude.json` | 2,5/3 | 9 |
| 45 | 5.5-S3 | Confidenza per campo, poi soglie calibrate su dati etichettati | 2,5/3 | 7,5 |
| 46 | 5.5-S4 | Mandare in revisione la bassa confidenza e le fonti contraddittorie | 2,5/3 | 7,5 |

---

*I numeri di questo documento sono prodotti dallo stesso script che ha letto la mappatura: coincidono per costruzione. Dati intermedi (obiettivi estratti dalla guida, mappatura, calcolo) generati in una cartella temporanea della sessione del 04/11.*
