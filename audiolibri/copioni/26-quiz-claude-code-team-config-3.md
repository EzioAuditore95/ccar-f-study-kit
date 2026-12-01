# Quiz: claude_code_team_config (3 di 3)

<!-- generato da build_quiz.py: non modificare a mano. anchor: task-team-config -->

Quiz audio sul task claude code team config, parte 3 di 3: domande da 21 a 28.
[[slnc 700]]

[[slnc 700]]

[[slnc 1400]]

## Domanda 21

Domanda 21, task statement 3.4.
[[slnc 700]]
Migrazione da requests a httpx in un servizio di 40 moduli. In plan mode Claude ha prodotto un piano, approvato: 37 moduli con sostituzione meccanica, 3 moduli con sessioni e retry personalizzati da migrare per ultimi tramite un adattatore. Qual è il modo più efficiente di procedere?
[[slnc 700]]
Risposta A. Lanciare un'esecuzione diretta con «migra tutto a httpx», lasciando a Claude la scelta dell'ordine dei moduli.
[[slnc 350]]
Risposta B. Distribuire i 40 moduli su 40 subagenti Explore in parallelo, ognuno incaricato di applicare la sua modifica.
[[slnc 350]]
Risposta C. Restare in plan mode e produrre un piano dettagliato per ciascuno dei 40 moduli prima di toccare il codice.
[[slnc 350]]
Risposta D. Uscire dal plan mode ed eseguire il piano a gruppi di moduli, lanciando i test dopo ciascun gruppo.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Butta via il valore del piano: l'ordine e l'adattatore per i 3 moduli speciali sono proprio ciò che evita il rework.
[[slnc 350]]
La B è sbagliata. Explore serve alla scoperta in sola lettura, non a modificare file: è la funzione sbagliata per questo passo.
[[slnc 350]]
La C è sbagliata. Sovra-ingegnerizzazione: per 37 moduli la modifica è meccanica e già decisa, un piano per file non aggiunge informazione.
[[slnc 350]]
La D è corretta. Il plan mode ha già risolto l'incertezza (ordine, casi speciali); ogni passo del piano ora è una modifica delimitata, da eseguire direttamente.
[[slnc 350]]
[[slnc 1400]]

## Domanda 22

