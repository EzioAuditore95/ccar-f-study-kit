# Quiz: claude_code_team_config (1 di 3)

<!-- generato da build_quiz.py: non modificare a mano. anchor: task-team-config -->

Quiz audio sul task claude code team config, parte 1 di 3: domande da 1 a 10.
[[slnc 700]]
Un team configura Claude Code su un monorepo condiviso: CLAUDE.md a più livelli, regole per path, command e skill di progetto, server MCP. Gli ultimi due item nascono dalle verifiche dal vivo di verify_live.py.
[[slnc 700]]
Per ogni domanda ascolti le quattro risposte, poi c'è una pausa per scegliere. Se ti serve più tempo, metti in pausa il lettore.
[[slnc 1400]]

## Domanda 1

Domanda 1, task statement 3.1.
[[slnc 700]]
Un nuovo sviluppatore segnala che Claude non applica le convenzioni di test che il resto del team vede rispettate da mesi. Le convenzioni sono scritte in ~/.claude/CLAUDE.md sul portatile del tech lead. Qual è l'intervento corretto?
[[slnc 700]]
Risposta A. Aggiungere le convenzioni a .claude/settings.json in un campo instructions, condiviso con il repository.
[[slnc 350]]
Risposta B. Spostare le convenzioni nel CLAUDE.md di progetto (root o .claude/CLAUDE.md), versionato nel repository.
[[slnc 350]]
Risposta C. Far copiare il file del tech lead nel ~/.claude/CLAUDE.md del nuovo sviluppatore, così riceve le stesse convenzioni.
[[slnc 350]]
Risposta D. Far lanciare Claude Code con --resume su una sessione del tech lead, così da ereditarne contesto e istruzioni.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la B.
[[slnc 350]]
La A è sbagliata. Feature inesistente: le istruzioni in linguaggio naturale vivono nei file CLAUDE.md e in .claude/rules/, non in settings.json.
[[slnc 350]]
La B è corretta. ~/.claude/CLAUDE.md è user-level: vale solo per chi lo possiede e non viaggia con il repository. Le istruzioni del team vanno a livello di progetto, dove ogni clone le riceve.
[[slnc 350]]
La C è sbagliata. Funziona per lui oggi, ma lascia la causa al suo posto: ogni nuovo ingresso ripete il problema e le copie divergono nel tempo.
[[slnc 350]]
La D è sbagliata. --resume riprende una conversazione, non carica la configurazione di un altro utente. Risolve un altro problema.
[[slnc 350]]
[[slnc 1400]]

## Domanda 2

Domanda 2, task statement 3.1.
[[slnc 700]]
Monorepo con 12 package. Il CLAUDE.md di root ha 1.900 righe con gli standard di tutti i package, e Claude applica spesso convenzioni Terraform mentre lavori su un package React. Con /memory vedi caricato solo il file di root. Qual è l'intervento più manutenibile?
[[slnc 700]]
Risposta A. Dividere gli standard in .claude/rules/ per argomento e fare @import nei CLAUDE.md dei package solo di quelli pertinenti.
[[slnc 350]]
Risposta B. Ridurre il file a 500 righe togliendo gli esempi, così il contesto caricato a ogni avvio scende di quasi tre quarti.
[[slnc 350]]
Risposta C. Creare una skill per ciascuno dei 12 package con i suoi standard, da invocare all'inizio del lavoro su quel package.
[[slnc 350]]
Risposta D. Aggiungere in cima al file di root l'istruzione «ignora le sezioni che non riguardano il package su cui stai lavorando ora».
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Il problema è il file monolitico sempre caricato. File tematici più import selettivi, decisi da chi conosce ogni package, fanno arrivare a ciascuno solo ciò che lo riguarda.
[[slnc 350]]
La B è sbagliata. Riduce i token ma non lo scoping: le regole Terraform restano caricate nel package React, e in più si perdono gli esempi che rendevano chiari gli standard.
[[slnc 350]]
La C è sbagliata. Le skill sono on-demand: servono per workflow specifici, non per standard che devono valere sempre. Se nessuno la invoca, le regole non arrivano.
[[slnc 350]]
La D è sbagliata. Prompt al posto di una garanzia: tutto il file resta nel contesto, e la scelta della sezione giusta resta affidata all'inferenza del modello.
[[slnc 350]]
[[slnc 1400]]

## Domanda 3

