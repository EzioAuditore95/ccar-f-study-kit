# Quiz: hello-world

<!-- generato da build_quiz.py: non modificare a mano. anchor: task-hello-world -->

Quiz audio sul task hello-world. 6 domande.
[[slnc 700]]
Agente di produttivita' per sviluppatori: esplora un repository, individua un bug e lo corregge usando solo strumenti built-in. Gli item riguardano la scelta dello strumento giusto e cosa garantisce davvero il confinamento.
[[slnc 700]]
Per ogni domanda ascolti le quattro risposte, poi c'è una pausa per scegliere. Se ti serve più tempo, metti in pausa il lettore.
[[slnc 1400]]

## Domanda 1

Domanda 1, task statement 1.5.
[[slnc 700]]
L'agente di debug ha allowed_tools=["Read","Edit","Bash"] e deve poter eseguire lo script per verificare la correzione. Il system prompt gli vieta i comandi git; in due run su venti ha comunque eseguito git commit. Quale intervento dà una garanzia deterministica senza togliergli la verifica?
[[slnc 700]]
Risposta A. Aggiungere tre few-shot in cui l'agente verifica la correzione con Bash ed evita i comandi git.
[[slnc 350]]
Risposta B. Un controllo runtime (hook o callback sui permessi) che blocca i comandi Bash che iniziano per git.
[[slnc 350]]
Risposta C. Ripetere il divieto nel system prompt, in maiuscolo e in due punti, spiegando che i commit li fa la CI.
[[slnc 350]]
Risposta D. Rimuovere Bash da allowed_tools e lasciare Read ed Edit, così nessun comando git è eseguibile.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la B.
[[slnc 350]]
La A è sbagliata. I few-shot orientano la scelta, non la vincolano: stessa natura probabilistica dell'istruzione.
[[slnc 350]]
La B è corretta. L'enforcement programmatico decide prima dell'esecuzione e non dipende dall'aderenza del modello, lasciando intatto l'uso legittimo di Bash.
[[slnc 350]]
La C è sbagliata. Resta un'istruzione probabilistica: abbassa la frequenza, non porta il tasso di violazione a zero.
[[slnc 350]]
La D è sbagliata. Deterministico ma sproporzionato: l'agente non può più eseguire lo script, cioè perde il passo di verifica che rende utile il task.
[[slnc 350]]
[[slnc 1400]]

## Domanda 2

Domanda 2, task statement 2.5.
Attenzione: le risposte corrette sono due.
[[slnc 700]]
In un monorepo da 4.000 file devi (1) trovare tutti i punti che chiamano process_refund e (2) elencare tutti i file di test *.test.tsx ovunque si trovino. Quali DUE strumenti built-in sono quelli giusti? (Scegline due.)
[[slnc 700]]
Risposta A. Grep per il primo obiettivo, cercando process_refund nel contenuto dei file.
[[slnc 350]]
Risposta B. Bash con cat su ogni file, analizzando il testo prodotto per entrambi gli obiettivi.
[[slnc 350]]
Risposta C. Read sui file di ingresso, seguendo gli import fino ai chiamanti di process_refund.
[[slnc 350]]
Risposta D. Glob per il secondo obiettivo, con il pattern */.test.tsx sui percorsi.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
Le risposte corrette sono la A e la D.
[[slnc 350]]
La A è corretta. Grep cerca dentro il contenuto dei file: è lo strumento per trovare i chiamanti di una funzione.
[[slnc 350]]
La B è sbagliata. Riporta nel contesto l'intero repository per ottenere quello che una ricerca mirata restituisce in una riga.
[[slnc 350]]
La C è sbagliata. Read serve dopo, per approfondire i punti trovati: usarlo come strategia di ricerca satura il contesto senza garantire copertura.
[[slnc 350]]
La D è corretta. Glob fa pattern matching sui percorsi: è lo strumento per elencare file per nome o estensione, ovunque si trovino.
[[slnc 350]]
[[slnc 1400]]

## Domanda 3

Domanda 3, task statement 2.5.
[[slnc 700]]
L'agente prova a correggere una riga con Edit, ma la stringa da sostituire compare identica in dodici punti del file e lo strumento fallisce perché l'ancora non è univoca. Il file è lungo 340 righe. Qual è il fallback corretto?
[[slnc 700]]
Risposta A. Write diretto del file ricostruito dal contesto, per evitare di rileggere un file già visto.
[[slnc 350]]
Risposta B. Ripetere Edit con la stessa stringa finché lo strumento non trova l'occorrenza giusta.
[[slnc 350]]
Risposta C. Bash con sed -i sulla stringa, così la sostituzione avviene senza bisogno di un'ancora.
[[slnc 350]]
Risposta D. Read del file completo, poi Write del contenuto con la sola riga interessata modificata.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Scrivere senza avere letto il contenuto attuale sovrascrive tutto ciò che l'agente non ha in contesto.
[[slnc 350]]
La B è sbagliata. Il fallimento è deterministico: l'ancora resterà non univoca a ogni tentativo.
[[slnc 350]]
La C è sbagliata. Applicherebbe la sostituzione a tutte e dodici le occorrenze, cioè proprio l'ambiguità che ha fatto fallire Edit.
[[slnc 350]]
La D è corretta. Quando non esiste un'ancora univoca, l'operazione affidabile è leggere tutto il file e riscriverlo con la modifica applicata.
[[slnc 350]]
[[slnc 1400]]

