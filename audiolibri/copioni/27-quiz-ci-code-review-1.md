# Quiz: ci_code_review (1 di 2)

<!-- generato da build_quiz.py: non modificare a mano. anchor: task-ci-review -->

Quiz audio sul task ci code review, parte 1 di 2: domande da 1 a 9.
[[slnc 700]]
Claude Code gira in una pipeline CI: review automatica delle pull request con commenti inline e generazione di test. Gli ultimi due item nascono dalle esecuzioni reali di review_pr.py sulla PR con problemi piantati.
[[slnc 700]]
Per ogni domanda ascolti le quattro risposte, poi c'è una pausa per scegliere. Se ti serve più tempo, metti in pausa il lettore.
[[slnc 1400]]

## Domanda 1

Domanda 1, task statement 3.6.
[[slnc 700]]
La pipeline esegue claude -p e pubblica i finding come commenti inline sulla PR. Il parser fallisce nel 12% delle esecuzioni, perché l'output è prosa con dentro blocchi JSON formattati in modi diversi. Qual è l'intervento?
[[slnc 700]]
Risposta A. Rendere il parser più tollerante, con regex che estraggono dalla prosa il primo blocco JSON valido.
[[slnc 350]]
Risposta B. Aggiungere al prompt «rispondi esclusivamente con JSON valido, senza testo» e un esempio dell'oggetto atteso.
[[slnc 350]]
Risposta C. Usare --output-format json con --json-schema, con uno schema per file, riga, severità e messaggio.
[[slnc 350]]
Risposta D. Aggiungere il flag --batch, che in CI disattiva la prosa e produce un output deterministico.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Cura il sintomo con una soluzione fragile: ogni nuovo formato dell'output romperà di nuovo il parser.
[[slnc 350]]
La B è sbagliata. Prompt al posto di una garanzia: riduce gli errori ma non li elimina, e il 12% diventerebbe un numero più piccolo, non zero.
[[slnc 350]]
La C è corretta. Sono i flag documentati per ottenere in CI un output strutturato e leggibile dalla macchina.
[[slnc 350]]
La D è sbagliata. Feature inesistente. I flag per la CI sono -p/--print, --output-format json e --json-schema.
[[slnc 350]]
[[slnc 1400]]

## Domanda 2

Domanda 2, task statement 3.6.
[[slnc 700]]
Dopo ogni nuovo commit sulla PR la review riparte e ripubblica gli stessi 14 commenti già presenti. Gli sviluppatori hanno iniziato a silenziare il bot. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Deduplicare in codice, confrontando il testo dei nuovi commenti con quelli già pubblicati sulla PR.
[[slnc 350]]
Risposta B. Alzare la soglia di severità per pubblicare meno commenti, così il rumore percepito dal team cala.
[[slnc 350]]
Risposta C. Eseguire la review solo sul primo commit della PR, così ogni problema viene segnalato una volta sola.
[[slnc 350]]
Risposta D. Passare nel contesto i finding delle review precedenti e chiedere solo i problemi nuovi o ancora aperti.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Il testo generato cambia fra un'esecuzione e l'altra, quindi il confronto esatto fallisce. E non distingue i problemi risolti da quelli ancora aperti.
[[slnc 350]]
La B è sbagliata. Sopprime il segnale: i duplicati restano e spariscono anche finding nuovi e utili.
[[slnc 350]]
La C è sbagliata. Elimina i duplicati, ma anche la review dei problemi introdotti dai commit successivi.
[[slnc 350]]
La D è corretta. Con lo storico in contesto, Claude può distinguere ciò che è già stato segnalato e ciò che è stato corretto.
[[slnc 350]]
[[slnc 1400]]

## Domanda 3

Domanda 3, task statement 4.6.
[[slnc 700]]
Nella pipeline, la stessa sessione Claude che ha generato una modifica riceve poi l'istruzione «ora rivedi il codice che hai scritto». Approva il 96% delle modifiche, mentre una revisione umana a campione trova bug nel 18%. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Far eseguire la review a un'istanza indipendente di Claude, senza il ragionamento della generazione.
[[slnc 350]]
Risposta B. Rendere il prompt di review più severo, chiedendo di trovare almeno 3 problemi in ogni modifica.
[[slnc 350]]
Risposta C. Ripetere la self-review tre volte nella stessa sessione e unire i problemi trovati nelle tre passate.
[[slnc 350]]
Risposta D. Attivare l'extended thinking nella stessa sessione, così la review ragiona più a fondo sul codice scritto.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Chi ha generato il codice conserva il proprio ragionamento ed è meno portato a metterlo in discussione. Un'istanza senza quel contesto trova più problemi sottili.
[[slnc 350]]
La B è sbagliata. Forza falsi positivi quando i problemi non ci sono, e non aiuta a vedere quelli reali.
[[slnc 350]]
La C è sbagliata. Tre passate con lo stesso contesto ripetono lo stesso bias tre volte.
[[slnc 350]]
La D è sbagliata. Più ragionamento sullo stesso contesto non elimina il bias: la guida indica l'istanza indipendente come più efficace sia della self-review sia dell'extended thinking.
[[slnc 350]]
[[slnc 1400]]