Domanda 22, task statement 2.5.
[[slnc 700]]
Prima di cambiare la firma di charge() in payments/core.py, Claude Code cerca i chiamanti con Grep su charge( e ne trova 4, che aggiorna. Dopo il merge falliscono 9 test in moduli che non chiamano mai charge: usano charge_card (ri-esportato in payments/__init__.py) e pay, un wrapper in billing/api.py. Come andava condotta la ricerca?
[[slnc 700]]
Risposta A. Cercare con Grep chi importa, ri-esporta o avvolge charge, poi cercare i chiamanti di ciascun nome trovato.
[[slnc 350]]
Risposta B. Leggere con Read tutti i file di payments e billing prima di modificare, così nessun chiamante indiretto sfugge.
[[slnc 350]]
Risposta C. Usare Glob con */*charge per trovare tutti i punti del codebase che usano la funzione da modificare.
[[slnc 350]]
Risposta D. Procedere con la modifica e affidarsi alla suite di test in CI per scoprire i chiamanti che Grep non trova.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. È il tracciamento attraverso i wrapper: i chiamanti veri usano il nome esportato, e la ricerca in due passi li trova senza leggere tutto.
[[slnc 350]]
La B è sbagliata. Troverebbe i wrapper, ma riempie il contesto con file irrilevanti: la comprensione va costruita in modo incrementale, cercando prima.
[[slnc 350]]
La C è sbagliata. Glob cerca per nome di file, non per contenuto: non trova le chiamate dentro i file.
[[slnc 350]]
La D è sbagliata. È esattamente ciò che è successo: i test scoprono il problema dopo il merge, invece di prevenirlo.
[[slnc 350]]
[[slnc 1400]]

## Domanda 23

Domanda 23, task statement 2.4.
Attenzione: le risposte corrette sono due.
[[slnc 700]]
Un team ha un server MCP custom tickets; la descrizione di get_ticket è "Gets a ticket.". Nel 60% delle sessioni in cui si chiede "qual è lo stato di PAY-101?" Claude cerca nel repository con Grep invece di chiamare il tool. Uno sviluppatore propone anche di scrivere un server MCP custom per GitHub, "per uniformità". Quali due scelte sono corrette?
[[slnc 700]]
Risposta A. Usare il server della community per GitHub e tenere custom solo tickets, che espone un sistema interno.
[[slnc 350]]
Risposta B. Arricchire la descrizione di get_ticket: cosa restituisce, formato dell'id (PAY-123), quando preferirlo.
[[slnc 350]]
Risposta C. Scrivere il server GitHub custom con la stessa struttura di tickets, così il team mantiene un solo stile.
[[slnc 350]]
Risposta D. Disabilitare Grep nelle impostazioni di progetto, così Claude è costretto a chiamare il tool MCP per i ticket.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
Le risposte corrette sono la B e la A.
[[slnc 350]]
La A è corretta. Integrazione standard → server della community; flusso specifico del team → server custom.
[[slnc 350]]
La B è corretta. Con descrizioni minime il modello preferisce i tool built-in che conosce: la descrizione è il meccanismo di scelta.
[[slnc 350]]
La C è sbagliata. Lavoro e manutenzione sprecati su un'integrazione standard già disponibile.
[[slnc 350]]
La D è sbagliata. Risolve il sintomo rompendo altro: Grep resta lo strumento giusto per cercare nel codice.
[[slnc 350]]
[[slnc 1400]]

## Domanda 24

Domanda 24, task statement 3.3.
[[slnc 700]]
In un monorepo i test sono in src/*/__tests__/.test.ts, sparsi in 60 cartelle. Le convenzioni di test ("usa le factory di test/factories") sono nel CLAUDE.md alla root. Dai log: Claude le applica nel 55% delle modifiche ai test, e nell'8% le applica per errore a file che non sono test. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Riscrivere le convenzioni nel CLAUDE.md di root in maiuscolo, indicando che valgono solo per i file *.test.ts.
[[slnc 350]]
Risposta B. Creare una skill /test-conventions con una description che dice di usarla quando si scrivono test.
[[slnc 350]]
Risposta C. Spostare le convenzioni in .claude/rules/testing.md con frontmatter paths: ["*/.test.ts"].
[[slnc 350]]
Risposta D. Copiare un CLAUDE.md con le convenzioni in ciascuna delle 60 cartelle __tests__, accanto ai test.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Prompt al posto di un meccanismo: il testo resta caricato ovunque, e la scelta di quando applicarlo resta affidata all'inferenza. Non risolve né il 55% né l'8%.
[[slnc 350]]
La B è sbagliata. Una skill arriva per invocazione manuale oppure quando Claude sceglie di caricarla in base alla description: una scelta non deterministica, che riproduce lo stesso problema del 55%. Le regole con paths si caricano invece in modo deterministico sui file che corrispondono al glob.
[[slnc 350]]
La C è corretta. La regola si carica solo quando si lavora su un file di test, ovunque si trovi: più presente dove serve, assente dove non serve.
[[slnc 350]]
La D è sbagliata. Funzionerebbe, ma 60 copie da tenere allineate: le regole per path coprono un tipo di file sparso con un solo glob.
[[slnc 350]]
[[slnc 1400]]

## Domanda 25

Domanda 25, task statement 2.4.
[[slnc 700]]
Un server MCP interno espone la documentazione tecnica con i tool list_sections, list_pages(section) e get_page(id). Dai log: prima di trovare la pagina giusta Claude fa in media 14 chiamate esplorative, che occupano il 38% dei token della sessione. Le 900 pagine sono organizzate in una gerarchia stabile. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Aggiungere nel CLAUDE.md di progetto l'istruzione di usare list_sections una sola volta per sessione e di andare poi direttamente a get_page.
[[slnc 350]]
Risposta B. Mettere in cache lato server le risposte di list_sections e list_pages, così le chiamate ripetute rispondono in pochi millisecondi.
[[slnc 350]]
Risposta C. Sostituire i tre tool con un unico get_docs che restituisce tutte le 900 pagine in una sola chiamata, così da eliminare del tutto le chiamate esplorative.
[[slnc 350]]
Risposta D. Esporre l'indice della documentazione come risorsa MCP, così l'agente vede subito quali pagine esistono e chiama direttamente get_page.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Istruzione senza la base per seguirla: per andare dritto a get_page l'agente deve sapere quali id esistono, ed è proprio l'informazione che gli manca.
[[slnc 350]]
La B è sbagliata. Risolve la latenza, non il problema misurato: le 14 chiamate e i loro output restano nel contesto, e il 38% dei token resta occupato.
[[slnc 350]]
La C è sbagliata. Le chiamate calano, ma il contesto si riempie con 900 pagine quasi tutte irrilevanti: il costo in token peggiora invece di migliorare.
[[slnc 350]]
La D è corretta. Le risorse MCP servono proprio a rendere visibile un catalogo di contenuti (gerarchie di documentazione, schemi, riepiloghi) senza chiamate esplorative una alla volta (2.4-K4, 2.4-S5). L'agente legge l'indice e chiama get_page con l'id giusto.
[[slnc 350]]
[[slnc 1400]]

## Domanda 26

Domanda 26, task statement 2.4.
[[slnc 700]]
Il server MCP github è nel .mcp.json di progetto; una sviluppatrice ha aggiunto sentry nel proprio ~/.claude.json. Per ogni incidente oggi apre due sessioni, una per server, e copia a mano i dati dall'una all'altra: circa 25 minuti a incidente. Vuole un'unica sessione che colleghi l'errore Sentry alla PR che l'ha introdotto. Cosa le consigli?
[[slnc 700]]
Risposta A. Lavorare in una sola sessione: i tool di tutti i server configurati, di progetto e utente, sono scoperti alla connessione e disponibili insieme.
[[slnc 350]]
Risposta B. Spostare sentry nel .mcp.json di progetto, perché i server di progetto e quelli utente non possono essere attivi nella stessa sessione.
[[slnc 350]]
Risposta C. Scrivere un piccolo server MCP aggregatore che inoltri le chiamate sia a GitHub sia a Sentry, così Claude vede un solo server con tutti i tool.
[[slnc 350]]
Risposta D. Avviare Claude Code con un flag che seleziona i server da attivare per quel compito, indicando sia github sia sentry, perché ne è attivo uno alla volta.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. I tool di tutti i server configurati, di progetto e utente, vengono scoperti all'avvio e sono disponibili simultaneamente (2.4-K3). Non serve nessuna configurazione per compito.
[[slnc 350]]
La B è sbagliata. Premessa falsa: gli scope si sommano. Spostarlo inoltre imporrebbe a tutto il team un server che per ora è personale e sperimentale.
[[slnc 350]]
La C è sbagliata. Sovra-ingegnerizzazione: l'aggregazione la fa già il client, che collega tutti i server configurati nella stessa sessione.
[[slnc 350]]
La D è sbagliata. Non c'è bisogno di scegliere: tutti i server configurati sono attivi insieme. Il limite «uno alla volta» non esiste.
[[slnc 350]]
[[slnc 1400]]

## Domanda 27

Domanda 27, task statement 3.4.
[[slnc 700]]
Un compito in due fasi: prima mappare come 220 file usano il vecchio client di autenticazione, poi modificare 15 moduli. Dopo la fase di scoperta, svolta nella sessione principale con Grep e Read, /context mostra l'84% della finestra occupato da output di ricerca, e durante le modifiche Claude dimentica decisioni prese all'inizio. Al prossimo compito simile, cosa conviene fare?
[[slnc 700]]
Risposta A. Svolgere la scoperta in plan mode, così Claude legge i 220 file senza modificarli e poi passa alle modifiche una volta approvato il piano.
[[slnc 350]]
Risposta B. Affidare la fase di scoperta al subagente Explore, che lavora nel proprio contesto e restituisce alla sessione principale solo un riepilogo.
[[slnc 350]]
Risposta C. Aggiungere al CLAUDE.md di progetto l'istruzione di leggere solo le prime 50 righe di ogni file, così l'output della scoperta resta contenuto.
[[slnc 350]]
Risposta D. Lanciare /compact al termine della fase di scoperta, prima di cominciare a modificare i 15 moduli, per liberare spazio nella finestra di contesto.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la B.
[[slnc 350]]
La A è sbagliata. Il plan mode protegge dalle modifiche premature, ma da solo non dice dove finisce l'output: le letture che restano nella sessione principale la riempiono allo stesso modo.
[[slnc 350]]
La B è corretta. Explore isola l'output verboso della scoperta: la sessione principale riceve solo le conclusioni e conserva spazio per la fase di modifica (3.4-K4, 3.4-S3).
[[slnc 350]]
La C è sbagliata. Sopprime informazioni: gli usi del client possono trovarsi ovunque nel file, e la mappa ne uscirebbe incompleta. Il problema non è quanto si legge, ma dove finisce.
[[slnc 350]]
La D è sbagliata. Rimedio a posteriori: il contesto si è già riempito, e il riassunto automatico perde dettagli, comprese le decisioni prese all'inizio.
[[slnc 350]]
[[slnc 1400]]

## Domanda 28

Domanda 28, task statement 3.3.
[[slnc 700]]
Il team crea .claude/rules/terraform.md con questo frontmatter: applies_to: "infra/*/.tf". Una settimana dopo, /context mostra che la regola è caricata nel 100% delle sessioni, anche quando si modificano solo file Python, e occupa circa 2.000 token ciascuna. Qual è la correzione?
[[slnc 700]]
Risposta A. Spostare il contenuto in infra/CLAUDE.md, così le convenzioni Terraform si caricano solo quando Claude lavora dentro quella cartella.
[[slnc 350]]
Risposta B. Rinominare il file in terraform.tf.md, così Claude Code associa la regola ai file con la stessa estensione e la carica solo su quelli.
[[slnc 350]]
Risposta C. Sostituire applies_to con paths: ["infra/*/.tf"]: è il campo del frontmatter che attiva una regola in base al file modificato.
[[slnc 350]]
Risposta D. Aggiungere al frontmatter alwaysApply: false, che disattiva il caricamento automatico della regola fuori dai file indicati da applies_to.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Funziona solo per i file sotto infra/: i .tf in altre cartelle resterebbero scoperti. E non corregge l'errore nella regola, che si può sistemare con un campo.
[[slnc 350]]
La B è sbagliata. Feature inesistente: il nome del file non determina quando la regola si attiva. Conta solo il campo paths del frontmatter.
[[slnc 350]]
La C è corretta. Il campo riconosciuto è paths, con una lista di glob. applies_to non esiste: viene ignorato, e una regola senza paths si carica sempre, come se fosse parte del CLAUDE.md di progetto (3.3-K1).
[[slnc 350]]
La D è sbagliata. Campo inesistente in Claude Code (viene da altri strumenti): non cambia nulla, e il glob resta in un campo che nessuno legge.
[[slnc 350]]
[[slnc 1400]]

Fine della parte 3 del quiz su claude code team config.
