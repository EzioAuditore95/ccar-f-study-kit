# coordinator_agent_basic: pattern coordinator-subagente — Guida ai concetti

Questo task si collega alla guida ufficiale d'esame (`../exam-guide.pdf`),
**Domain 1, Task Statement 1.2/1.3**: il pattern **coordinator-subagent**
(un agente principale che orchestra il lavoro delegandolo a subagenti
specializzati, ciascuno con il proprio contesto/tool/prompt). Copre la
versione **base/sequenziale** di quel task statement (un solo livello di
delega, un subagente alla volta); lo spawning **parallelo** di più
subagenti resta fuori scope qui — vedi la voce "Task futuri" nel
`CONCETTI.md` alla root.

Due script, entrambi validi (a differenza di quanto ipotizzato in una
prima versione di questo documento — vedi sezione 9):

- `main.py` — Claude Agent SDK: usa i meccanismi nativi del motore
  (`AgentDefinition`, il tool built-in **Agent**, `can_use_tool`).
- `main_raw_api.py` — API Anthropic raw: lo stesso pattern, riscritto a
  mano come due cicli agentici annidati (sezioni 9-11).

Stesso scenario di `decision_making/` (smistamento di ticket di supporto,
stessi 4 ticket, stesse 8 azioni finali), ma è il **terzo pattern** messo
a confronto sullo stesso problema:

| | `code_driven_example.py` | `model_driven_example.py` | `coordinator_agent_basic/main.py` |
|---|---|---|---|
| Chi classifica | Claude (output strutturato) | — | Claude (coordinator, sceglie un subagente) |
| Chi decide l'azione | `decision_tree.route()`, codice puro | Claude (un tool su otto) | Claude (un subagente specializzato, un tool su 2-3) |
| Quanti "agenti" Claude coinvolti | 1 | 1 | 2 livelli: 1 coordinator + 1 subagente |
| Contesto/tool visti da chi decide l'azione | N/A (è codice) | Tutti e 8 i tool azione, un unico system prompt | Solo i 2-3 tool del proprio subagente, un prompt dedicato |

---

## 1. Perché un terzo pattern, se `model_driven_example.py` già funziona

In `model_driven_example.py` un solo Claude vede **tutti e otto** i tool
azione insieme, con un unico system prompt che elenca le regole di *tutte*
le categorie (billing, technical, account, general). Funziona, ma non
scala: più categorie/azioni si aggiungono, più cresce il numero di tool
tra cui scegliere e più lungo/misto diventa il prompt.

Il pattern **coordinator-subagent** risolve questo scomponendo il
problema su due livelli:

1. Un **coordinator** legge il ticket grezzo e decide SOLO a quale
   subagente specializzato delegarlo — non decide l'azione, non vede (nel
   suo prompt) le regole delle singole categorie.
2. Il **subagente scelto** — con il proprio prompt dedicato e un
   sottoinsieme molto più piccolo di tool (2-3 invece di 8) — riceve il
   ticket e decide l'azione, esattamente come farebbe l'unico agente di
   `model_driven_example.py`, ma con un contesto molto più mirato.

Ogni "specialista" (`billing_agent`, `technical_agent`, `account_agent`,
`general_agent`) è più semplice da scrivere, testare e far evolvere in
isolamento rispetto a un unico system prompt monolitico — è il vantaggio
concettuale principale del pattern secondo la guida d'esame.

---

## 2. Le stesse azioni di model_driven_example.py, partizionate

`ACTION_TOOLS` (CONCETTO 1 nel codice) definisce le stesse otto azioni di
`model_driven_example.py`, con lo stesso helper `_make_action_tool`. La
differenza è in `SUBAGENT_ACTIONS` (CONCETTO 2): mappa ogni subagente al
proprio sottoinsieme (2-3 azioni), rispecchiando gli stessi rami di
`decision_tree.py` — ma qui nessun singolo agente vede l'insieme completo.

---

## 3. `AgentDefinition`: un subagente programmatico

`SUBAGENTS` (CONCETTO 3) definisce quattro `AgentDefinition`, una per
categoria. Punti chiave:

- **Non è un file** `.claude/agents/*.md` su disco: è definito
  interamente in Python, passato a `ClaudeAgentOptions(agents=...)`.
