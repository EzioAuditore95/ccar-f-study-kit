# Quiz: coordinator_agent_basic

<!-- generato da build_quiz.py: non modificare a mano. anchor: task-coordinator -->

Quiz audio sul task coordinator agent basic. 7 domande.
[[slnc 700]]
Sistema hub-and-spoke: un coordinator legge il ticket e delega a subagenti specializzati con tool ristretti. Gli item riguardano il passaggio di contesto, l'enforcement della delega e cosa conta come prova che sia avvenuta.
[[slnc 700]]
Per ogni domanda ascolti le quattro risposte, poi c'è una pausa per scegliere. Se ti serve più tempo, metti in pausa il lettore.
[[slnc 1400]]

## Domanda 1

Domanda 1, task statement 2.3.
[[slnc 700]]
Un coordinator delega a quattro subagenti; un server MCP espone otto tool azione. Oggi gli allowedTools del coordinator includono Task e anche gli otto tool azione, e il suo prompt gli vieta di usarli. Nei log il coordinator ha chiamato process_refund direttamente in 31 casi su 500, saltando la delega. Qual è la correzione?
[[slnc 700]]
Risposta A. Lasciare al coordinator solo Task e dichiarare i tool azione nelle AgentDefinition dei subagenti.
[[slnc 350]]
Risposta B. Un hook PostToolUse che, se process_refund arriva dal coordinator, segna il risultato come errore.
[[slnc 350]]
Risposta C. Togliere gli otto tool dalla sessione e far restituire ai subagenti le azioni in JSON, eseguite dal codice.
[[slnc 350]]
Risposta D. Rendere il divieto più esplicito nel prompt del coordinator, con due esempi di delega di un rimborso.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. È l'accesso ai tool limitato al ruolo: ogni AgentDefinition dichiara le proprie restrizioni sui tool e il coordinator tiene solo Task per delegare. Un tool che il coordinator non ha non può chiamarlo.
[[slnc 350]]
La B è sbagliata. Interviene dopo l'esecuzione: il rimborso è già partito quando l'hook vede il risultato. Risolve un altro problema (la reazione), non la prevenzione.
[[slnc 350]]
La C è sbagliata. Sovra-ingegnerizzazione: rinuncia al tool use strutturato dei subagenti e sposta in codice un dispatcher da scrivere e mantenere, per un problema di sola distribuzione dei tool.
[[slnc 350]]
La D è sbagliata. Un divieto in linguaggio naturale resta probabilistico: è esattamente ciò che i log mostrano già fallire nel 6% dei casi.
[[slnc 350]]
[[slnc 1400]]

## Domanda 2

Domanda 2, task statement 1.3.
Attenzione: le risposte corrette sono due.
[[slnc 700]]
Su 40 report prodotti in una settimana, 37 sono generici e non citano nulla di quanto trovato dagli agenti a monte, benché quelli abbiano lavorato correttamente. Il problema è nel subagente di sintesi. Quali DUE interventi risolvono la causa? (Scegline due.)
[[slnc 700]]
Risposta A. Far restituire agli agenti a monte dati strutturati con contenuto e metadati (fonte, data).
[[slnc 350]]
Risposta B. Far rileggere alla sintesi la cronologia della sessione del coordinator prima di scrivere.
[[slnc 350]]
Risposta C. Passare i findings completi degli agenti a monte nel prompt del subagente di sintesi.
[[slnc 350]]
Risposta D. Aumentare la finestra di contesto del subagente di sintesi, così tiene tutti i findings a monte.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
Le risposte corrette sono la C e la A.
[[slnc 350]]
La A è corretta. Conserva l'attribuzione attraverso il passaggio: senza, la sintesi riceve prosa e non può ricostruire da dove venga ogni affermazione.
[[slnc 350]]
La B è sbagliata. I subagenti operano con contesto isolato e non condividono memoria fra invocazioni: non c'è cronologia da rileggere.
[[slnc 350]]
La C è corretta. Un subagente non eredita automaticamente la conversazione del coordinator: il contesto che gli serve va fornito esplicitamente.
[[slnc 350]]
La D è sbagliata. Il problema non è lo spazio: quelle informazioni non gli sono mai state consegnate.
[[slnc 350]]
[[slnc 1400]]

