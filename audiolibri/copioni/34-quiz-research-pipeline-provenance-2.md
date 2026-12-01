# Quiz: research_pipeline_provenance (2 di 3)

<!-- generato da build_quiz.py: non modificare a mano. anchor: task-research -->

Quiz audio sul task research pipeline provenance, parte 2 di 3: domande da 9 a 16.
[[slnc 700]]

[[slnc 700]]

[[slnc 1400]]

## Domanda 9

Domanda 9, task statement 1.3.
[[slnc 700]]
Configuri il coordinator con l'Agent SDK: agents con due AgentDefinition (ricercatore e sintetizzatore) e allowed_tools=["Read", "Grep"] per limitarlo alla lettura. In 10 esecuzioni su 10 il coordinator risponde che non ha un modo per delegare e fa la ricerca da solo. Qual è la causa?
[[slnc 700]]
Risposta A. Manca Task (oggi Agent) in allowed_tools: senza il tool di spawning il coordinator non lancia subagenti.
[[slnc 350]]
Risposta B. Il coordinator gira su un modello troppo piccolo per pianificare la delega: serve un modello più capace.
[[slnc 350]]
Risposta C. I subagenti vanno definiti in .claude/agents/*.md: le AgentDefinition passate in codice non vengono lette.
[[slnc 350]]
Risposta D. Il system prompt del coordinator non spiega quando delegare, e il modello sceglie di fare la ricerca da solo.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. La guida è esplicita (1.3-K1): l'allowedTools del coordinator deve includere Task perché possa invocare i subagenti. Nelle versioni recenti dell'SDK il tool si chiama Agent, e costruendo il task è emerso anche che non va tolto dall'elenco tools della sessione; all'esame la risposta attesa è Task in allowedTools.
[[slnc 350]]
La B è sbagliata. Il problema non è il ragionamento ma lo strumento mancante: un modello più grande, senza Task fra i tool consentiti, non può delegare comunque.
[[slnc 350]]
La C è sbagliata. Le AgentDefinition programmatiche funzionano (coordinator_agent_basic/ le usa): risolve un altro problema.
[[slnc 350]]
La D è sbagliata. Il modello ha detto che non ha un modo per delegare: non è una scelta, manca lo strumento. Prompt al posto di una causa di configurazione.
[[slnc 350]]
[[slnc 1400]]

## Domanda 10

Domanda 10, task statement 1.7.
[[slnc 700]]
Per non portarti dietro risultati di tool superati, invece di riprendere la vecchia sessione ne apri una nuova e le passi un riassunto in prosa dell'analisi precedente. Il report finale afferma che le pompe di calore coprono «il 13% del riscaldamento degli edifici a livello globale», mentre la fonte parlava dell'Europa. Qual è la causa più probabile e il rimedio?
[[slnc 700]]
Risposta A. Il riassunto ha perso il perimetro del dato: i fatti vanno passati strutturati, con valore, perimetro, data e fonte.
[[slnc 350]]
Risposta B. Aggiungere al prompt della nuova sessione «non generalizzare i dati oltre ciò che dice la fonte».
[[slnc 350]]
Risposta C. Il modello ha allucinato il perimetro: serve un modello più grande per la sessione di sintesi.
[[slnc 350]]
Risposta D. Bisognava riprendere la vecchia sessione con --resume, che conserva il dato con il suo perimetro originale.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Successo davvero in sessions.py: il riassunto scritto a mano ometteva «in Europa», e il modello ha riempito il vuoto. Ripartire con una sessione nuova è la scelta giusta quando i risultati dei tool sono superati (1.7), ma conviene solo se il riassunto è strutturato e conserva i fatti per intero.
[[slnc 350]]
La B è sbagliata. Istruzione vaga: senza il perimetro nel riassunto, il modello non sa da cosa non generalizzare.
[[slnc 350]]
La C è sbagliata. Il modello ha fatto un'inferenza plausibile su un dato a cui mancava il perimetro: il difetto è nell'input.
[[slnc 350]]
La D è sbagliata. La ripresa conviene quando il contesto precedente è per lo più valido; qui si voleva evitare proprio i risultati superati. Il problema è il contenuto del riassunto, non la scelta di ripartire.
[[slnc 350]]
[[slnc 1400]]

## Domanda 11

Domanda 11, task statement 5.6.
[[slnc 700]]
Il ricercatore sulle vendite trova due valori per lo stesso anno (−21% su 21 paesi, −17% su 14 mercati). Tiene il più recente e scarta l'altro, e il report finale dà −17% come dato certo. In un audit, 4 report su 10 hanno lo stesso problema. Qual è l'intervento?
[[slnc 700]]
Risposta A. Far scegliere al sintetizzatore la fonte più autorevole fra le due, sulla base del metodo dichiarato.
[[slnc 350]]
Risposta B. Aggiungere al prompt del ricercatore «fai attenzione ai conflitti fra fonti e scegli il dato più solido».
[[slnc 350]]
Risposta C. Aggiungere un quinto subagente di fact-checking che confronta le fonti e stabilisce il valore corretto.
[[slnc 350]]
Risposta D. Il ricercatore riporta entrambi i valori come conflitto annotato (fonte, periodo, metodo); decide il coordinator.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Sposta la scelta arbitraria più a valle, dove il contesto di metodo è ancora meno visibile: il lettore non saprà mai che esisteva un altro valore.
[[slnc 350]]
La B è sbagliata. Un'istruzione vaga, che per giunta chiede di scegliere: il ricercatore continuerà a scartare un valore invece di annotare il conflitto.
[[slnc 350]]
La C è sbagliata. Sovra-ingegnerizzazione: aggiunge un passaggio e una chiamata, e il risultato è ancora la scelta di un valore invece della sua annotazione.
[[slnc 350]]
La D è corretta. Chi analizza i documenti non riconcilia: annota valore, periodo, fonte, data e metodo. La decisione (conflitto o evoluzione nel tempo) spetta al coordinator, che vede tutti i risultati, prima della sintesi (5.6-S3).
[[slnc 350]]
[[slnc 1400]]

## Domanda 12

Domanda 12, task statement 5.6.
[[slnc 700]]
Il report di sintesi è un unico elenco puntato in prosa, anche per i confronti numerici. In un test con 10 revisori, 3 attribuiscono la stima del −21% alla fonte sbagliata e nessuno riesce a confrontare a colpo d'occhio periodo e metodo dei valori. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Produrre l'intero report in JSON, così è uniforme, validabile e leggibile anche da una macchina.
[[slnc 350]]
Risposta B. Mettere in grassetto tutti i numeri del report e citare la fonte fra parentesi subito dopo ciascuno.
[[slnc 350]]
Risposta C. Usare il formato adatto a ogni contenuto: tabelle per i valori a confronto, prosa per la narrazione, elenchi per i buchi.
[[slnc 350]]
Risposta D. Accorciare il report a cinque punti chiave, ciascuno con un solo valore e la sua fonte principale.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Risolve un altro problema: il lettore è una persona, e un formato unico, anche se strutturato, non distingue narrazione e confronti.
[[slnc 350]]
La B è sbagliata. Rende i numeri visibili e vicini alla fonte, ma non allinea periodo e metodo: il confronto a colpo d'occhio resta difficile.
[[slnc 350]]
La C è corretta. Un formato unico nasconde proprio ciò che va confrontato (5.6-S5). La tabella (valore, periodo, fonte, data, metodo) tiene ogni valore sulla stessa riga della sua fonte.
[[slnc 350]]
La D è sbagliata. Toglie dettaglio e, tenendo un solo valore per punto, nasconde proprio i confronti fra fonti diverse.
[[slnc 350]]
[[slnc 1400]]

## Domanda 13

Domanda 13, task statement 5.3.
Attenzione: le risposte corrette sono due.
[[slnc 700]]
Un report su 4 sottotemi viene pubblicato con un tono uniformemente sicuro. Il ricercatore sugli incentivi era andato in timeout con un solo risultato parziale, e il 60% dei lettori pensa che la copertura degli incentivi sia completa. Quali DUE interventi risolvono il problema?
[[slnc 700]]
Risposta A. Bloccare la pubblicazione finché tutte e quattro le ricerche non hanno successo, ritentando quelle fallite.
[[slnc 350]]
Risposta B. Il ricercatore propaga al coordinator il fallimento con tipo di errore, query tentate e risultati parziali.
[[slnc 350]]
Risposta C. Il report ha una sezione di copertura che indica le aree ben supportate e quelle con buchi.
[[slnc 350]]
Risposta D. Omettere dal report il sottotema degli incentivi, così non si pubblicano dati incompleti come se fossero solidi.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
Le risposte corrette sono la B e la C.
[[slnc 350]]
La A è sbagliata. Un singolo guasto ferma l'intero flusso: è l'anti-pattern opposto, e i tre sottotemi completi andrebbero persi.
[[slnc 350]]
La B è corretta. Senza contesto strutturato il coordinator, e poi la sintesi, non sanno cosa manca (5.3-S1).
[[slnc 350]]
La C è corretta. Le annotazioni di copertura dicono al lettore quanto fidarsi di ciascuna parte (5.3-S4).
[[slnc 350]]
La D è sbagliata. Sopprime il segnale: il lettore non saprà nemmeno che il tema era stato chiesto.
[[slnc 350]]
[[slnc 1400]]

## Domanda 14

Domanda 14, task statement 5.6.
[[slnc 700]]
Due stakeholder hanno citato in una riunione il calo delle vendite del 21% come dato certo. Il report lo riportava, ma nella stessa sezione dei risultati solidi, senza dire che un'altra fonte, su 14 mercati invece di 21, indicava il 17%. Qual è la correzione?
[[slnc 700]]
Risposta A. Separare i risultati consolidati da quelli contestati, conservando per questi fonti e nota di metodo.
[[slnc 350]]
Risposta B. Aggiungere una nota a piè di pagina con l'altro valore e la differenza di copertura fra le due fonti citate.
[[slnc 350]]
Risposta C. Tenere solo il valore della fonte con la copertura più ampia, 21 mercati contro 14, e citarla.
[[slnc 350]]
Risposta D. Riportare la media dei due valori (19%) come stima unica, citando entrambe le fonti in nota.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Chi legge deve vedere subito che cosa è consolidato e che cosa no, e perché i valori differiscono: per i contestati si conservano fonti, caratterizzazione originale e nota di metodo (5.6-S2).
[[slnc 350]]
La B è sbagliata. Il conflitto resta mescolato ai risultati solidi: una nota non cambia come il dato viene letto in riunione.
[[slnc 350]]
La C è sbagliata. Scelta arbitraria: la differenza di copertura è un'informazione, non un motivo per scartare l'altra fonte.
[[slnc 350]]
La D è sbagliata. Inventa un valore che nessuna fonte riporta e cancella la differenza di metodo che spiega il conflitto.
[[slnc 350]]
[[slnc 1400]]

## Domanda 15

Domanda 15, task statement 5.4.
[[slnc 700]]
Un'analisi con 6 subagenti dura circa 40 minuti. Due volte a settimana il processo cade fra il 25° e il 35° minuto, e ogni volta si riparte da zero: il 70% della spesa settimanale va in lavoro rifatto. Qual è l'intervento?
[[slnc 700]]
Risposta A. Riprendere la sessione del coordinator con --resume, che conserva la storia fino al momento del crash.
[[slnc 350]]
Risposta B. Ritentare l'intera analisi in automatico con backoff, e allungare i timeout dei subagenti più lenti.
[[slnc 350]]
Risposta C. Far salvare al coordinator un riassunto testuale dei risultati ogni 10 minuti, da ricaricare alla ripartenza.
[[slnc 350]]
Risposta D. Stato per subagente salvato su file appena finisce, più un manifest: alla ripartenza si delega solo ciò che manca.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Riprende una conversazione, non lo stato di sei subagenti: la storia può fermarsi a metà di una delega, e i risultati dei subagenti in background non sono lì.
[[slnc 350]]
La B è sbagliata. Ogni tentativo rifà tutto da capo: è il costo che si vuole eliminare. Timeout più lunghi non evitano le cadute del processo.
[[slnc 350]]
La C è sbagliata. Il riassunto perde i dettagli e i metadati (fonti, date), e non dice in modo verificabile quali subagenti hanno finito.
[[slnc 350]]
La D è corretta. Stato strutturato per agente più manifest (5.4-K4, 5.4-S4): alla ripartenza il coordinator carica il manifest, riceve i risultati salvati nel prompt e delega solo il resto. Dopo il crash si perde solo il lavoro in corso.
[[slnc 350]]
[[slnc 1400]]

## Domanda 16

Domanda 16, task statement 5.4.
Attenzione: le risposte corrette sono due.
[[slnc 700]]
Dopo l'introduzione di stato per agente e manifest, un audit trova due difetti: in 3 ripartenze su 20 il coordinator ha comunque ridelegato un sottotema già salvato, e una volta il manifest era un JSON troncato perché il crash era avvenuto durante la scrittura. Quali DUE interventi li risolvono?
[[slnc 700]]
Risposta A. Un controllo nel codice prima della delega che, per un sottotema già nel manifest, restituisce il risultato salvato.
[[slnc 350]]
Risposta B. Ripetere nel prompt del coordinator, in maiuscolo e con un esempio, di non ridelegare i sottotemi già completati.
[[slnc 350]]
Risposta C. Scrivere il manifest in un file temporaneo e poi rinominarlo, così la lettura non vede mai una versione a metà.
[[slnc 350]]
Risposta D. Salvare lo stato solo alla fine, quando tutti i subagenti hanno finito, così il manifest non è mai parziale.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
Le risposte corrette sono la A e la C.
[[slnc 350]]
La A è corretta. Può essere un hook sul tool di delega o l'esecutore delle deleghe. L'istruzione nel prompt ha un tasso di errore non nullo; un controllo nel codice lo porta a zero.
[[slnc 350]]
La B è sbagliata. È già nel prompt: renderlo più insistente non trasforma una richiesta in una garanzia.
[[slnc 350]]
La C è corretta. La rinomina è atomica: un crash durante la scrittura lascia intatto il manifest precedente.
[[slnc 350]]
La D è sbagliata. Annulla il recovery: se il processo cade prima della fine, non c'è niente da cui ripartire.
[[slnc 350]]
[[slnc 1400]]

Fine della parte 2 del quiz su research pipeline provenance.