- `description` è ciò che il **coordinator** legge per scegliere quale
  subagente delegare — stesso ruolo giocato dalla `description` di un
  `@tool` in `model_driven_example.py` (CONCETTO 12 di quel task), ma qui
  a scegliere un intero agente, non una singola tool call.
- `prompt` è il system prompt **privato** del subagente: non contiene le
  regole né vede i ticket delle altre categorie.
- `tools` è la lista namespaced (`mcp__triage__...`) delle azioni che
  *quel* subagente può usare — un sottoinsieme, non tutte e otto.
- `model` può essere diverso da quello del coordinator (vedi sezione 4).

---

## 4. Due modelli per due ruoli (CONCETTO 0)

Il coordinator usa `claude-sonnet-5`, i subagenti restano su
`claude-haiku-4-5` (come nel resto del repository). Non è un dettaglio
stilistico: è stato **verificato empiricamente**, eseguendo lo script più
volte, che `claude-haiku-4-5` nel ruolo di coordinator è inaffidabile
proprio nel momento più delicato del pattern — il recupero da un tentativo
di bypass negato (sezione 6). Il compito dei subagenti resta invece
circoscritto (una scelta tra 2-3 tool, con un prompt dedicato), dove haiku
si comporta bene — lo stesso comportamento già visto in
`model_driven_example.py`.

Questo è anche un punto della guida d'esame (Domain 1, Task 1.4/1.5):
allocare più capacità del modello dove il compito è più delicato/ambiguo
(orchestrazione, recupero da errori), non uniformemente ovunque.

---

## 5. Il tool built-in "Agent" e come Claude lo usa