Domanda 3, task statement 3.2.
[[slnc 700]]
La skill di progetto /analyze-deps esplora il codebase e produce circa 3.000 righe di output. Dopo averla usata, nella sessione principale Claude comincia a confondere classi analizzate prima. Quale configurazione risolve il problema?
[[slnc 700]]
Risposta A. allowed-tools: [Read] nel frontmatter, così la skill può solo leggere e non lascia effetti collaterali in sessione.
[[slnc 350]]
Risposta B. Spostare le istruzioni della skill nel CLAUDE.md di progetto, così l'analisi segue in ogni sessione le stesse convenzioni.
[[slnc 350]]
Risposta C. Lanciare /compact dopo ogni esecuzione della skill, così l'output dell'analisi viene riassunto prima di proseguire.
[[slnc 350]]
Risposta D. context: fork nel frontmatter di SKILL.md, così alla sessione principale arriva solo il risultato finale.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. allowed-tools limita i permessi, non la quantità di contesto prodotta: la skill leggerebbe gli stessi file e produrrebbe lo stesso output.
[[slnc 350]]
La B è sbagliata. Peggiora: il CLAUDE.md è sempre caricato, e l'analisi verbosa finirebbe comunque nella sessione principale.
[[slnc 350]]
La C è sbagliata. Rimedio a posteriori: il contesto viene prima inquinato e poi compresso, perdendo dettagli. Il fork evita il problema alla radice.
[[slnc 350]]
La D è corretta. È il caso d'uso esatto di context: fork: la skill gira in un sub-agente isolato, e l'output verboso o esplorativo non inquina la conversazione principale.
[[slnc 350]]
[[slnc 1400]]

## Domanda 4

Domanda 4, task statement 3.2.
Attenzione: le risposte corrette sono due.
[[slnc 700]]
Stai scrivendo la skill /scaffold-migration. Requisiti: (1) se viene invocata senza argomenti deve suggerire allo sviluppatore di indicare il nome della tabella; (2) durante l'esecuzione può solo scrivere file, niente comandi distruttivi. Quali DUE campi del frontmatter usi?
[[slnc 700]]
Risposta A. argument-hint, per suggerire il nome della tabella quando l'argomento manca.
[[slnc 350]]
Risposta B. context: fork, così la skill gira isolata e non può toccare la sessione principale.
[[slnc 350]]
Risposta C. allowed-tools, ristretto alle sole operazioni di scrittura file durante l'esecuzione.
[[slnc 350]]
Risposta D. disable-destructive: true, per bloccare i comandi distruttivi durante l'esecuzione.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
Le risposte corrette sono la A e la C.
[[slnc 350]]
La A è corretta. È il campo pensato per ricordare allo sviluppatore quali argomenti passare.
[[slnc 350]]
La B è sbagliata. Isola il contesto della skill, ma non chiede argomenti e non limita gli strumenti: risolve un altro problema.
[[slnc 350]]
La C è corretta. La guida (3.2-S3) indica allowed-tools nel frontmatter come il modo per restringere gli strumenti disponibili durante l'esecuzione della skill: elencando solo la scrittura file si escludono i comandi distruttivi, come chiede il requisito (2).
[[slnc 350]]
La D è sbagliata. Feature inesistente: il frontmatter delle skill non ha questo campo. La restrizione degli strumenti durante la skill si ottiene con allowed-tools.
[[slnc 350]]
[[slnc 1400]]

## Domanda 5

Domanda 5, task statement 3.3.
[[slnc 700]]
Nel monorepo le convenzioni Terraform riguardano solo terraform/, mentre quelle sui test riguardano i file *.test.ts sparsi in 40 cartelle. Oggi è tutto nel CLAUDE.md di root, e misuri che circa il 30% del contesto caricato sono regole irrilevanti per il file che stai modificando. Qual è l'intervento?
[[slnc 700]]
Risposta A. Un CLAUDE.md in terraform/ e uno in ognuna delle 40 cartelle con test, ciascuno con le sue convenzioni.
[[slnc 350]]
Risposta B. Due file in .claude/rules/, con frontmatter paths: ["terraform//"] e paths: ["/.test.ts"].
[[slnc 350]]
Risposta C. Spostare i due blocchi in file separati e includerli con @import dal CLAUDE.md di root.
[[slnc 350]]
Risposta D. Due skill di progetto, /terraform e /testing, con una description che spiega quando usarle.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la B.
[[slnc 350]]
La A è sbagliata. Per Terraform funzionerebbe, ma i CLAUDE.md sono legati alle directory: per i test servono 40 copie da tenere allineate.
[[slnc 350]]
La B è corretta. Le regole con paths si caricano solo quando si modificano file che corrispondono al glob, dovunque si trovino: meno token e nessuna regola fuori posto.
[[slnc 350]]
La C è sbagliata. L'import rende il file modulare ma lo carica sempre: il 30% di contesto irrilevante resta dov'è.
[[slnc 350]]
La D è sbagliata. Una skill arriva nel contesto per invocazione manuale oppure quando Claude sceglie di caricarla in base alla description, e quella scelta non è deterministica. Le regole con paths invece si caricano in modo deterministico sui file che corrispondono al glob (sample question 6 della guida).
[[slnc 350]]
[[slnc 1400]]

