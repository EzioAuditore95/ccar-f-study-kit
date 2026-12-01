# hello-world: Claude Agent SDK vs API Anthropic raw — Guida ai concetti

Documento di riferimento per riprendere in mano i concetti visti in
questo task, che ora ha **due script gemelli** sullo stesso obiettivo
("trova e correggi un bug in uno script Ruby"):

- `main.py` — Claude Agent SDK. A differenza di `stop_reason/`, qui non
  c'è nessun tool "custom": l'agente usa direttamente gli strumenti
  **built-in** dell'SDK (`Read`, `Edit`, `Bash`) per trovare e correggere
  da solo il bug in `hello_world.rb`. Sezioni 1-5.
- `main_raw_api.py` — API Anthropic raw. Stesso obiettivo, ma senza
  nessun tool built-in né harness: tool, ciclo agentico e sicurezza vanno
  scritti a mano. Sezioni 6-9.

Si collega alla guida ufficiale d'esame (`../exam-guide.pdf`): **Domain 2,
Task Statement 2.5** ("Select and apply built-in tools — Read, Write, Edit,
Bash, Grep, Glob — effectively") per la parte `main.py`; **Domain 1, Task
Statement 1.1** (ciclo agentico) resta rilevante anche qui, applicato a un
task di debugging invece che a un tool "dati" come in `stop_reason/`.

---

## 1. Un agente "pronto all'uso" con `query()`

`query()` non serve solo per far rispondere Claude a una domanda: gli si
può dare un **obiettivo** ("trova e correggi il bug in hello_world.rb") e
lui usa gli strumenti disponibili per raggiungerlo da solo — legge file,
capisce cosa non va, modifica il codice, verifica il risultato. È lo
stesso motore agentico di Claude Code, richiamabile da uno script Python.

Non c'è nessun ciclo scritto a mano: come già visto in `stop_reason/`, il
ciclo "Claude decide di usare un tool → il motore lo esegue → il risultato
torna a Claude → si continua finché non ha finito" avviene tutto dentro
`query()`. Qui però lo osserviamo con gli strumenti *built-in*, non con un
tool MCP scritto da noi.

---

## 2. Strumenti built-in vs strumenti custom

Nell'esempio `stop_reason/` il tool (`get_weather`) era una funzione
Python scritta da noi e "impacchettata" come server MCP. Qui invece
l'SDK mette a disposizione un set di strumenti **già pronti**, identici
a quelli che usa Claude Code stesso:

| Tool | Cosa permette |
|---|---|
| `Read` | Leggere il contenuto di un file |
| `Edit` | Modificare un file esistente (sostituzione di stringhe) |
| `Bash` | Eseguire comandi di shell (es. lanciare lo script per verificarlo) |

Non serve scriverne l'implementazione: basta elencarli. Il task ne usa tre;
la guida *(2.5)* ne nomina sei, e gli altri tre completano il quadro:
`Write` crea o riscrive un file intero, `Grep` cerca **dentro** i file,
`Glob` trova file **per nome** (`**/*.test.tsx`). Le regole di scelta sono
in `claude_code_team_config/CONCETTI.md` §12.

## 2bis. Lo scenario 4 dell'esame: Developer Productivity

Lo scenario descrive un agente costruito con l'Agent SDK che aiuta gli
sviluppatori a esplorare codebase sconosciute, capire sistemi legacy,
generare boilerplate e automatizzare task ripetitivi, con i tool built-in
e server MCP. Non ha un task dedicato in questo repository: i suoi item si
risolvono con concetti sparsi in vari task.

| Attività dello scenario | Concetto | Dove |
|---|---|---|
| Esplorare una codebase sconosciuta | Grep per i punti d'ingresso, poi Read seguendo gli `import`, non tutto in anticipo; scoperta verbosa delegata a un subagente; scratchpad su file | tc §11, §12 |
| Capire un sistema legacy | tracciare una funzione attraverso i wrapper; piano che si adatta a ciò che si scopre | tc §12; nt §17 |
| Generare boilerplate | `Write` per i file nuovi, `Edit` per ritoccare quelli esistenti; convenzioni da CLAUDE.md di progetto o da regole con `paths` | tc §1-3 |
| Automatizzare task ripetitivi | un command o una skill di progetto, versionati; `argument-hint` per il parametro; `allowed-tools` per limitare la skill | tc §4-6 |
| Regole da rispettare sempre (niente `git push`, niente file fuori dal repo) | hook o `can_use_tool`, non il prompt | qui §9; se §4 |
| Integrare server MCP | descrizioni ricche, perché l'agente non preferisca Grep; risorse per i cataloghi | tc §7-8 |

Una trappola specifica dell'SDK: un agente costruito con `query()` carica
CLAUDE.md, regole, command e skill del repository solo se
`setting_sources` include `"project"` (tc §13). Senza,
lavora senza nessuna delle convenzioni del team.

---

## 3. `allowed_tools`, `tools`, `disallowed_tools`: chi decide cosa

Dare a un agente accesso illimitato a tutto è rischioso: controllare
**cosa un agente può fare nel mondo reale** è un concetto centrale per la
certificazione. Nell'Agent SDK lo si fa con tre opzioni diverse, da non
confondere:

| Opzione | Cosa fa |
|---|---|
| `tools=[...]` | decide quali tool built-in **esistono** nella sessione (`[]` li spegne tutti) |
| `allowed_tools=[...]` | **pre-approva** i tool elencati: girano senza chiedere il permesso |
| `disallowed_tools=[...]` | **toglie** i tool elencati dalla richiesta al modello |

`ClaudeAgentOptions(allowed_tools=["Read", "Edit", "Bash"])` fa quindi
girare questi tre tool senza conferma. Gli altri tool built-in (`Write`,
`Glob`, `Grep`...) restano disponibili: una loro chiamata passa dal
permission model (e da `can_use_tool`, se c'è), invece di essere approvata
in automatico.

> **Correzione del 04/11/2026.** Una versione precedente chiamava
> `allowed_tools` una "whitelist" che limita l'agente ai tool elencati. La
> documentazione attuale dell'Agent SDK dice che è una lista di
> auto-approvazione. Per l'esame: la guida usa la formula "allowedTools must
> include Task" (Task Statement 1.3), cioè il tool di delega deve essere
> consentito. Va bene ripeterla, ma sapendo che "consentito" qui significa
> "approvato senza conferma".

---

## 4. L'agente lavora in autonomia sul task

Con un solo prompt in linguaggio naturale ("Find and fix the bug in
hello_world.rb"), l'agente ha eseguito da solo una sequenza di passi
senza che nessuno gliela dettasse:

1. Cerca il file (`Bash`, `find`)
2. Lo legge (`Read`)
3. Individua il bug (ragionamento del modello, non un tool)
4. Lo corregge (`Edit`)
5. Verifica che funzioni davvero (`Bash`, esegue lo script)

Questo è il senso di "agente": non risponde e basta, **usa gli strumenti
in sequenza, decidendo lui i passi**, fino a un risultato verificato.

---

## 5. Un bug pratico: la funzione `async` che non veniva mai chiamata

Nella prima versione di `main.py` mancava una riga fondamentale:

```python
asyncio.run(main())
```

Senza questa riga, `async def main(): ...` **definisce** la funzione ma
non la esegue mai — lo script termina subito, senza errori e senza
output. È un errore comune e silenzioso in Python asincrono: `async def`
crea solo una "ricetta", va invocata esplicitamente con `asyncio.run(...)`
(o `await`, se già dentro un contesto asincrono) perché succeda qualcosa.

---

## 6. La versione raw API: nessun harness, nessun default

`main_raw_api.py` risolve lo stesso obiettivo ("trova e correggi il
bug") ma con il pacchetto `anthropic` invece dell'Agent SDK. Qui non
esiste **nessun** tool built-in: `Read`, `Edit` e `Bash` erano pronti
nell'Agent SDK; con l'API grezza vanno ridefiniti a mano come schemi
JSON (`TOOLS` in `main_raw_api.py`) più le funzioni Python che li
eseguono davvero (`execute_read_file`, `execute_edit_file`,
`execute_run_bash`).

Anche il *system prompt* agentico, che l'Agent SDK fornisce di default
(lo stesso di Claude Code), qui va scritto esplicitamente
(`SYSTEM_PROMPT`), altrimenti Claude non saprebbe di dover usare i tool
per esplorare e correggere invece che limitarsi a rispondere a parole.

Infine, nell'Agent SDK sono il motore e il suo permission model a decidere
se un tool può girare: qui il confine (restare dentro la cartella del task)
va costruito a mano — vedi sezione 9.

---

## 7. Il target rigenerato ad ogni run

`hello_world.rb` è il file che modifica `main.py`: a forza di run
precedenti è già stato corretto, quindi non contiene più un bug reale.
Per restare ripetibile e indipendente da quello stato, `main_raw_api.py`
non lo tocca: genera un proprio file, `hello_world_target.rb`, che
`write_buggy_target()` **sovrascrive da zero a ogni esecuzione** con lo
stesso bug deterministico (`put` invece di `puts`).

Questo file va quindi trattato come un artefatto generato — non ha senso
modificarlo a mano o dargli importanza tra un run e l'altro: la prossima
esecuzione lo ricrea sempre uguale.

---

## 8. Il ciclo manuale applicato a un task di debugging

Stesso schema di ciclo agentico manuale visto in
`stop_reason/weather_example_raw_api.py` (vedi
`stop_reason/CONCETTI.md`, sezioni 7-9): un `for` che chiama
`client.messages.create(...)`, controlla `response.stop_reason`, ed
esegue e appende a mano i `tool_result`. La differenza è nel tipo di
tool: lì un tool "dati" (`get_weather`), qui tool che leggono/modificano
file ed eseguono comandi — lo stesso identico meccanismo di ciclo si
applica a domini molto diversi.

---

## 9. Sicurezza: cosa manca senza l'harness

Con l'Agent SDK c'è un permission model applicato dal motore: è lui a
decidere se un tool può girare, se va approvato (`allowed_tools`) o se va
chiesto il permesso. Con l'API
grezza, se Claude chiede di eseguire un tool, **il nostro codice lo
esegue e basta** — non c'è nessun livello intermedio che verifichi cosa
sta succedendo, a meno che non lo scriviamo noi.

In `main_raw_api.py`:
- `_resolve_safe_path()` è l'**unica** protezione contro un tool che
  provi a leggere o scrivere fuori dalla cartella del task (es. un
  `file_path` tipo `"../CLAUDE.md"`) — senza, `read_file`/`edit_file`
  potrebbero toccare qualunque file leggibile dal processo Python.
- `run_bash` esegue `subprocess.run(..., shell=True, cwd=TASK_DIR)`
  **senza altra sandbox**: il comando gira con gli stessi permessi dello
  script Python, confinato solo nella directory di lavoro, non nei
  comandi che può eseguire.

Non è un bug: è il punto pedagogico centrale di questa sezione. Nella
pratica reale, questo genere di scelte (cosa può leggere, modificare,
eseguire un agente) è proprio ciò per cui un harness come l'Agent SDK/
Claude Code — con il suo permission model — è spesso preferibile quando
un agente deve toccare il filesystem: quel confinamento, qui scritto a
mano in poche righe per una demo, in produzione richiede molta più cura.

---

## 10. Elementi tecnici del codice

| Elemento | Cos'è |
|---|---|
| `async def` | Definisce una funzione **asincrona**, che può mettersi in pausa (con `await`) senza bloccare il resto del programma. |
| `async for` | Itera su uno **stream asincrono**: riceve ogni messaggio di `query()` non appena è pronto, uno alla volta. |
| `asyncio.run(main())` | Punto di ingresso che avvia effettivamente il ciclo asincrono. Senza questa chiamata, `main()` non viene mai eseguita (vedi punto 5). |
| `query(prompt=..., options=...)` | Funzione del `claude_agent_sdk`: avvia l'agente con un obiettivo testuale e restituisce uno stream di messaggi (`SystemMessage`, `AssistantMessage`, `UserMessage`, `ResultMessage`, ...). |
| `ClaudeAgentOptions(allowed_tools=[...])` | Oggetto di configurazione: qui usato solo per pre-approvare i tre strumenti che servono (sezione 3). |
| `sys.path.insert(0, ...)` | Aggiunge la root del repository a `sys.path` prima di importare `shared`, così l'import funziona indipendentemente dalla cwd da cui si lancia lo script. |
| `configure_logging()` / `log_message(message)` | Da `shared/message_logger.py` (**modulo condiviso tra i task**, non locale a `hello-world/`): formattano lo stream di messaggi in modo leggibile (`=== AssistantMessage ===`, tool_use, tool_result, ...) e li stampano sia a schermo sia su file, in una cartella `logs/` creata dentro **questo task** (`hello-world/logs/`, non `shared/logs/`) — un file `.log` per ogni run, con nome basato sull'orario. `stop_reason/lib/sdk_parser.py` riusa le stesse funzioni per la sua parte comune. |
| `anthropic.Anthropic()` | Client dell'API raw (`main_raw_api.py`). Richiede `ANTHROPIC_API_KEY` nell'ambiente — non eredita la sessione della CLI `claude` (vedi `stop_reason/CONCETTI.md`, sezione 10). |
| `TOOLS` (schemi JSON) + `DISPATCH` / `execute_tool(name, input)` | In `main_raw_api.py`: la definizione dei tre tool custom (`read_file`, `edit_file`, `run_bash`) e il dispatcher che, dato il nome scelto da Claude, chiama la funzione Python giusta e trasforma un'eccezione in `tool_result` con `is_error=True`. |
| `_resolve_safe_path(path_str)` | In `main_raw_api.py`: unica funzione che confina i tool dentro la cartella del task, risolvendo il path e verificando che resti sotto `TASK_DIR` (vedi sezione 9). |
| `subprocess.run(command, shell=True, cwd=TASK_DIR, ...)` | In `main_raw_api.py`, dentro `execute_run_bash`: esegue davvero il comando richiesto da Claude, con `cwd` fisso ma senza altra sandbox. |
| `write_buggy_target()` | In `main_raw_api.py`: rigenera `hello_world_target.rb` con lo stesso bug a ogni run, per rendere la demo ripetibile (vedi sezione 7). |

---

## 11. Mappa concetti → codice

| Concetto | Dove osservarlo |
|---|---|
| Agente autonomo su un obiettivo testuale | `main.py`, chiamata a `query(prompt=...)` |
| Tool pre-approvati (`allowed_tools`) | `main.py`, `ClaudeAgentOptions(allowed_tools=[...])` |
| Ciclo agentico gestito dal motore (non da noi) | `main.py`, `async for message in query(...)` |
| Punto di ingresso asincrono | `main.py`, ultima riga `asyncio.run(main())` |
| Dipendenza esterna necessaria | `requirements.txt` (`claude-agent-sdk`, `anthropic`) |
| Formattazione leggibile dei messaggi (condivisa tra i task) | `../shared/message_logger.py`, funzioni `configure_logging()` e `log_message()` |
| Tool custom scritti a mano (nessun built-in) | `main_raw_api.py`, `TOOLS` + `execute_read_file`/`execute_edit_file`/`execute_run_bash` |
| Ciclo agentico scritto a mano (API raw) | `main_raw_api.py`, funzione `run()`, `for turn in range(...)` |
| Confinamento manuale dei path (sicurezza) | `main_raw_api.py`, `_resolve_safe_path()` |
| Target rigenerato per la ripetibilità | `main_raw_api.py`, `write_buggy_target()` |
| Scenario 4 (Developer Productivity): mappa delle attività sui concetti | teoria, §2bis |

---

## Concetto centrale da portarsi a casa

Con il Claude Agent SDK, **non serve scrivere un tool custom per avere un
agente utile**: bastano gli strumenti built-in (`Read`, `Edit`, `Bash`,
...), pre-approvati con `allowed_tools`, per ottenere un agente capace di
esplorare, ragionare e agire su un obiettivo in linguaggio naturale — lo
stesso motore che alimenta Claude Code, richiamabile in poche righe di
Python.

Con l'API grezza (`main_raw_api.py`), lo stesso obiettivo si raggiunge,
ma **tutta l'infrastruttura che prima era "gratis" va scritta da noi**:
i tool (schema + funzione), il system prompt agentico, il ciclo che
chiama Claude e appende i risultati, e soprattutto il confinamento che
decide cosa l'agente può toccare. Confrontare i due script fianco a
fianco è il modo più diretto per capire quanto lavoro normalmente
invisibile fa un harness come l'Agent SDK — e cosa significa, in
pratica, doverlo rifare a mano.