## Domanda 3

Domanda 3, task statement 1.3.
[[slnc 700]]
Le AgentDefinition dei quattro subagenti sono configurate correttamente, ma su 50 richieste di test il coordinator non ne invoca nessuno: nei log non compare nessuna chiamata di delega e risponde a parole in tutti i 50 casi. Cosa controlli per primo?
[[slnc 700]]
Risposta A. Che il tool di spawning (Task) sia fra gli allowedTools del coordinator.
[[slnc 350]]
Risposta B. Che ogni AgentDefinition dichiari il coordinator come agente padre nella configurazione.
[[slnc 350]]
Risposta C. Che esista un server MCP dedicato alla delega, registrato nella sessione del coordinator.
[[slnc 350]]
Risposta D. Che i quattro subagenti siano registrati in .mcp.json insieme agli altri server del progetto.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Definire i subagenti non basta: la delega è una tool call, e quel tool deve essere fra quelli che il coordinator può chiamare.
[[slnc 350]]
La B è sbagliata. La relazione non si dichiara nella definizione del subagente: è la chiamata di spawning a stabilirla.
[[slnc 350]]
La C è sbagliata. Lo spawning è un meccanismo dell'harness, non un tool MCP da scrivere.
[[slnc 350]]
La D è sbagliata. .mcp.json configura server MCP, non subagenti.
[[slnc 350]]
[[slnc 1400]]

## Domanda 4

Domanda 4, task statement 1.1.
[[slnc 700]]
Nel 4% dei ticket il coordinator conclude con «Ho inoltrato il ticket al team billing, se ne occuperanno loro», ma nei log non c'è nessuna chiamata di delega né di azione. Come deve comportarsi il codice che raccoglie l'esito?
[[slnc 700]]
Risposta A. Alzare max_turns da 5 a 15, così il coordinator ha modo di completare la delega annunciata.
[[slnc 350]]
Risposta B. Aggiungere al prompt «non dire di avere delegato se non l'hai fatto» e controllarlo con una regex.
[[slnc 350]]
Risposta C. Chiedere al coordinator un campo JSON delegated: true e verificarlo a ogni ticket prima di chiudere.
[[slnc 350]]
Risposta D. Accettare come esito solo un tool_use di delega registrato, e trattarne l'assenza come errore.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Il turno si è concluso con una risposta: non è stato interrotto per esaurimento turni.
[[slnc 350]]
La B è sbagliata. Rende il testo più onesto in media, ma continua a fidarsi del testo come prova, regex compresa.
[[slnc 350]]
La C è sbagliata. È ancora un'autodichiarazione, in un formato più rigido: lo stesso modello che ha dichiarato il falso in prosa può dichiararlo in JSON.
[[slnc 350]]
La D è corretta. L'unica prova che un'azione sia avvenuta è la chiamata registrata: il testo dell'assistente non è un indicatore di completamento.
[[slnc 350]]
[[slnc 1400]]

## Domanda 5

Domanda 5, task statement 2.3.
[[slnc 700]]
Il team porta il coordinator sull'API grezza: una chiamata per il coordinator con tools=[delegate] e una per ogni subagente con i propri tool azione. Su 2.000 ticket il coordinator non ha chiamato nessun tool azione, senza alcun callback sui permessi. Qual è la spiegazione corretta?
[[slnc 700]]
Risposta A. I tool azione non compaiono nella lista tools= della chiamata del coordinator.
[[slnc 350]]
Risposta B. tool_choice: "auto" limita il modello ai tool coerenti con il ruolo descritto nel system prompt.
[[slnc 350]]
Risposta C. Ogni subagente gira in un processo separato con permessi propri, isolato da quello del coordinator.
[[slnc 350]]
Risposta D. L'API grezza applica il minimo privilegio e filtra le chiamate ai tool estranei al ruolo dell'agente.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. L'enforcement è strutturale invece che runtime: la lista tools= è proprietà della singola chiamata, e un tool mai presentato al modello non è chiamabile per costruzione.
[[slnc 350]]
La B è sbagliata. auto riguarda se e quale tool chiamare fra quelli forniti: non filtra nulla.
[[slnc 350]]
La C è sbagliata. Nella versione raw il «subagente» è una seconda chiamata fatta dallo stesso processo: la separazione è negli argomenti, non nel processo.
[[slnc 350]]
La D è sbagliata. Non applica nessuna politica: il vincolo esiste solo perché è il codice a decidere cosa mettere in tools= a ogni chiamata.
[[slnc 350]]
[[slnc 1400]]