## Domanda 6

Domanda 6, task statement 3.4.
[[slnc 700]]
In una giornata ricevi tre richieste: (1) aggiungere un controllo sul formato di una data in una funzione, con uno stack trace che indica già la riga; (2) migrare da una libreria HTTP a un'altra in 45 file; (3) scegliere fra due approcci di integrazione con requisiti infrastrutturali diversi. Come le affronti?
[[slnc 700]]
Risposta A. Esecuzione diretta per (1); plan mode per (2) e (3), seguito dall'esecuzione del piano approvato.
[[slnc 350]]
Risposta B. Esecuzione diretta per tutte, passando in plan mode solo se durante il lavoro emerge complessità.
[[slnc 350]]
Risposta C. Esecuzione diretta per (1) e (2), perché la migrazione è meccanica; plan mode solo per (3).
[[slnc 350]]
Risposta D. Plan mode per tutte e tre, così ogni modifica viene esplorata e approvata prima di toccare il codice.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Una modifica singola e ben delimitata non ha bisogno di pianificazione. Una migrazione su 45 file e una decisione architetturale sì: esplorare e progettare prima evita rework costoso.
[[slnc 350]]
La B è sbagliata. La complessità di (2) e (3) è già dichiarata nella richiesta: aspettare che emerga significa scoprirla a metà lavoro.
[[slnc 350]]
La C è sbagliata. Su 45 file le dipendenze e i casi particolari emergono tardi: la guida indica proprio le migrazioni di libreria su decine di file come caso da plan mode, seguito dall'esecuzione del piano.
[[slnc 350]]
La D è sbagliata. Sovra-ingegnerizzazione: per un controllo su una riga già individuata la pianificazione è solo overhead.
[[slnc 350]]
[[slnc 1400]]

## Domanda 7

Domanda 7, task statement 3.5.
[[slnc 700]]
Chiedi a Claude di trasformare un CSV di log (12 colonne, 80.000 righe) in record normalizzati. Dopo quattro iterazioni con descrizioni in prosa sempre più dettagliate, sulle 200 righe di prova il campo durata viene interpretato in secondi nel 30% dei casi e in millisecondi nel resto. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Riscrivere la descrizione come elenco puntato numerato, con le regole sulle unità di misura in maiuscolo.
[[slnc 350]]
Risposta B. Passare in plan mode e far proporre a Claude un piano della trasformazione prima della prossima iterazione.
[[slnc 350]]
Risposta C. Aggiungere al prompt «presta molta attenzione alle unità di misura di ogni campo numerico del CSV».
[[slnc 350]]
Risposta D. Fornire 2-3 esempi concreti di riga di input e record atteso, con almeno uno che converte la durata.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Resta prosa: cambia la forma, non l'ambiguità di fondo.
[[slnc 350]]
La B è sbagliata. Il problema non è la pianificazione del lavoro ma la specifica della trasformazione: risolve un altro problema.
[[slnc 350]]
La C è sbagliata. Istruzione vaga: non dice quale unità è quella giusta, quindi non può eliminare l'incoerenza.
[[slnc 350]]
La D è corretta. Quando la prosa viene interpretata in modo incoerente, esempi concreti di input/output sono il modo più efficace per comunicare la trasformazione attesa.
[[slnc 350]]
[[slnc 1400]]

## Domanda 8