## Domanda 4

Domanda 4, task statement 4.1.
[[slnc 700]]
La categoria «commenti inaccurati» della review automatica ha il 60% di falsi positivi. Gli sviluppatori ora ignorano anche i finding di sicurezza, che sono corretti nel 90% dei casi. Qual è il primo intervento?
[[slnc 700]]
Risposta A. Chiedere agli sviluppatori di marcare i falsi positivi per quattro settimane, poi intervenire sui dati.
[[slnc 350]]
Risposta B. Disattivare la categoria rumorosa e intanto riscriverne il criterio in forma esplicita, prima di riattivarla.
[[slnc 350]]
Risposta C. Aggiungere al prompt «sii conservativo e riporta solo finding ad alta confidenza» per tutte le categorie.
[[slnc 350]]
Risposta D. Far assegnare a ogni finding un punteggio di confidenza e pubblicare solo quelli sopra 0,8.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la B.
[[slnc 350]]
La A è sbagliata. Raccoglie dati utili, ma nel frattempo la fiducia continua a scendere, e anche i finding di sicurezza restano ignorati.
[[slnc 350]]
La B è corretta. Una categoria rumorosa erode la fiducia anche in quelle accurate. Spegnerla ripristina la fiducia subito, mentre un criterio esplicito (ad esempio: «segnala solo se il comportamento descritto dal commento contraddice il codice») ne corregge la precisione.
[[slnc 350]]
La C è sbagliata. Istruzione generica: la guida la cita come esempio di ciò che non migliora la precisione rispetto a criteri categoriali specifici.
[[slnc 350]]
La D è sbagliata. La confidenza per finding ha un uso legittimo: instradare i casi incerti alla revisione umana, dopo averla calibrata su un set etichettato (4.6-S3, 5.5-S3). Qui invece è usata senza calibrazione e al posto di un criterio esplicito: la categoria resta definita male, e una soglia di 0,8 non tarata non dice quali falsi positivi taglia.
[[slnc 350]]
[[slnc 1400]]

## Domanda 5

Domanda 5, task statement 4.1.
[[slnc 700]]
La review classifica la severità in modo incoerente: lo stesso pattern (una query SQL costruita concatenando input utente) è «critical» in un file e «minor» in un altro della stessa PR, con il 23% di disaccordo fra esecuzioni. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Classificare ogni finding tre volte e tenere la severità di maggioranza, per assorbire l'oscillazione.
[[slnc 350]]
Risposta B. Impostare la temperatura a 0, così lo stesso pattern riceve la stessa severità in ogni esecuzione.
[[slnc 350]]
Risposta C. Definire criteri espliciti per ogni livello di severità, con esempi di codice concreti per ciascuno.
[[slnc 350]]
Risposta D. Ridurre i livelli di severità da quattro a due, così restano meno confini su cui il modello può sbagliare.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Sovra-ingegnerizzazione: triplica il costo senza chiarire il criterio.
[[slnc 350]]
La B è sbagliata. Riduce la variabilità fra esecuzioni, ma non definisce dove passa il confine fra i livelli: l'incoerenza fra file diversi resta.
[[slnc 350]]
La C è corretta. Criteri espliciti ancorati a esempi concreti sono ciò che rende la classificazione coerente.
[[slnc 350]]
La D è sbagliata. Sposta il confine invece di definirlo: il pattern ambiguo oscillerà fra i due livelli rimasti.
[[slnc 350]]
[[slnc 1400]]

## Domanda 6

Domanda 6, task statement 3.6.
Attenzione: le risposte corrette sono due.
[[slnc 700]]
La generazione automatica di test in CI propone per il 40% scenari già coperti dalla suite esistente, e molti test di basso valore. Quali DUE interventi migliorano la qualità?
[[slnc 700]]
Risposta A. Documentare nel CLAUDE.md di progetto gli standard di test, i criteri di valore e le fixture.
[[slnc 350]]
Risposta B. Riprendere ogni generazione con --resume dalla sessione della PR precedente, per riusarne il contesto.
[[slnc 350]]
Risposta C. Chiedere più test per esecuzione, così la suite copre tutti i casi e i duplicati si scartano dopo.
[[slnc 350]]
Risposta D. Fornire nel contesto i file di test esistenti, così Claude vede quali scenari sono già coperti.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
Le risposte corrette sono la D e la A.
[[slnc 350]]
La A è corretta. È il meccanismo con cui Claude Code, anche invocato dalla CI, riceve il contesto del progetto.
[[slnc 350]]
La B è sbagliata. Porta dentro contesto stantio di un'altra PR e non fornisce comunque la suite attuale.
[[slnc 350]]
La C è sbagliata. Aumenta la quantità, non la qualità: più duplicati e più test di basso valore.
[[slnc 350]]
La D è corretta. Se Claude vede cosa è già coperto, evita di proporre scenari duplicati.
[[slnc 350]]
[[slnc 1400]]