## Domanda 4

Domanda 4, task statement 2.3.
[[slnc 700]]
Nella versione con API grezza, i tool read_file / edit_file sono funzioni Python scritte da te. Su 300 run di test, in uno il modello chiede di leggere ../../.ssh/id_rsa. Qual è la protezione corretta?
[[slnc 700]]
Risposta A. Istruire nel system prompt di restare nella cartella del task, spiegando che fuori ci sono credenziali.
[[slnc 350]]
Risposta B. Rifiutare i percorsi che contengono .. o iniziano con ~, con un filtro sulla stringa ricevuta.
[[slnc 350]]
Risposta C. Risolvere il percorso in assoluto e verificare in codice che stia dentro la directory del task.
[[slnc 350]]
Risposta D. Affidarsi al permission model dell'harness, che confina i tool di lettura alla working directory.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Istruzione probabilistica su un accesso a credenziali: la classe di rischio richiede una garanzia, non una preferenza.
[[slnc 350]]
La B è sbagliata. Filtro sulla stringa: aggirabile con un percorso assoluto o un symlink, perché controlla la scrittura del path e non la sua destinazione.
[[slnc 350]]
La C è corretta. È il principio dei tool vincolati (un load_document che valida l'input al posto di un accesso generico): il confinamento va deciso dal codice che esegue, sulla forma canonica del percorso, l'unico punto che il modello non può aggirare.
[[slnc 350]]
La D è sbagliata. Con l'API grezza non c'è nessun harness: se il codice esegue quello che il modello chiede, non c'è nessun altro controllo.
[[slnc 350]]
[[slnc 1400]]

## Domanda 5

Domanda 5, fondamenti tecnici.
[[slnc 700]]
Lo script termina in 0,2 secondi, senza output e senza errori. Il codice è async def main(): ... seguito, a fondo file, da main(). Cosa sta succedendo?
[[slnc 700]]
Risposta A. Serve await main() a livello di modulo, così il programma aspetta la fine della funzione.
[[slnc 350]]
Risposta B. main() crea una coroutine che nessuno esegue: serve asyncio.run(main()).
[[slnc 350]]
Risposta C. query() fallisce in silenzio perché mancano le credenziali, e lo stream si chiude subito.
[[slnc 350]]
Risposta D. Manca la configurazione del logging, quindi i messaggi dell'agente non arrivano a schermo.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la B.
[[slnc 350]]
La A è sbagliata. await fuori da una funzione asincrona è un errore di sintassi in uno script: non è il modo di avviare il loop.
[[slnc 350]]
La B è corretta. Senza un event loop la coroutine viene creata e scartata; il programma non entra mai nel corpo della funzione.
[[slnc 350]]
La C è sbagliata. Un problema di autenticazione produrrebbe un'eccezione o un messaggio d'errore, non un'uscita pulita immediata.
[[slnc 350]]
La D è sbagliata. Il logging spiegherebbe l'assenza di output, non la durata di una frazione di secondo.
[[slnc 350]]
[[slnc 1400]]

## Domanda 6

Domanda 6, task statement 5.4.
[[slnc 700]]
Su un sistema legacy da 4.000 file l'agente carica in anticipo tutti i file che sembrano rilevanti. Dopo un'ora di sessione inizia a rispondere citando «pattern tipici» invece delle classi concrete trovate all'inizio. Qual è la strategia più efficace?
[[slnc 700]]
Risposta A. Esplorare per gradi con Grep e Read, delegare le fasi verbose a subagenti e salvare i findings in uno scratchpad.
[[slnc 350]]
Risposta B. Eseguire /compact dopo ogni turno, così il contesto resta piccolo e l'attenzione concentrata.
[[slnc 350]]
Risposta C. Alzare max_turns e ricaricare i file principali ogni 20 turni, per rinfrescare i dettagli dimenticati.
[[slnc 350]]
Risposta D. Passare a un modello con context window più grande, così tutti i file rilevanti restano in contesto.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Affronta la causa: il contesto si riempie di output esplorativo e degrada. Isolare la scoperta e persistere i fatti mantiene stabile il ragionamento.
[[slnc 350]]
La B è sbagliata. La compattazione è utile quando il contesto si riempie, ma applicata a ogni turno comprime proprio i dettagli specifici che si vogliono conservare.
[[slnc 350]]
La C è sbagliata. Più turni e più ricaricamenti sulla stessa sessione degradata aggiungono contesto, non lucidità.
[[slnc 350]]
La D è sbagliata. Una finestra più ampia non risolve la qualità dell'attenzione: più materiale irrilevante peggiora anche il recupero delle informazioni centrali.
[[slnc 350]]
[[slnc 1400]]

Fine del quiz su hello-world.