Domanda 8, task statement 2.4.
[[slnc 700]]
Il team di 14 sviluppatori vuole un server MCP GitHub condiviso da tutti, senza che il token finisca nel repository. Uno sviluppatore vuole anche provare per due settimane un server MCP sperimentale solo per sé. Come configuri i due server?
[[slnc 700]]
Risposta A. GitHub in .mcp.json con ${GITHUB_TOKEN} letto dall'ambiente; sperimentale nel ~/.claude.json dello sviluppatore.
[[slnc 350]]
Risposta B. Entrambi nel ~/.claude.json di ciascuno, così il token resta sulla macchina di chi lo usa e fuori dal repo.
[[slnc 350]]
Risposta C. Entrambi in .mcp.json con il token in chiaro, e .mcp.json aggiunto al .gitignore per non committarlo.
[[slnc 350]]
Risposta D. Un server MCP GitHub custom interno che legge il token da un vault, più quello sperimentale in .mcp.json.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. .mcp.json è versionato e condiviso, e l'espansione delle variabili d'ambiente tiene fuori i segreti. ~/.claude.json è lo scope personale. I due server sono disponibili insieme.
[[slnc 350]]
La B è sbagliata. Ognuno configura a mano il server condiviso: niente versionamento e configurazioni che divergono.
[[slnc 350]]
La C è sbagliata. Protegge il token ma annulla la condivisione: nessun collega riceve più la configurazione, e il server sperimentale finisce comunque nello scope di progetto.
[[slnc 350]]
La D è sbagliata. Sovra-ingegnerizzazione: per un'integrazione standard conviene il server della community, e il server sperimentale finirebbe nello scope di progetto, imposto a tutti i 14 sviluppatori.
[[slnc 350]]
[[slnc 1400]]

## Domanda 9

Domanda 9, task statement 5.4.
Attenzione: le risposte corrette sono due.
[[slnc 700]]
Dopo due ore di esplorazione di un codebase legacy, Claude comincia a rispondere citando «i pattern tipici di un servizio di pagamento» invece delle classi specifiche che aveva trovato un'ora prima. Quali DUE interventi contrastano questo degrado?
[[slnc 700]]
Risposta A. Delegare le fasi di scoperta verbose a subagenti Explore, che restituiscono solo una sintesi.
[[slnc 350]]
Risposta B. Far mantenere a Claude uno scratchpad su file con i risultati chiave, da consultare per le domande successive.
[[slnc 350]]
Risposta C. Ripartire con una sessione nuova ogni 30 minuti, così il contesto resta corto e privo di rumore.
[[slnc 350]]
Risposta D. Alzare max_tokens delle risposte, così Claude ha spazio per citare per esteso le classi trovate prima.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
Le risposte corrette sono la B e la A.
[[slnc 350]]
La A è corretta. L'output rumoroso resta nel contesto del subagente, e la sessione principale conserva la visione d'insieme.
[[slnc 350]]
La B è corretta. Lo scratchpad conserva ciò che è stato scoperto al di fuori della finestra di contesto che si sta degradando.
[[slnc 350]]
La C è sbagliata. Azzera anche le scoperte utili: senza un riassunto iniettato nel nuovo contesto si ricomincia da capo.
[[slnc 350]]
La D è sbagliata. Agisce sulla lunghezza della risposta, non su ciò che il modello ricorda: risolve un altro problema.
[[slnc 350]]
[[slnc 1400]]

## Domanda 10

Domanda 10, task statement 3.1.
[[slnc 700]]
Uno script di automazione usa l'Agent SDK (query()) nella cartella del repository, con setting_sources=["user"] copiato da un esempio. Nelle sessioni interattive di Claude Code le convenzioni del CLAUDE.md di progetto vengono applicate; nello script non vengono applicate in nessuna delle ultime 25 esecuzioni notturne. Qual è la causa più probabile?
[[slnc 700]]
Risposta A. query() non carica i file CLAUDE.md da solo: il loro contenuto va incollato nel prompt di ogni chiamata.
[[slnc 350]]
Risposta B. L'SDK cerca le istruzioni in .claude/config.md, quindi il CLAUDE.md di progetto va rinominato così.
[[slnc 350]]
Risposta C. Lo script legge solo ~/.claude/CLAUDE.md, quindi il file di progetto va spostato lì perché l'SDK lo veda.
[[slnc 350]]
Risposta D. Manca "project" in setting_sources: CLAUDE.md e .claude/ del repo si caricano solo da quella sorgente.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Falso: l'SDK carica i CLAUDE.md quando la sorgente giusta è attiva. Incollarli nel prompt funziona, ma duplica la configurazione nel codice, che smette di seguire le modifiche al file versionato.
[[slnc 350]]
La B è sbagliata. Feature inesistente: non esiste un file .claude/config.md che l'SDK cerchi al posto di CLAUDE.md.
[[slnc 350]]
La C è sbagliata. Risolve il sintomo per una sola persona: il livello utente non viaggia con il repository, e gli altri script del team continuerebbero a non ricevere le convenzioni.
[[slnc 350]]
La D è corretta. Con la sola sorgente user l'SDK legge la configurazione personale, non quella del repository. Senza l'opzione l'SDK caricherebbe tutte le sorgenti; con [] nessuna (verificato in verify_live.py).
[[slnc 350]]
[[slnc 1400]]

Fine della parte 1 del quiz su claude code team config.