## Domanda 7

Domanda 7, task statement 4.6.
[[slnc 700]]
Misure sulla review automatica: su PR di 3-4 file, una passata unica con criteri espliciti trova in media gli stessi problemi del multi-pass (passate per file più integrazione), che però costa 4 volte di più. Su PR con più di 15 file la passata unica comincia a mancare problemi e a contraddirsi. Quale politica adotti?
[[slnc 700]]
Risposta A. Passata unica sotto una soglia di file, multi-pass sopra, con criteri espliciti in entrambi i casi.
[[slnc 350]]
Risposta B. Passata unica ripetuta tre volte su ogni PR, tenendo solo i problemi trovati in almeno due passate.
[[slnc 350]]
Risposta C. Passata unica su tutte le PR, con un modello dalla finestra di contesto più grande per quelle oltre 15 file.
[[slnc 350]]
Risposta D. Multi-pass su tutte le PR, così la qualità della review non dipende dalla dimensione della modifica.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. La diluizione dell'attenzione cresce con il numero di file: dove non c'è, il multi-pass paga il costo senza un beneficio proporzionato. È ciò che mostrano i numeri reali del task.
[[slnc 350]]
La B è sbagliata. Costa come il multi-pass e scarta i problemi trovati una volta sola, che spesso sono quelli reali.
[[slnc 350]]
La C è sbagliata. La finestra più grande non risolve la diluizione dell'attenzione: è lo spazio a crescere, non la qualità.
[[slnc 350]]
La D è sbagliata. Paga 4 volte il costo su tutte le PR piccole, dove il beneficio misurato è minimo.
[[slnc 350]]
[[slnc 1400]]

## Domanda 8

Domanda 8, task statement 3.6.
[[slnc 700]]
In locale, lo stesso comando claude -p della pipeline segnala anche questioni di stile e nomi di variabili; in CI no. Il CLAUDE.md di progetto dice di non segnalare lo stile. Qual è la causa più probabile, e come si riproduce il comportamento della CI in locale?
[[slnc 700]]
Risposta A. In CI il CLAUDE.md di progetto non viene letto, quindi i criteri differiscono; va passato con --append-system-prompt.
[[slnc 350]]
Risposta B. In locale si carica anche il ~/.claude/CLAUDE.md dello sviluppatore; la CI si riproduce con --setting-sources project.
[[slnc 350]]
Risposta C. In locale manca --output-format json, e in modalità testo il modello aggiunge osservazioni di stile; va aggiunto il flag.
[[slnc 350]]
Risposta D. La CI usa un modello diverso da quello predefinito in locale; basta allineare il flag --model nei due ambienti.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la B.
[[slnc 350]]
La A è sbagliata. È il contrario: in CI il CLAUDE.md di progetto è l'unica configurazione presente.
[[slnc 350]]
La B è corretta. In CI non c'è configurazione utente. review_pr.py usa --setting-sources project proprio perché il risultato non dipenda dalla home di chi lancia lo script.
[[slnc 350]]
La C è sbagliata. Il formato di output non cambia i criteri di review: risolve un altro problema.
[[slnc 350]]
La D è sbagliata. Possibile in astratto, ma non spiega il comportamento specifico (lo stile), che dipende dalle istruzioni caricate.
[[slnc 350]]
[[slnc 1400]]

## Domanda 9

Domanda 9, task statement 3.6.
[[slnc 700]]
Un job CI esegue claude "Review the diff in pr.diff and output findings". Non fallisce mai, ma va in timeout dopo 60 minuti a ogni esecuzione; il log contiene solo il banner di avvio. Qual è la correzione?
[[slnc 700]]
Risposta A. Ridirigere lo standard input da /dev/null, così la sessione non resta in attesa della tastiera.
[[slnc 350]]
Risposta B. Impostare nel job la variabile CLAUDE_HEADLESS=true, che disattiva l'interfaccia interattiva.
[[slnc 350]]
Risposta C. Lanciarlo con claude -p "...", la modalità non interattiva che stampa il risultato ed esce.
[[slnc 350]]
Risposta D. Portare il timeout a 120 minuti e aggiungere --max-turns 5 per limitare la durata della review.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Aggiramento, non la modalità documentata: il comportamento non è garantito e non dà output strutturato.
[[slnc 350]]
La B è sbagliata. Feature inesistente: non è un'opzione documentata di Claude Code.
[[slnc 350]]
La C è corretta. Senza -p Claude Code apre una sessione interattiva e resta in attesa di input.
[[slnc 350]]
La D è sbagliata. Risolve un altro problema: la sessione non sta lavorando, sta aspettando un input che non arriverà mai.
[[slnc 350]]
[[slnc 1400]]

Fine della parte 1 del quiz su ci code review.
