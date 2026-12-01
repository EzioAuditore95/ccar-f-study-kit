# claude_code_team_config: configurare Claude Code per un team — Guida ai concetti

Questo task si collega alla guida ufficiale d'esame (`../exam-guide.pdf`),
**Domain 3** quasi per intero e a due Task Statement vicini:

- **3.1** gerarchia di CLAUDE.md, `@import`, `/memory` (sezioni 1-2)
- **3.2** slash command e skill (sezioni 4-6)
- **3.3** regole per path con glob (sezione 3)
- **3.4** plan mode vs esecuzione diretta (sezione 9)
- **3.5** refinement iterativo (sezione 10, solo teoria)
- **2.4** server MCP in `.mcp.json`, risorse MCP (sezioni 7-8)
- **5.4** contesto su codebase grandi: scratchpad, `/compact`, riassunto fra fasi (sezione 11, verificata dal vivo)

Base nella guida: **Preparation Exercise 2** ("Configure Claude Code for a
Team Development Workflow") e gli scenari 2 (Code Generation) e 4
(Developer Productivity).

**Niente gemello `_raw_api`.** L'oggetto del task è la configurazione di
Claude Code: CLAUDE.md, `.claude/rules/`, command, skill, `.mcp.json` e
plan mode esistono solo dentro Claude Code (e quindi nell'Agent SDK, che lo
usa come motore). Con l'API Anthropic grezza non c'è niente di equivalente
da riscrivere: ci sono solo il system prompt e i tool che il nostro codice
passa a ogni chiamata.

## Cosa c'è nella cartella

| File | Ruolo |
|---|---|
| `demo_repo/` | Un mini-monorepo ("shop") configurato come lo configurerebbe un team: è l'oggetto di studio |
| `user_level_examples/` | Gli equivalenti **personali** (`~/.claude/...`), non installati, per confronto |
| `inspect_config.py` | Modello **offline** delle regole di caricamento: per ogni file dice quali istruzioni si applicano e perché |
| `test_inspect_config.py` | 8 test offline sulle regole di caricamento |
| `verify_live.py` | Verifica **dal vivo** con l'Agent SDK: cosa carica davvero Claude Code, skill in fork, plan mode, MCP |

La struttura di `demo_repo/`:

```
demo_repo/
├── CLAUDE.md                        progetto (sempre caricato)       STD-PROJECT
├── .mcp.json                        server MCP del team
├── .claude/
│   ├── rules/
│   │   ├── security.md              senza paths → sempre             RULE-SECURITY
│   │   ├── testing.md               paths: **/tests/**/*.py          RULE-TESTING
│   │   ├── api-conventions.md       paths: packages/*/api/**/*.py    RULE-API
│   │   └── terraform.md             paths: infra/**/*.tf             RULE-TERRAFORM
│   ├── commands/review.md           /review, condiviso via git
│   └── skills/
│       ├── analyze-deps/SKILL.md    context: fork, sola lettura
│       └── scaffold-migration/SKILL.md   allowed-tools: Write
├── docs/standards/                  pci.md, money.md, api-errors.md  (importati con @)
├── packages/
│   ├── payments/CLAUDE.md           directory; importa pci + money   STD-PAYMENTS
│   └── catalog/CLAUDE.md            directory; importa api-errors    STD-CATALOG
├── infra/main.tf
└── tools/tickets_mcp_server.py      server MCP custom del team
```

Ogni file di istruzioni contiene un **marker** (`STD-...`, `RULE-...`). È un
trucco didattico: chiedendo a Claude di elencare i marker che ha nel
contesto, si vede con precisione quali file ha caricato.

---

## 1. La gerarchia dei CLAUDE.md: chi riceve cosa

Claude Code legge le istruzioni da tre livelli, e la domanda da farsi è
sempre **chi le riceve**:

| Livello | Dove | Chi lo riceve |
|---|---|---|
| Utente | `~/.claude/CLAUDE.md` | Solo quella persona, in tutti i suoi progetti. **Non** è nel repository |
| Progetto | `CLAUDE.md` (root) o `.claude/CLAUDE.md` | Chiunque cloni il repository: è versionato |
| Directory | `CLAUDE.md` in una sottocartella | Chiunque lavori su file sotto quella cartella |

Il livello di directory si **aggiunge** a quello di progetto, non lo
sostituisce: chi modifica `packages/payments/api/refunds.py` riceve sia il
CLAUDE.md di root sia quello di `packages/payments/`.

L'errore diagnostico tipico dell'esame: un nuovo collega non riceve le
convenzioni che il team vede applicate da mesi. Quasi sempre stanno nel
`~/.claude/CLAUDE.md` di chi le ha scritte, cioè in un livello che nessun
altro riceve. Il rimedio è spostarle a livello di progetto, non copiarle a
mano nella home del collega (vedi `user_level_examples/CLAUDE.md`).

Per diagnosticare, in una sessione interattiva c'è il comando **`/memory`**,
che mostra quali file di memoria sono caricati e permette di aprirli.
Dall'Agent SDK la stessa lista si legge con `get_context_usage()`, campo
`memoryFiles`.

**Verificato dal vivo** (05/11/2026, `verify_live.py scopes`): appena avviata
la sessione su `demo_repo/`, la memoria contiene

- il `CLAUDE.md` di `demo_repo/` e la regola senza `paths` (`security.md`);
- **anche il `CLAUDE.md` della cartella padre** (la root di questo
  repository): Claude Code carica i CLAUDE.md di tutte le cartelle antenate
  della directory di lavoro, non solo quello più vicino;
- per chi ha una configurazione personale, il suo `~/.claude/CLAUDE.md`
  (tipo `User`).

Dopo una `Read` su `packages/payments/api/refunds.py` il modello vede anche
`STD-PAYMENTS`, `STD-PCI`, `STD-MONEY` (il CLAUDE.md di directory e i suoi
`@import`) e `RULE-API` (la regola con `paths`). Ma `memoryFiles` continua a
elencare solo i file dell'avvio: il CLAUDE.md di sottocartella e le regole
condizionali arrivano **su richiesta**, quando Claude tocca un file lì.
Conseguenza per la diagnosi: se una convenzione di directory "non viene
applicata", la lista dell'avvio non basta. Va controllato cosa arriva
lavorando su un file di quella cartella.

Altri due livelli che la documentazione attuale prevede: `CLAUDE.local.md`
(personale, da escludere da git) e un CLAUDE.md di policy gestita dall'IT,
che vale per tutti. Gli `@import` arrivano al massimo a quattro livelli di
profondità. `verify_live.py config` fa
la stessa verifica in modo automatico, e la ripete con
`setting_sources=[]`: senza le impostazioni di progetto **nessun** marker
arriva al modello. È ciò che vede chi non riceve la configurazione.

## 2. `@import`: CLAUDE.md modulari e selettivi

Una riga che inizia con `@` dentro un CLAUDE.md importa un altro file, con
un percorso relativo al file che lo importa:

```
@../../docs/standards/pci.md
@../../docs/standards/money.md
```

Serve a due cose:

- **Modularità:** gli standard vivono una volta sola in `docs/standards/` e
  non vengono copiati in ogni package.
- **Selettività:** ogni package importa **solo** ciò che lo riguarda. In
  `demo_repo/` il package `payments` importa lo standard PCI, il `catalog`
  no. Chi decide cosa importare è chi conosce il package.

Attenzione: `@import` rende il file modulare ma **non condizionale**. Un file
importato da un CLAUDE.md sempre caricato è anch'esso sempre caricato. Se
l'obiettivo è ridurre il contesto irrilevante, serve la sezione 3.

## 3. `.claude/rules/` con `paths`: regole che si attivano da sole

Un file in `.claude/rules/` è un'alternativa a un CLAUDE.md monolitico:
ogni file tratta un argomento (test, Terraform, API). La differenza la fa
il frontmatter:

```yaml
---
paths:
  - "**/tests/**/*.py"
  - "**/test_*.py"
---
```

- **Con `paths`:** la regola si carica solo quando Claude lavora su file
  che corrispondono ad almeno un glob. Meno token, e nessuna regola fuori
  posto (niente convenzioni Terraform mentre si scrive un handler Python).
- **Senza `paths`:** la regola è sempre attiva, come se facesse parte del
  CLAUDE.md di progetto (`security.md` nell'esempio).

Perché non un CLAUDE.md per cartella? Perché i CLAUDE.md sono legati alle
directory, mentre alcune convenzioni seguono il **tipo di file**. I test di
`demo_repo/` sono sparsi in tutti i package: con i CLAUDE.md di directory
servirebbe una copia per cartella, mentre un solo glob `**/tests/**/*.py` li
prende tutti, anche quelli dei package futuri. È esattamente la sample
question 6 della guida.

Il glob `**/` corrisponde a zero o più directory, `*` a un pezzo di nome
senza `/`: `glob_to_regex()` in `inspect_config.py` ne è un'implementazione
in poche righe.

## 4. Command e skill: condivisi o personali

Command e skill sono **workflow su richiesta**: il loro corpo non entra nel
contesto finché non vengono invocati. Un command lo invoca una persona
(`/review`). Una skill si può invocare a mano (`/analyze-deps`), **ma anche
Claude può sceglierla da solo**: all'avvio conosce nome e `description` di
ogni skill, e la carica quando la richiesta corrisponde ("Da usare
quando..."). È la formulazione della guida (sample question 6): la skill
"richiede un'invocazione manuale **o si affida a Claude che sceglie di
caricarla**". Quella scelta **non è deterministica**: dipende da come il
modello interpreta la richiesta. Le rules con `paths`, invece, si caricano
in automatico e sempre sui file giusti. Anche qui conta chi li riceve:

| | Progetto (condiviso via git) | Utente (personale) |
|---|---|---|
| Command | `.claude/commands/<nome>.md` | `~/.claude/commands/<nome>.md` |
| Skill | `.claude/skills/<nome>/SKILL.md` | `~/.claude/skills/<nome>/SKILL.md` |

`/review` sta in `.claude/commands/` perché tutto il team deve averlo
appena clona il repository (sample question 4 della guida). Chi vuole una
versione personale più severa crea una **variante con un altro nome**
(`user_level_examples/skills/review-strict/`), così non cambia `/review`
per i colleghi.

Non esiste un file di configurazione con un elenco di command (tipo
`.claude/config.json`): è un distrattore ricorrente.

**Verificato dal vivo** (05/11/2026, `verify_live.py scopes`). Due
sviluppatori sullo stesso repository, con due cartelle `~/.claude` diverse
(spostate con `CLAUDE_CONFIG_DIR`, per non toccare quella vera):

| | Command e skill visti all'avvio |
|---|---|
| Collega, nessuna configurazione personale | `/review`, `/analyze-deps`, `/scaffold-migration` |
| Io, con `~/.claude/commands/standup.md` e `~/.claude/skills/review-strict/` | gli stessi, più `/standup` e `/review-strict` |

Il collega riceve tutto ciò che è versionato, e niente di ciò che è mio.
`/review` resta quello del team per entrambi: la mia variante più severa ha
un altro nome. L'elenco viene dal messaggio di avvio della sessione
(`SystemMessage` con `subtype="init"`, campi `slash_commands` e `skills`),
che la CLI costruisce leggendo le cartelle, prima di qualunque chiamata al
modello.

Nota sulla documentazione attuale: command e skill sono confluiti.
`.claude/commands/review.md` e `.claude/skills/review/SKILL.md` creano
entrambi `/review`. Nel test i command (`review`, `standup`) compaiono fra
gli `slash_commands` ma non fra le `skills`. Se due skill hanno lo stesso
nome a livelli diversi, prevale quella personale su quella di progetto: un
motivo in più per dare un nome diverso alla propria variante.

## 5. Il frontmatter delle skill: `context: fork`, `allowed-tools`, `argument-hint`

Tre campi, tre problemi diversi:

- **`context: fork`** fa girare la skill in un **sub-agente isolato**. Alla
  conversazione principale arriva solo il risultato finale, non l'output
  intermedio. Serve per skill verbose (analisi di un codebase) o
  esplorative (brainstorming di alternative).
- **`allowed-tools`** limita gli strumenti disponibili durante la skill.
  `scaffold-migration` ha solo `Write`: può creare file, ma non eseguire
  comandi né modificare file esistenti.

  > **Guida d'esame vs documentazione attuale (04/11/2026).** La guida
  > (3.2-S3) descrive `allowed-tools` come restrizione, ed è la risposta da
  > dare all'esame. Nella documentazione attuale di Claude Code, però,
  > `allowed-tools` **pre-approva** i tool elencati (girano senza
  > conferma) e non toglie gli altri: per escluderli serve
  > `disallowed-tools`. Stessa distinzione dell'Agent SDK
  > (`allowed_tools` vs `disallowed_tools`, vedi
  > `hello-world/CONCETTI.md`, sezione 3). La restrizione di
  > `scaffold-migration` non è stata verificata dal vivo.
- **`argument-hint`** suggerisce allo sviluppatore quale argomento passare
  quando invoca la skill senza.

**Verificato dal vivo** (`verify_live.py skill`), stessa esplorazione del
package `payments`:

| | Tool result nel contesto principale | Costo |
|---|---|---|
| `/analyze-deps payments` (skill in fork) | **0** | ~$0.015 |
| La stessa richiesta scritta come prompt | **6** (Glob, Glob, Read, Read, Grep, Glob) | ~$0.037 |

Con il fork l'esplorazione avviene altrove, e la sessione principale riceve
un riepilogo di poche righe. Su un codebase vero la differenza è di
migliaia di righe di output che non si accumulano nel contesto.

## 6. CLAUDE.md o skill?

La regola pratica:

- **CLAUDE.md e rules:** standard **universali**, da applicare sempre
  (convenzioni di codice, regole di sicurezza). Sono sempre caricati, o
  caricati in automatico sui path giusti.
- **Skill e command:** **workflow specifici**, da invocare quando servono
  (una review, una migrazione, un'analisi). Se nessuno li invoca e Claude
  non sceglie di caricare la skill, non arrivano.

Mettere uno standard universale in una skill è un errore: anche se Claude
può caricarla da solo, lo fa quando **crede** che serva, e non c'è
garanzia che succeda proprio sul file che la regola riguarda. Per uno
standard che deve valere sempre serve un meccanismo deterministico
(CLAUDE.md, o una rule con `paths`). Mettere un workflow lungo nel CLAUDE.md
è l'errore opposto: occupa contesto in ogni sessione.

Si vede nello stesso test della sezione 4: all'avvio i CLAUDE.md sono fra i
file di memoria (`memoryFiles`), mentre delle skill la sessione conosce solo
nome e descrizione (campo `skills`). Il corpo di `SKILL.md` entra nel
contesto solo quando la skill viene invocata.

## 7. Server MCP: `.mcp.json` e `~/.claude.json`

Stessa logica dei livelli precedenti:

- **`.mcp.json`** (root del progetto): server **condivisi**, versionati. Il
  team riceve la stessa configurazione.
- **`~/.claude.json`** (home): server **personali** o sperimentali
  (`user_level_examples/claude.json.example`).

I server di tutti i livelli configurati sono scoperti all'avvio e sono
**disponibili insieme** all'agente.

> **Guida d'esame vs documentazione attuale (04/11/2026).** Due precisazioni,
> che non cambiano le risposte d'esame (la guida, 2.4-K1 e 2.4-K3, dice
> quanto scritto sopra):
>
> - esiste anche uno scope **local**, il default di `claude mcp add`, salvato
>   in `~/.claude.json` sotto il percorso del progetto. Precedenza: local,
>   poi project, poi user;
> - con la **tool search** attiva (default) gli schemi dei tool MCP non
>   entrano tutti nel contesto all'avvio: il modello vede l'elenco dei nomi
>   e carica lo schema quando gli serve. I server restano comunque tutti
>   raggiungibili insieme.

I segreti non si scrivono nel file: si usa l'**espansione delle variabili
d'ambiente**.

```json
"env": { "TICKETS_API_TOKEN": "${TICKETS_API_TOKEN}" }
```

Il file versionato contiene solo il riferimento, e il valore arriva
dall'ambiente di chi lancia Claude Code. **Verificato dal vivo**
(`verify_live.py mcp`): con la variabile impostata, `get_ticket` restituisce
il ticket. Senza, il server risponde con un errore strutturato
(`errorCategory: "permission"`, `isRetryable: false`) e Claude spiega che
manca il token, invece di ritentare.

Custom o community? `demo_repo/.mcp.json` ha entrambi:

- **`github`**: server della community, perché GitHub è un'integrazione
  standard e riscriverlo sarebbe lavoro sprecato.
- **`tickets`**: server custom, perché espone un sistema interno che
  esiste solo in quel team.

## 8. Risorse MCP e descrizioni dei tool

Un server MCP può esporre due cose diverse:

- **Tool:** azioni con input, come `get_ticket(ticket_id)`.
- **Risorse:** contenuti da leggere, come `tickets://open`, il catalogo dei
  ticket aperti. Il modello vede subito cosa esiste, senza dover fare
  chiamate esplorative una alla volta.

La regola per scegliere: **le risorse dicono che cosa esiste, i tool
agiscono**. I cataloghi che la guida cita come risorse tipiche *(2.4-K4)*
sono i riepiloghi delle issue, la gerarchia della documentazione e gli
schemi del database. Sono tutti contenuti che l'agente altrimenti
ricostruirebbe con una catena di chiamate `list_*` e `get_*`. In Claude
Code una risorsa si può anche citare nel prompt con una menzione `@`
(`@server:protocollo://percorso`), che la carica come allegato.

Nel test dal vivo Claude legge prima la risorsa, trova `PAY-101`, e solo
dopo chiama il tool con l'id giusto.

La descrizione di `get_ticket` dice cosa restituisce, il formato
dell'input, dove trovare gli id e, soprattutto, **quando usarlo invece di
cercare nel codice**. Con una descrizione minima il modello tende a
preferire i tool built-in che conosce (Grep sui file) a un tool MCP più
adatto. Se il modello continua a preferire Grep, il primo intervento è quindi
**arricchire la descrizione** del tool MCP, non togliere Grep: Grep serve
ancora per il codice.

I tool di **tutti** i server configurati vengono scoperti alla connessione
e sono disponibili insieme: con `github` e `tickets` attivi, l'agente può
leggere una PR e il ticket collegato nella stessa sessione, senza
configurazioni per singolo compito. (Nelle versioni recenti, con molti
server, la *tool search* può rinviare il caricamento degli schemi: i tool
restano disponibili, ma vengono cercati quando servono.)

Nota pratica emersa dal test: le risorse MCP si leggono con due tool
built-in (`ListMcpResourcesTool`, `ReadMcpResourceTool`), che vanno abilitati
come qualunque altro tool.

## 9. Plan mode o esecuzione diretta

La scelta dipende da quanto è già chiaro **cosa** fare:

- **Plan mode:** modifiche su molti file, più approcci validi, decisioni
  architetturali (una migrazione di libreria su 45 file, un monolite da
  dividere in servizi). Claude esplora e propone un piano prima di toccare
  il codice, e si evita il rework quando le dipendenze emergono tardi.
- **Esecuzione diretta:** modifiche piccole e ben delimitate, con la causa
  già nota (una riga da correggere indicata da uno stack trace).

Le tre alternative sbagliate della sample question 5 (monolite da dividere
in microservizi):
- **«Inizia diretto e lascia che i confini emergano»**: le dipendenze
  scoperte tardi costano rework.
- **«Esecuzione diretta con istruzioni dettagliate fin dall'inizio»**: dà
  per scontato che tu sappia già la struttura giusta senza aver esplorato
  il codice.
- **«Passa al plan mode solo se trovi complessità»**: la complessità è già
  dichiarata nei requisiti, non è qualcosa che potrebbe emergere.

Se lo scenario dice «decine di file» o «decisioni sui confini», la scelta è
già fatta.

**Verificato dal vivo** (`verify_live.py plan`):

- **Plan mode**, su "migra tutti gli handler a un `ErrorResponse`
  condiviso": Claude ha lanciato più subagenti di esplorazione (tool
  `Agent`), letto i file e scritto un piano. L'hash di `demo_repo/` prima e
  dopo è **identico**: nessun file del progetto è stato toccato. Il piano
  viene salvato in `~/.claude/plans/`, fuori dal repository.
- **Esecuzione diretta** (su una copia temporanea), su "sostituisci
  `float()` con `Decimal` in `refunds.py`": `Read`, `Edit`, una sola riga
  cambiata.

La combinazione più comune è **plan mode per indagare, esecuzione diretta
per implementare** il piano approvato. Esempio: "passa da `requests` a
`httpx` in tutto il servizio". Il plan mode scopre che 3 moduli su 40 usano
le sessioni con retry personalizzati e propone di migrarli per ultimi; una
volta approvato il piano, ogni passo è una modifica delimitata, e si esegue
direttamente. Rifare il plan mode per ogni singolo file è
sovra-ingegnerizzazione: l'incertezza è già stata risolta dal piano. Nel plan mode si vede anche il
**subagente Explore** all'opera: la scoperta verbosa resta nel suo
contesto, e la sessione principale riceve solo le conclusioni.

**Quando scegliere Explore (3.4).** Se il compito richiede di leggere molti
file per capire come funziona qualcosa ("dove si gestiscono i permessi in
questo monorepo da 300 moduli?"), farlo nella sessione principale riempie il
contesto di output che non serviranno più: dopo un'ora il modello comincia a
dimenticare quello che ha trovato all'inizio. Delegare la scoperta al
subagente Explore tiene quell'output fuori, e torna solo il riassunto. Il
confronto con le alternative:
- **plan mode** decide *cosa fare* prima di toccare il codice, ma la lettura
  dei file avviene comunque da qualche parte; Explore è *dove* conviene farla;
- **`/compact`** riassume a posteriori, quando il contesto è già pieno, e
  può perdere dettagli; Explore evita di riempirlo;
- una **skill con `context: fork`** è la scelta giusta per un workflow
  ripetibile; Explore per una scoperta una tantum.

## 10. Refinement iterativo: quattro tecniche, un criterio

*(Task Statement 3.5, completato nello sprint del 16/11.)* Non c'è codice
eseguito per questa sezione: sono modi di lavorare con Claude Code. All'esame
compaiono come scenari in cui il primo tentativo è venuto male, e la domanda
è quale **mossa successiva** chiude il problema.

### 10.1 Esempi di input/output quando la prosa non basta

Se una descrizione in prosa viene interpretata in tre modi diversi in tre
tentativi, riscriverla "più chiara" di solito non serve. Servono **2-3
esempi concreti** di input e output atteso, scelti sui punti dove la prosa
è ambigua:

```text
Normalizza i numeri di telefono.
  "+39 333 1234567"    -> "+393331234567"
  "333-123-4567"       -> "+393331234567"   (prefisso di default: +39)
  "(02) 1234 5678"     -> "+390212345678"
```

Il terzo esempio decide da solo una questione che la prosa lasciava aperta
(fisso con prefisso di zona). Lo stesso vale per i **casi limite**: in una
migrazione, un esempio come `{"birth_date": null} -> {"birth_date": null}`
(e non `"1970-01-01"`) previene un errore che nessuna frase generica
avrebbe evitato.

### 10.2 Test prima, poi i fallimenti a Claude

L'iterazione guidata dai test inverte l'ordine: prima si scrive (o si fa
scrivere) una **suite** che fissa il comportamento atteso, i casi limite e,
se conta, un vincolo di prestazioni; poi si chiede l'implementazione, e a
ogni giro si passano a Claude **i test che falliscono, con l'output**.

Perché funziona: "non va ancora bene" è un feedback vago, mentre
`test_null_birth_date FAILED: expected None, got '1970-01-01'` è preciso
e verificabile. Il criterio di "fatto" smette di essere un'impressione.

### 10.3 Interview pattern: le domande prima del codice

In un dominio che chi scrive conosce poco (una cache distribuita, un
protocollo di pagamento), il rischio non è che Claude sbagli il codice: è
che **nessuno dei due** abbia pensato a un requisito. L'interview pattern
chiede a Claude di fare lui le domande prima di implementare:

> Prima di scrivere codice, fammi le domande che ti servono per progettare
> l'invalidazione della cache. Una alla volta.

Emergono così le scelte che il prompt non diceva: TTL o invalidazione su
evento, cosa succede se il backend è giù, scritture concorrenti, chi paga
il costo di una cache fredda.

### 10.4 Tutto in un messaggio o uno alla volta

Il criterio è la **dipendenza** fra i problemi:

| I problemi... | Allora | Perché |
|---|---|---|
| interagiscono (correggere uno cambia l'altro: schema DB e validazione dello stesso campo) | un solo messaggio dettagliato, con tutti | correggerli in sequenza produce soluzioni che si contraddicono e rework |
| sono indipendenti (un typo in un log, un bug in un altro modulo) | uno alla volta | ogni correzione si verifica da sola e il contesto resta pulito |

### Come riconoscerle in uno scenario

| Sintomo nello stem | Tecnica |
|---|---|
| "interpretato in modo diverso a ogni tentativo", "la descrizione è chiara ma..." | esempi di input/output (10.1) |
| "funziona sui casi base, rompe sui casi limite", "non si sa quando è finito" | test prima, poi i fallimenti (10.2) |
| "dominio nuovo per il team", "requisiti emersi dopo il rilascio" | interview pattern (10.3) |
| "ogni correzione ne rompe un'altra" | messaggio unico (10.4) |

Distrattore tipico: aggiungere al CLAUDE.md "scrivi codice di alta
qualità" o "pensa ai casi limite". È un prompt al posto di un criterio
verificabile, la stessa famiglia dei falsi positivi del Domain 4.

## 11. Contesto su codebase grandi

Nelle sessioni lunghe di esplorazione il contesto si degrada: il modello
comincia a citare "pattern tipici" invece delle classi specifiche trovate
un'ora prima. Gli strumenti per evitarlo:

- **Subagenti per la scoperta** (Explore, skill in `context: fork`):
  l'output verboso resta fuori dalla sessione principale. È ciò che si
  vede nelle sezioni 5 e 9.
- **File scratchpad:** i risultati chiave si scrivono in un file e si
  rileggono per le domande successive.
- **Riassunti tra una fase e l'altra:** prima di lanciare i subagenti della
  fase successiva, si riassume ciò che è stato scoperto e lo si passa nel
  loro contesto iniziale.
- **`/compact`:** riduce il contesto quando si è riempito di output di
  scoperta.

**Verificato dal vivo** (05/11/2026, `verify_live.py context`, su una copia
di `demo_repo/`):

| Passo | Cosa è successo |
|---|---|
| Fase 1, esplorazione | `Glob`, `Glob`, `Read` ×3, poi `Write` di `notes/scratchpad.md`: 32 righe con percorsi, righe e firme esatte (`issue_refund(order_id: str, amount: str)`, `value = float(amount)` alla riga 18) |
| `/compact` nella stessa sessione | da 4.090 a 3.689 token nei messaggi (da 13.630 a 13.331 in totale), misurati con `get_context_usage()` |
| Domanda dopo `/compact` | risposta corretta e specifica, citando le righe dello scratchpad |
| Fase 2, sessione nuova **con** lo scratchpad nel contesto iniziale | **0** tool, risposta corretta |
| Fase 2, sessione nuova **senza** riassunto | `Glob` + `Read`, risposta corretta |

Come leggere questi numeri:

- su 5 file la compattazione toglie poco (−10% nei messaggi): il beneficio
  cresce con la quantità di output di scoperta, che qui è piccola;
- dopo `/compact` il modello ha risposto **senza** rileggere lo scratchpad:
  il contenuto era nel riassunto, perché la scrittura del file era avvenuta
  nella stessa sessione. Lo scratchpad serve davvero quando la sessione
  cambia, o quando il riassunto perde i dettagli;
- iniettare il riassunto della fase 1 elimina la riesplorazione nella fase 2,
  ma a questa scala costa anche di più ($0,0155 contro $0,0127): il testo
  iniettato pesa come input. Su un codebase vero il conto si inverte,
  perché una riesplorazione costa molte chiamate.

## 12. La scelta dei tool built-in (visto nei log)

L'esplorazione diretta della sezione 5 mostra la sequenza tipica:

1. **`Glob`** per trovare i file per nome o estensione (`**/*.py`).
2. **`Grep`** per cercare contenuti dentro i file (gli `import`).
3. **`Read`** solo sui file rilevanti, invece di leggere tutto in anticipo.

È la **comprensione incrementale** che la guida chiede *(2.5-S4)*: Grep
trova i punti d'ingresso (la route `POST /refunds`, il main di un job),
Read li apre, e da lì si seguono gli `import` per ricostruire il flusso, un
file alla volta. Leggere in anticipo tutti i file che "sembrano rilevanti"
riempie il contesto, e dopo un'ora il modello comincia a citare "pattern
tipici" invece delle classi trovate (sezione 11, 5.4-K1).

Per le modifiche, **`Edit`** cambia un pezzo di testo identificato da un
ancoraggio univoco (è ciò che fa l'esecuzione diretta della sezione 9). Se
l'ancoraggio non è univoco, il ripiego è `Read` del file intero e poi
`Write`.

**Tracciare una funzione attraverso i wrapper** *(2.5-S5)*. Cercare con
Grep il nome della funzione trova solo le chiamate dirette. Se un modulo la
ri-esporta con un altro nome o la avvolge (`from .core import charge as
charge_card`, `def pay(...): return charge(...)`), i chiamanti veri usano
il nome del wrapper. La sequenza corretta è in due passi:

1. Grep sulla definizione e sui moduli che la **importano o ri-esportano**
   (`__init__.py`, `export { ... }`), per raccogliere **tutti i nomi** con
   cui è raggiungibile;
2. Grep su **ciascuno di quei nomi** per trovare i chiamanti.

Leggere tutti i file del pacchetto in anticipo ottiene lo stesso risultato
riempiendo il contesto; la ricerca a due passi è incrementale.

---

## 13. Elementi tecnici del codice

- **`setting_sources`** (Agent SDK): quali sorgenti di configurazione
  leggere dal disco. `["project"]` legge solo quella di progetto
  (CLAUDE.md, `.claude/`, `.mcp.json`); `[]` non legge niente, ed è il modo
  per riprodurre il "collega che non riceve le istruzioni". **Senza
  l'opzione l'SDK carica tutte le sorgenti** (utente, progetto, locale),
  come la CLI. Per caricare CLAUDE.md la lista deve includere `"project"`.
- **`system_prompt={"type": "preset", "preset": "claude_code"}`**: usa il
  system prompt di Claude Code invece di uno scritto da noi.

> **Correzione del 04/11/2026.** Una versione precedente diceva che, senza
> `setting_sources`, l'SDK non carica nessuna configurazione, e che CLAUDE.md
> richiede il preset `claude_code`. Il sorgente dell'SDK installato qui
> (0.2.145) dice il contrario: "When None, all sources are loaded (matches
> CLI defaults). Pass [] to disable filesystem settings. Must include
> "project" to load CLAUDE.md files." Le verifiche dal vivo di questo task
> restano valide, perché passano sempre `["project"]` o `[]` in modo
> esplicito.
- **`strict_mcp_config=True` + `mcp_servers`**: fa usare solo i server MCP
  passati in codice, ignorando `.mcp.json`. Serve a non avviare il server
  `github` (che scarica un pacchetto con `npx`) nelle verifiche che non
  riguardano MCP.
- **`permission_mode="plan"` / `"acceptEdits"`**: plan mode, oppure
  modifiche applicate senza chiedere conferma (solo sulla copia
  temporanea). I valori in tutto sono sei: `default` (chiede per ogni
  azione non pre-approvata), `acceptEdits`, `plan` (analizza e propone,
  non modifica), `dontAsk` (nega ciò che non è pre-approvato invece di
  chiedere), `bypassPermissions` (approva tutto: solo in ambienti
  isolati) e `auto` (un classificatore decide caso per caso).
- **`env={...}`**: variabili d'ambiente del processo di Claude Code, usate
  per simulare token presente o assente.
- **`MCPServer`** (pacchetto `mcp` 2.x, ex `FastMCP`): `@server.resource` e
  `@server.tool` registrano risorse e tool. `CallToolResult(isError=True)`
  restituisce un errore che il modello legge come tale.
- **`CLAUDE_CONFIG_DIR`** (variabile d'ambiente passata con `env=`): sposta
  la cartella `~/.claude`. Serve a simulare due sviluppatori diversi; con una
  cartella senza credenziali la CLI risponde "Not logged in", ma l'elenco di
  command, skill e memoria arriva comunque.
- **Messaggio di avvio** (`SystemMessage`, `subtype="init"`): `data` contiene
  fra l'altro `slash_commands`, `skills`, `tools`, `memory_paths`.
- **`ClaudeSDKClient`** e **`get_context_usage()`**: una sessione che resta
  aperta fra più messaggi, e la misura del contesto per categoria (la stessa
  del comando `/context`). `/compact` si invia come un messaggio qualsiasi.
- **`parent_tool_use_id`**: distingue i messaggi della sessione principale
  da quelli dei subagenti. `run_query()` conta solo i primi.
- **`tempfile.TemporaryDirectory()` + `shutil.copytree()`**: l'esecuzione
  diretta modifica una copia che viene cancellata alla fine.
- **Parser di frontmatter e `glob_to_regex()`** scritti a mano: bastano per
  i casi del task, senza dipendenze (PyYAML, `pathspec`).

## 14. Mappa concetti → codice

| Concetto | Dove osservarlo |
|---|---|
| Gerarchia progetto / directory / utente | `demo_repo/CLAUDE.md`, `demo_repo/packages/*/CLAUDE.md`, `user_level_examples/CLAUDE.md`; `inspect_config.py::sources_for` |
| Diagnosi: chi non riceve la configurazione | `verify_live.py::verify_config` (caso `setting_sources=[]`) |
| `@import` selettivo | `demo_repo/packages/payments/CLAUDE.md` vs `packages/catalog/CLAUDE.md`; `inspect_config.py::resolve_imports` |
| Regole con `paths` vs senza | `demo_repo/.claude/rules/`; `inspect_config.py::sources_for`, `glob_to_regex` |
| Previsione offline = comportamento reale | `verify_live.py::verify_config` |
| Command condiviso | `demo_repo/.claude/commands/review.md` |
| Skill in fork, `allowed-tools`, `argument-hint` | `demo_repo/.claude/skills/*/SKILL.md`; `verify_live.py::verify_skill` |
| Variante personale con altro nome | `user_level_examples/skills/review-strict/SKILL.md` |
| `.mcp.json` con `${VAR}`, scope utente | `demo_repo/.mcp.json`, `user_level_examples/claude.json.example`; `verify_live.py::verify_mcp` |
| Risorsa MCP vs tool, errore strutturato | `demo_repo/tools/tickets_mcp_server.py` |
| Plan mode vs esecuzione diretta | `verify_live.py::verify_plan` |
| Regole di caricamento testate offline | `test_inspect_config.py` |
| Scratchpad, `/compact`, riassunto fra fasi | `verify_live.py::verify_context` |
| Chi riceve command, skill e CLAUDE.md; lista della memoria come `/memory` | `verify_live.py::verify_scopes`, `session_view` |
| Refinement iterativo: esempi I/O, test prima, interview, messaggio unico vs sequenza | teoria, §10 (nessun codice: tecniche d'uso di Claude Code) |
| Tracciare una funzione attraverso i wrapper | teoria, §12 |

## Concetto centrale da portarsi a casa

Ogni pezzo di configurazione di Claude Code risponde a due domande: **chi
lo riceve** (solo io, tutto il team, chi lavora su certi file) e **quando
arriva nel contesto** (sempre, solo sui path giusti, oppure su richiesta:
una skill si carica quando la invochi o quando Claude sceglie di usarla
leggendone la `description`, quindi senza garanzia).

- Gli standard del team vanno dove li riceve chiunque cloni: CLAUDE.md di
  progetto, `.claude/rules/`, `.mcp.json`.
- Ciò che serve solo su certi file si lega a quei file con un glob.
- Ciò che serve solo a volte diventa un command o una skill, e se è
  verboso gira in fork.

Quasi ogni domanda del Domain 3 si risolve mettendo la configurazione nel
livello giusto, non aggiungendo istruzioni.