## Domanda 6

Domanda 6, task statement 1.2.
[[slnc 700]]
Il 30% delle richieste gestite dal subagente billing ha bisogno di un dato dell'account, e il passaggio dal coordinator aggiunge circa 1,8 s. Il team propone che billing chiami direttamente il subagente account, saltando il coordinator. Come valuti la proposta?
[[slnc 700]]
Risposta A. Accettarla: la chiamata diretta fra subagenti elimina un round trip e gli 1,8 s di latenza aggiunta.
[[slnc 350]]
Risposta B. Fondere billing e account in un unico subagente con i tool di entrambi, eliminando la delega.
[[slnc 350]]
Risposta C. Mantenere il passaggio dal coordinator e dare a billing un tool ristretto per leggere l'account.
[[slnc 350]]
Risposta D. Una memoria condivisa che billing e account leggono e scrivono, senza passare dal coordinator.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Riduce i round trip e insieme la possibilità di osservare, gestire gli errori e controllare il flusso in un punto solo.
[[slnc 350]]
La B è sbagliata. Elimina il round trip allargando il ruolo e il set di tool di un agente, cioè peggiorando proprio la selezione che la specializzazione proteggeva.
[[slnc 350]]
La C è corretta. L'hub-and-spoke esiste per osservabilità, gestione errori coerente e controllo del flusso; il caso frequente si risolve con un tool scoped, non aprendo la topologia.
[[slnc 350]]
La D è sbagliata. Stato condiviso implicito fra agenti: rende il comportamento dipendente dall'ordine di esecuzione e difficile da ricostruire.
[[slnc 350]]
[[slnc 1400]]

## Domanda 7

Domanda 7, task statement 1.3.
[[slnc 700]]
Un coordinator di ricerca è configurato con tre AgentDefinition e allowedTools: ["Read", "Grep", "WebSearch"]. In 50 esecuzioni su 50 non lancia nessun subagente: fa le ricerche da solo con WebSearch, e la durata media sale da 4 a 11 minuti. Il system prompt gli chiede esplicitamente di delegare ai subagenti. Qual è la causa più probabile?
[[slnc 700]]
Risposta A. allowedTools del coordinator non include Task, il tool con cui si lanciano i subagenti, e così il coordinator ripiega su WebSearch.
[[slnc 350]]
Risposta B. Le tre AgentDefinition non hanno una description abbastanza dettagliata, così il coordinator non capisce quando conviene delegare a ciascuna.
[[slnc 350]]
Risposta C. Il coordinator ha WebSearch tra i suoi tool e il modello preferisce fare da sé; togliendolo, sarebbe costretto a delegare la ricerca ai subagenti.
[[slnc 350]]
Risposta D. Ogni AgentDefinition deve dichiarare in un campo parent il coordinator che può lanciarla, altrimenti il subagente non è raggiungibile.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. La delega è una chiamata al tool Task: senza Task in allowedTools il coordinator non può lanciare subagenti, e ripiega sui tool che ha (1.3-K1). Nelle versioni recenti dell'SDK il tool si chiama Agent, ma all'esame vale la formulazione della guida.
[[slnc 350]]
La B è sbagliata. Una descrizione povera porta a scegliere male il subagente, non a non delegare mai: in 50 esecuzioni su 50 manca proprio la possibilità di farlo.
[[slnc 350]]
La C è sbagliata. Togliere WebSearch può essere sensato per il ruolo, ma senza Task il coordinator resterebbe senza modo di delegare: risponderebbe a parole invece di cercare.
[[slnc 350]]
La D è sbagliata. Campo inesistente: la relazione padre-figlio nasce dalla chiamata di spawning, non da una dichiarazione nella definizione del subagente.
[[slnc 350]]
[[slnc 1400]]

Fine del quiz su coordinator agent basic.