Quando `ClaudeAgentOptions.agents` è valorizzato, il motore espone un tool
built-in chiamato **`Agent`** (verificato empiricamente ispezionando i
`ToolUseBlock` nello stream — non è documentato con questo nome esatto nei
docstring Python dell'SDK, che parlano genericamente di "the Agent tool").
Il coordinator lo chiama con:

```python
Agent(subagent_type="billing_agent", description="...", prompt="...")
```

- `subagent_type` è la **chiave** del dict `agents` scelta da Claude —
  equivalente, concettualmente, a un `ToolUseBlock.name` in
  `model_driven_example.py`, ma qui seleziona un agente invece di
  un'azione.
- `prompt` è il testo che il subagente riceverà come richiesta iniziale
  (qui: il ticket, passato verbatim).

---

## 6. can_use_tool, non allowed_tools: perché la delega va fatta rispettare

> **All'esame vale la guida (1.3-K1).** La guida dice: "`allowedTools` must
> include `Task` for a coordinator to invoke subagents". Se un item descrive
> un coordinator che non riesce a lanciare subagenti, la risposta attesa è
> **aggiungere `Task` ad `allowedTools`** (oggi il tool si chiama `Agent`).
> Quello che segue è un problema diverso, emerso dal codice: come impedire
> al coordinator di usare i tool **azione** che devono restare ai
> subagenti. Le due cose convivono: `Task` va in `allowedTools`, i tool
> azione no.

Qui sta il punto più delicato e più istruttivo del task, emerso solo
testando lo script più volte (non deducibile a priori dalla sola lettura
della documentazione dell'SDK).

**Il problema.** I tool azione (`mcp__triage__...`) vivono su un unico
server MCP in-process (`create_sdk_mcp_server`), registrato — per forza —
nel `mcp_servers` del **coordinator** (livello padre): è stato verificato
che passare il server *solo* dentro `AgentDefinition.mcpServers` di un
subagente fallisce con un errore di serializzazione (`Object of type
Server is not JSON serializable`), perché il server in-process richiede il
trasporto/la connessione della sessione padre. Conseguenza pratica: quei
tool restano **visibili** (come schema di funzione) anche al coordinator,
non solo ai subagenti — la visibilità di un tool MCP è una proprietà
dell'intera sessione, non del singolo subagente.

Questo significa che **mettere i tool azione in `allowed_tools` del
coordinator** (che sembrerebbe il modo naturale di "abilitarli per i
subagenti") li apre *anche* al coordinator stesso — verificato: il
coordinator può chiamarli direttamente, bypassando del tutto la delega,
nonostante il system prompt lo vieti esplicitamente. Un divieto scritto
solo in linguaggio naturale non è un controllo.

**La soluzione: un callback `can_use_tool`.** `ClaudeAgentOptions` accetta
un callback asincrono `can_use_tool(tool_name, tool_input, context) ->
PermissionResult`, dove `context: ToolPermissionContext` espone
`agent_id`: valorizzato quando la chiamata avviene **dentro** un
subagente, `None` quando arriva dal coordinator stesso. `_can_use_tool`
(CONCETTO 5 nel codice) usa esattamente questo per concedere un tool
azione solo se `agent_id is not None` — un controllo effettivo, non
un'istruzione che il modello può ignorare.

**Attenzione allo "shadowing".** L'SDK avvisa (`CanUseToolShadowedWarning`)
se un tool è anche presente in `allowed_tools` come voce "whole tool"
(es. `"Agent"`, senza specifier): in quel caso la chiamata viene
**auto-approvata prima ancora che `can_use_tool` venga consultato**,
rendendo il controllo inutile per quel tool. Per questo `allowed_tools`
contiene *solo* `"Agent"` (che vogliamo comunque sempre permesso, quindi
lo shadowing è innocuo lì) e **non** i nomi dei tool azione, che devono
invece passare sempre dal controllo.

---

## 7. Un'affidabilità imperfetta è essa stessa un concetto da imparare

Sviluppando questo task sono stati osservati, ripetutamente, due modi in
cui un coordinator **non recupera bene** da un tentativo di bypass negato:

1. **Ripetere la stessa chiamata negata**, o provarne un'altra altrettanto
   sbagliata, invece di ritentare con `Agent`.
2. **Arrendersi scrivendo una spiegazione in linguaggio naturale** del
   tipo "Route to: billing_agent" — senza mai chiamare `Agent` per
   davvero.

Il secondo caso è un'istanza diretta di un anti-pattern nominato
esplicitamente nella guida d'esame (Domain 1, Task Statement 1.1):

> Avoiding anti-patterns such as [...] checking for assistant text content
> as a completion indicator

Un testo rassicurante ("ho escalato il tuo ticket") **non è la prova**
che un'azione sia stata davvero eseguita — esattamente il motivo per cui
`decide()` (sotto) non si fida di nessun `TextBlock`: cerca solo
`ToolUseBlock` reali, con il `parent_tool_use_id` giusto.

Due mitigazioni si sono rivelate efficaci nei test:

- **Un mini few-shot nel system prompt**: mostrare la chiamata `Agent(...)`
  ESATTA da fare, non solo descriverla a parole (`COORDINATOR_SYSTEM_PROMPT`).
- **Un modello più capace per il coordinator** (sezione 4).

Nessuna delle due è una garanzia assoluta — restano mitigazioni
probabilistiche sul comportamento del modello, non un controllo. L'unica
vera garanzia in questo script resta `can_use_tool` (sezione 6): se anche
il modello sbagliasse, il tool azione verrebbe comunque negato, non
eseguito per errore.

**Nota per chi esegue lo script**: se compare l'errore `Agent is disabled
for this session, in subagents as well as here`, non è un difetto di
questo codice — è un limite di sicurezza lato piattaforma sulla
profondità/frequenza di spawning di subagenti nella sessione CLI corrente
(osservato ripetutamente durante lo sviluppo di questo stesso task,
eseguendo lo script più volte in rapida successione da dentro un'altra
sessione Claude Code già essa stessa agentica). Aspettare ed eseguire di
nuovo, idealmente da un terminale "pulito" non annidato in un'altra
sessione Claude Code, risolve il problema.

---

## 8. Il subagente gira in modo asincrono, non come una chiamata bloccante

`decide()` (CONCETTO 6) descrive l'ordine osservato nello stream di
`query()` quando il coordinator delega:

1. Il `ToolUseBlock` **Agent** del coordinator (`parent_tool_use_id=None`).
2. Un `UserMessage` di conferma "lanciato in background" — **non** è
   ancora il risultato vero, solo la conferma che il subagente è partito.
3. I messaggi del **subagente stesso** (`AssistantMessage`/`UserMessage`
   con `parent_tool_use_id` uguale all'id di quel `ToolUseBlock` Agent),
   incluso il suo `ToolUseBlock` sull'azione scelta.
4. Un `TaskNotificationMessage` quando il subagente ha finito.
5. Il messaggio di chiusura del coordinator (di nuovo
   `parent_tool_use_id=None`).

Un subagente lanciato tramite `Agent` non è quindi una singola chiamata
sincrona: il motore lo esegue come un vero task, e la sessione padre
riprende solo dopo la notifica di completamento. `shared/message_logger.py`
è stato esteso (branch per `TaskStartedMessage`, `TaskProgressMessage`,
`TaskUpdatedMessage`, `TaskNotificationMessage`, più un tag
`[subagente di tool_use=...]` su `AssistantMessage`/`UserMessage` quando
`parent_tool_use_id` è valorizzato) proprio per rendere visibile questo
ciclo di vita nei log — invisibile con il logging "base" degli altri task,
che non lo prevedeva.

`decide()` distingue un `ToolUseBlock` "Agent" del **coordinator** da un
`ToolUseBlock` azione con lo stesso nome ma generato **dal subagente**,
confrontando `parent_tool_use_id` con l'id del `ToolUseBlock` Agent — non
basta guardare il nome del tool, perché in teoria (se `can_use_tool` non
ci fosse) entrambi i livelli potrebbero provare a chiamarlo.

---

## 9. La versione API raw: si può fare, e su un punto è più semplice

Una prima versione di questo documento sosteneva che il pattern non fosse
replicabile in modo significativo con l'API Anthropic raw, perché
`AgentDefinition`/tool `Agent`/esecuzione asincrona sono meccanismi nativi
del motore della CLI Claude Code. Questo è vero per il *meccanismo*, ma
non per il *pattern*: `main_raw_api.py` lo dimostra — la delega si
riscrive a mano come **un ciclo agentico dentro un altro ciclo agentico**,
senza perdere la sostanza dell'architettura a due livelli.

Come in `code_driven_example_raw_api.py` vs `code_driven_example.py`, la
differenza non è "funziona/non funziona" ma **chi scrive l'orchestrazione**
e, qui in particolare, **chi controlla la visibilità dei tool**:

- **Nessun tool built-in "Agent"**: il coordinator sceglie tra 4 tool di
  **delega** definiti a mano (`DELEGATION_TOOLS`), uno per subagente — non
  un tool generico con `subagent_type` come parametro.
- **Nessuna esecuzione asincrona**: quando il coordinator chiama un tool
  di delega, è il NOSTRO codice Python (`decide()`, `run_subagent()`) a
  eseguire per davvero un secondo, indipendente ciclo
  `client.messages.create()` — una chiamata di funzione sincrona, non un
  task in background con notifica di completamento (niente equivalente di
  `TaskStartedMessage`/`TaskNotificationMessage`, sezione 8).
- **Il problema più delicato della versione SDK (sezioni 5-6) qui non si
  presenta affatto, per costruzione.** Nella versione SDK i tool azione
  restavano visibili al coordinator perché il server MCP è registrato a
  livello di sessione — serviva un callback `can_use_tool` per impedire un
  bypass reale, verificato empiricamente. Qui il coordinator riceve, nella
  sua *unica* chiamata `client.messages.create(tools=DELEGATION_TOOLS,
  ...)`, **solo** i 4 tool di delega: gli otto tool azione non compaiono
  mai nella sua richiesta, quindi non possono essere chiamati per errore
  né per bypass intenzionale. La visibilità di un tool, con l'API raw, è
  una proprietà esplicita e locale di ogni singola chiamata — non una
  proprietà dell'intera sessione come con un server MCP registrato a
  livello di `ClaudeAgentOptions`. Stessa dinamica già notata in
  `decision_making/CONCETTI.md` (sezione 8) per `tool_choice` forzato:
  l'API raw offre in certi casi un controllo *più* diretto, non meno.
- **Il tool di delega ha uno schema vuoto** (`{"type": "object",
  "properties": {}}`), a differenza del tool "Agent" dell'SDK che richiede
  un parametro `prompt`. Nella versione SDK, Claude deve ricopiare il
  testo del ticket in quel parametro, perché il motore avvia il subagente
  come una sessione a sé che non eredita automaticamente il contesto. Qui
  invece è il nostro codice (`decide()`) a tenere il testo del ticket e a
  passarlo esplicitamente a `run_subagent()` — non serve chiedere al
  modello di ripeterlo, quindi non c'è alcun rischio che lo parafrasi o lo
  tronchi per errore.
- **Un solo modello ovunque, non verificato il contrario.** La versione
  SDK usa `claude-sonnet-5` per il coordinator perché `claude-haiku-4-5`
  si è mostrato inaffidabile nel recuperare da un tentativo di bypass
  negato (sezione 7) — un problema che qui strutturalmente non può
  presentarsi (punto sopra). `main_raw_api.py` usa quindi haiku ovunque,
  come ipotesi ragionevole, ma **non verificata empiricamente in questo
  repository**: lo script richiede `ANTHROPIC_API_KEY`, non disponibile
  nell'ambiente in cui è stato scritto. La logica di collegamento
  (`decide()` -> `run_subagent()`, quali tool arrivano a quale chiamata)
  è stata validata con un client Anthropic simulato (nessuna chiamata di
  rete), non con un'esecuzione reale contro il modello.

---

## 10. Elementi tecnici del codice

| Elemento | Cos'è |
|---|---|
| `AgentDefinition(description, prompt, tools, model, ...)` | Un subagente definito in Python: `description` guida la scelta del coordinator, `prompt` è il system prompt privato del subagente, `tools` il suo sottoinsieme namespaced di tool, `model` può differire da quello del coordinator. |
| `ClaudeAgentOptions(agents={name: AgentDefinition, ...})` | Registra i subagenti disponibili: le chiavi del dict sono i valori validi per `subagent_type` nel tool `Agent`. |
| Tool built-in `Agent` | Esposto automaticamente quando `agents` è valorizzato; input tipico `{subagent_type, description, prompt}`. |
| `ToolPermissionContext.agent_id` | `None` quando la chiamata arriva dal livello padre (coordinator), valorizzato quando arriva da dentro un subagente — la base per distinguere "chi sta chiamando" in `can_use_tool`. |
| `can_use_tool: Callable[[str, dict, ToolPermissionContext], Awaitable[PermissionResult]]` | Callback che decide, per ogni singola tool call dell'intera sessione (padre e subagenti), se concederla (`PermissionResultAllow`) o negarla (`PermissionResultDeny(message=...)`). |
| `CanUseToolShadowedWarning` | Warning emesso dall'SDK quando una voce "whole tool" in `allowed_tools` (es. `"Agent"`, senza specifier) auto-approva la chiamata prima che `can_use_tool` venga anche solo consultato per quel tool. |
| `message.parent_tool_use_id` | Su `AssistantMessage`/`UserMessage`: se valorizzato, il messaggio proviene da un subagente, e il valore è l'id del `ToolUseBlock` "Agent" che lo ha generato. `None` per i messaggi del livello padre. |
| `TaskStartedMessage` / `TaskProgressMessage` / `TaskUpdatedMessage` / `TaskNotificationMessage` | Messaggi di sistema (sottoclassi di `SystemMessage`) che segnalano il ciclo di vita asincrono di un subagente lanciato come task in background — avvio, avanzamento, cambio di stato, completamento/notifica finale. |
| `disallowed_tools` (ClaudeAgentOptions) | Documentato come "rimuove i tool dal contesto del modello"; **verificato empiricamente inefficace** in questa combinazione (tool MCP + `agents` con lo stesso tool nei loro `AgentDefinition.tools`): il coordinator ha comunque tentato di chiamare tool nominalmente "disallowed" (poi negati, correttamente, solo grazie a `can_use_tool`). Per questo lo script non lo usa: `can_use_tool` resta l'unico controllo su cui si può contare qui. |
| `DELEGATION_TOOLS` (`main_raw_api.py`) | Quattro tool "vuoti" (`{"type": "object", "properties": {}}`), uno per subagente, passati come `tools=` alla sola chiamata del coordinator — l'equivalente raw del tool built-in `Agent`, ma senza parametro `prompt`: il testo del ticket lo tiene il nostro codice, non deve ripeterlo il modello. |
| `run_subagent()` (`main_raw_api.py`) | Il secondo ciclo agentico, scritto a mano, invocato direttamente da `decide()` (non da un meccanismo del motore) quando il coordinator sceglie un tool di delega — l'equivalente raw dell'esecuzione (qui sincrona, non asincrona) di un `AgentDefinition`. |

---

## 11. Mappa concetti → codice

| Concetto | `main.py` (SDK) | `main_raw_api.py` (API raw) |
|---|---|---|
| Modello diverso per coordinator vs subagenti | `MODEL_COORDINATOR` / `MODEL` | `MODEL_COORDINATOR` / `MODEL` (qui entrambi haiku, ipotesi non verificata — sezione 9) |
| Azioni partizionate per categoria | `SUBAGENT_ACTIONS` | `SUBAGENT_ACTIONS` (stessa struttura, duplicata) |
| Subagente programmatico | `SUBAGENTS` (dict di `AgentDefinition`) | `SUBAGENT_SYSTEM_PROMPTS` + `_action_tools_for()` (nessun oggetto unico equivalente ad `AgentDefinition`) |
| Il coordinator sceglie CHI, non COSA | `COORDINATOR_SYSTEM_PROMPT` + tool built-in `Agent` | `COORDINATOR_SYSTEM_PROMPT` + `DELEGATION_TOOLS` |
| Enforcement della delega (il coordinator non può bypassarla) | `_can_use_tool`, un controllo runtime esplicito | Strutturale: i tool azione non sono mai in `tools=` della chiamata del coordinator (sezione 9) |
| Distinzione tool_use del coordinator vs del subagente | `decide()`, confronto su `parent_tool_use_id` | Non serve: sono due chiamate/funzioni Python separate (`decide()` vs `run_subagent()`), non due livelli nello stesso stream |
| Esecuzione del subagente | Asincrona, motore + notifica (`TaskNotificationMessage`) | Sincrona: `run_subagent()` è una chiamata di funzione ordinaria |
| Log del ciclo di vita del subagente | `shared/message_logger.py`, branch `Task*Message` | `shared/raw_api_logger.py`, `log_response()`/`log_tool_results()` riusati (nessun evento di lifecycle: non c'è nulla in background da segnalare) |

---

## Concetto centrale da portarsi a casa

Il pattern coordinator-subagent non è "lo stesso agente di
`model_driven_example.py`, solo diviso in due file": è un modo diverso di
gestire la **complessità del contesto**. Un agente con troppe
responsabilità (troppi tool, troppe regole in un unico prompt) diventa più
difficile da far ragionare correttamente; scomporlo in un coordinator
"leggero" (sceglie solo CHI deve occuparsene) più subagenti specializzati
(ciascuno con un contesto piccolo e mirato) è la risposta architetturale.
Ma delegare a un subagente non è automaticamente sicuro solo perché
"sembra" delegato nel prompt: senza un controllo esplicito come
`can_use_tool`, un coordinator può bypassare la delega e agire
direttamente — la vera separazione dei compiti va fatta rispettare a
livello di permessi, non solo di istruzioni in linguaggio naturale. E,
cosa altrettanto importante, un pattern architetturalmente corretto può
comunque comportarsi in modo inaffidabile con un modello inadatto al
ruolo: verificarlo eseguendo davvero lo script, non solo leggendone il
codice, è stata parte integrante di questo task.

Il confronto con `main_raw_api.py` aggiunge un'ultima sfumatura: lo stesso
problema di enforcement ha soluzioni diverse a seconda di **dove vive il
controllo sulla visibilità dei tool**. Nell'SDK la visibilità è una
proprietà dell'intera sessione (un server MCP registrato resta visibile
ovunque), quindi l'enforcement deve essere un controllo runtime esplicito
(`can_use_tool`) aggiunto sopra. Con l'API raw la visibilità è una
proprietà esplicita di ogni singola chiamata (`tools=` di quella specifica
`client.messages.create()`), quindi l'enforcement è strutturale: un tool
mai incluso non può essere chiamato, senza bisogno di un controllo a
parte. Non è un giudizio su quale superficie sia "migliore" in assoluto —
è un altro caso, concreto, in cui conoscere il meccanismo nativo di
ciascuna superficie conta più che assumerle intercambiabili (lo stesso
tema di `decision_making/CONCETTI.md`, sezione 8).
