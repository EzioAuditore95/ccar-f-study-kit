# Quiz: research_pipeline_provenance (3 di 3)

<!-- generato da build_quiz.py: non modificare a mano. anchor: task-research -->

Quiz audio sul task research pipeline provenance, parte 3 di 3: domande da 17 a 23.
[[slnc 700]]

[[slnc 700]]

[[slnc 1400]]

## Domanda 17

Domanda 17, task statement 1.2.
[[slnc 700]]
In una pipeline di ricerca multi-agente il report finale contiene un campo coverage_gaps non vuoto nel 34% dei casi (es. "nessun dato su: musica, editoria"). Oggi gli utenti rilanciano a mano con una richiesta più specifica. Quale modifica chiude il problema nel sistema?
[[slnc 700]]
Risposta A. Dare al sintetizzatore il tool di ricerca web, così colma da solo i buchi prima di consegnare il report.
[[slnc 350]]
Risposta B. Dopo la sintesi, se coverage_gaps non è vuoto, ri-delegare solo i buchi e ri-sintetizzare, con un limite di giri.
[[slnc 350]]
Risposta C. Istruire il sintetizzatore a non lasciare buchi, completandoli con le proprie conoscenze generali.
[[slnc 350]]
Risposta D. Raddoppiare fin dall'inizio il numero di ricercatori, sugli stessi sottotemi fissi, per avere più fonti.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la B.
[[slnc 350]]
La A è sbagliata. Tool fuori specializzazione: il sintetizzatore diventa un ricercatore e il coordinator perde il controllo di cosa viene cercato.
[[slnc 350]]
La B è corretta. È il loop di raffinamento nel coordinator: valutare la sintesi, ri-delegare in modo mirato, ri-sintetizzare su tutti i risultati. Il limite di giri garantisce che finisca, e i buchi residui vanno dichiarati.
[[slnc 350]]
La C è sbagliata. Sopprime il segnale: affermazioni senza fonte al posto di un buco dichiarato, contro la provenienza.
[[slnc 350]]
La D è sbagliata. Sovra-ingegnerizzazione non mirata: più ricercatori sulla stessa decomposizione non coprono i temi che mancano.
[[slnc 350]]
[[slnc 1400]]

## Domanda 18

Domanda 18, task statement 1.2.
[[slnc 700]]
Richiesta: "impatto delle energie rinnovabili sull'occupazione in Europa". Dal log, il coordinator ha delegato tre sottotemi: "posti di lavoro nel fotovoltaico", "installatori fotovoltaici", "produzione di pannelli". Ogni ricercatore ha restituito 6-8 fonti valide e il report è accurato, ma non cita eolico, idroelettrico né reti di trasmissione. Qual è la causa più probabile?
[[slnc 700]]
Risposta A. La decomposizione del coordinator è troppo stretta: i sottotemi coprono solo una parte del tema.
[[slnc 350]]
Risposta B. Il contesto del sintetizzatore era troppo pieno e i risultati in mezzo all'input sono stati persi.
[[slnc 350]]
Risposta C. I ricercatori avevano un max_turns troppo basso e si sono fermati prima di allargare la ricerca.
[[slnc 350]]
Risposta D. Il sintetizzatore ha scartato i risultati su eolico e idroelettrico perché meno coerenti col resto.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. I subagenti hanno fatto bene il loro lavoro; i settori mancanti non sono mai stati assegnati (sample question 7).
[[slnc 350]]
La B è sbagliata. Nessun indizio nello stem: lost-in-the-middle presuppone risultati arrivati e poi trascurati.
[[slnc 350]]
La C è sbagliata. Ogni ricercatore ha completato il proprio sottotema con 6-8 fonti: il limite non spiega i temi mai assegnati.
[[slnc 350]]
La D è sbagliata. Risolve un altro problema: il log mostra che nessun ricercatore li ha cercati, quindi non c'era niente da scartare.
[[slnc 350]]
[[slnc 1400]]

## Domanda 19

Domanda 19, task statement 2.2.
Attenzione: le risposte corrette sono due.
[[slnc 700]]
Il subagente che interroga un archivio di studi va in timeout nell'11% delle chiamate; nel 90% di questi casi un secondo tentativo riesce. Oggi ogni timeout risale al coordinator, che ridelega l'intero sottotema: in media 2,3 deleghe in più per report e 95 secondi di latenza aggiunta. Quali DUE interventi applicano il recupero corretto? (Scegline due.)
[[slnc 700]]
Risposta A. Se il retry locale fallisce, restituire al coordinator tipo di errore, query tentate e risultati parziali già raccolti.
[[slnc 350]]
Risposta B. Nel coordinator, ridelegare l'intero sottotema con backoff esponenziale fino a tre volte, così da assorbire i timeout senza modificare i subagenti.
[[slnc 350]]
Risposta C. Nel subagente, quando un timeout persiste, restituire status: success con i soli risultati raccolti, così il coordinator non ridelega il sottotema.
[[slnc 350]]
Risposta D. Nel subagente, ritentare localmente i timeout transitori prima di riferire qualunque errore al coordinator.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
Le risposte corrette sono la D e la A.
[[slnc 350]]
La A è corretta. Si propaga solo ciò che non si risolve localmente, con il contesto che serve al coordinator per decidere: proseguire con i dati parziali, cambiare fonte o dichiarare il buco.
[[slnc 350]]
La B è sbagliata. È il comportamento attuale reso più costoso: ripete anche il lavoro già riuscito e somma latenza. Il recupero di un errore transitorio spetta al subagente, non al coordinator.
[[slnc 350]]
La C è sbagliata. Sopprime il segnale: il coordinator crede che la copertura sia completa, e il report non dichiara il buco. Si evita la ridelega nascondendo l'errore, invece di gestirlo.
[[slnc 350]]
La D è corretta. Un errore transitorio che si risolve nel 90% dei casi con un secondo tentativo va gestito dove si verifica: il coordinator non deve nemmeno saperlo (2.2-S3).
[[slnc 350]]
[[slnc 1400]]

## Domanda 20

Domanda 20, task statement 1.7.
[[slnc 700]]
Due settimane fa la sessione analisi-pricing ha analizzato 60 file del servizio prezzi. Nel frattempo un refactoring ha riscritto 41 di quei file e rinominato metà delle funzioni. Riprendendo con --resume analisi-pricing, nel 30% delle risposte Claude cita funzioni che non esistono più. Come conviene procedere?
[[slnc 700]]
Risposta A. Creare con fork_session un ramo della sessione di due settimane fa e svolgere lì la nuova analisi, lasciando intatto l'originale.
[[slnc 350]]
Risposta B. Riprendere la sessione e lanciare subito /compact, così i risultati dei tool vecchi vengono compressi e smettono di influenzare le risposte.
[[slnc 350]]
Risposta C. Continuare con --resume analisi-pricing e comunicare alla sessione l'elenco dei 41 file modificati, chiedendone una rianalisi mirata.
[[slnc 350]]
Risposta D. Aprire una sessione nuova e iniettarle un riassunto strutturato delle conclusioni ancora valide, facendole rileggere i file cambiati.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Il fork eredita la stessa storia superata: serve a esplorare approcci divergenti da una base valida, non ad aggiornare una base che non lo è più.
[[slnc 350]]
La B è sbagliata. La compattazione riassume la storia, ma i contenuti superati finiscono nel riassunto come se fossero fatti. Il problema non è lo spazio, è la validità dei dati.
[[slnc 350]]
La C è sbagliata. È la mossa giusta quando i file cambiati sono pochi (3 su 30). Con 41 file su 60 la storia resta dominata da risultati di tool superati, che continuano a pesare sulle risposte.
[[slnc 350]]
La D è corretta. Quando la maggior parte dei risultati dei tool è superata, una sessione nuova con un riassunto delle conclusioni valide è più affidabile che riprendere una storia piena di dati vecchi (1.7-K4, 1.7-S3).
[[slnc 350]]
[[slnc 1400]]

## Domanda 21

Domanda 21, task statement 1.7.
[[slnc 700]]
Una sessione ha raccolto e confrontato in 35 minuti 48 fonti sul calo delle vendite di pompe di calore. Il team vuole sviluppare due ipotesi esplicative alternative (fine degli incentivi contro prezzo dell'energia) e confrontare i due report finali. Le conclusioni di una ipotesi non devono influenzare l'altra. Qual è l'approccio migliore?
[[slnc 700]]
Risposta A. Dalla sessione di analisi lanciare due subagenti, uno per ipotesi, che ereditano automaticamente tutto il contesto delle fonti già raccolte.
[[slnc 350]]
Risposta B. Chiedere nella stessa sessione di sviluppare prima un'ipotesi e poi l'altra, indicando di non tenere conto della prima mentre scrive la seconda.
[[slnc 350]]
Risposta C. Creare dalla sessione di analisi due rami con fork_session, uno per ipotesi, e sviluppare e confrontare i report nei due rami.
[[slnc 350]]
Risposta D. Riprendere due volte la stessa sessione con --resume, una per ipotesi, così entrambe le ipotesi partono dalle 48 fonti già analizzate.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. I subagenti non ereditano il contesto del padre: ricevono solo ciò che è scritto nel loro prompt. Senza passare le fonti esplicitamente, ripartirebbero quasi da zero.
[[slnc 350]]
La B è sbagliata. Un'istruzione non cancella il contesto: la seconda ipotesi viene scritta con la prima già nella storia, ed è proprio l'influenza da evitare.
[[slnc 350]]
La C è corretta. Il fork crea rami indipendenti dalla stessa base: entrambi vedono le 48 fonti già analizzate, e ciò che accade in un ramo non entra nell'altro (1.7-K2, 1.7-S2).
[[slnc 350]]
La D è sbagliata. Senza fork, le due riprese proseguono la stessa sessione: la seconda ipotesi vede anche il lavoro fatto sulla prima, e il confronto non è indipendente.
[[slnc 350]]
[[slnc 1400]]

## Domanda 22

Domanda 22, task statement 1.3.
[[slnc 700]]
Il coordinator delega al ricercatore con questo prompt: «1) cerca 'heat pump sales Europe 2025'; 2) apri i primi tre risultati; 3) estrai le cifre; 4) restituisci un elenco». Nel 35% delle esecuzioni i primi tre risultati sono dietro paywall: il ricercatore restituisce tre estrazioni vuote e si ferma, senza provare altre fonti. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Aggiungere alla procedura un passo 2b: «se un risultato è dietro paywall, apri il quarto, il quinto e il sesto», così da coprire il caso osservato nei log.
[[slnc 350]]
Risposta B. Riscrivere la delega indicando l'obiettivo della ricerca e i criteri di qualità attesi, senza fissare la sequenza dei passi.
[[slnc 350]]
Risposta C. Far eseguire la ricerca al coordinator stesso, che vede il quadro completo e può decidere quali fonti aprire, e delegare solo l'estrazione.
[[slnc 350]]
Risposta D. Dare al ricercatore un tool di fetch con le credenziali degli abbonamenti aziendali, per leggere anche i contenuti dietro paywall.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la B.
[[slnc 350]]
La A è sbagliata. Toppa procedurale: copre questo caso e non il prossimo (fonti obsolete, cifre in PDF, risultati fuori tema). Si continua a prescrivere il come invece di dire cosa serve.
[[slnc 350]]
La B è corretta. Un prompt procedurale toglie al subagente la capacità di adattarsi: esegue i passi anche quando non portano a nulla. Con obiettivo (es. andamento delle vendite 2025 per paese) e criteri (almeno due fonti indipendenti per cifra, con data e URL, buchi dichiarati) il ricercatore sceglie da sé come arrivarci (1.3-S4).
[[slnc 350]]
La C è sbagliata. Sposta lavoro nel coordinator e ne riempie il contesto, perdendo il beneficio della delega. Il limite non è chi cerca, ma come è scritta la delega.
[[slnc 350]]
La D è sbagliata. Risolve un altro problema: il paywall è solo il primo ostacolo emerso. Il ricercatore resta vincolato a tre risultati di una query fissa e si fermerà al prossimo imprevisto.
[[slnc 350]]
[[slnc 1400]]

## Domanda 23

Domanda 23, task statement 1.2.
[[slnc 700]]
Una pipeline di ricerca sul «costo totale di possesso delle auto elettriche in Italia» delega a tre ricercatori i sottotemi «costi d'acquisto», «prezzi e incentivi» e «spese di gestione». Nei log, il 46% delle fonti citate compare in almeno due rapporti su tre, ogni report costa 2,6 volte i token di un lavoro senza sovrapposizioni e il sintetizzatore passa il 30% del tempo a deduplicare. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Nel coordinator, definire sottotemi disgiunti e scrivere in ogni delega che cosa non coprire perché spetta a un altro agente.
[[slnc 350]]
Risposta B. Far condividere ai tre ricercatori un file delle fonti già lette, così ognuno salta durante la ricerca quelle trovate dagli altri.
[[slnc 350]]
Risposta C. Aggiungere in codice un passo di deduplica prima del sintetizzatore, che scarta le fonti già presenti in un altro rapporto.
[[slnc 350]]
Risposta D. Chiedere nel prompt di ogni ricercatore di evitare le fonti più citate e preferire quelle meno note, per diversificare i risultati.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. La sovrapposizione nasce dalla decomposizione: «costi d'acquisto» e «prezzi e incentivi» sono quasi lo stesso tema. La partizione si decide nel coordinator, con confini espliciti in ogni delega (1.2-S2). Così il lavoro doppio non viene fatto, invece di essere scartato dopo.
[[slnc 350]]
La B è sbagliata. Sbagliata: sovra-ingegnerizzazione. Crea comunicazione diretta fra subagenti, fuori dal coordinator, con problemi di concorrenza e un risultato che dipende dall'ordine di arrivo. I confini dei sottotemi restano ambigui.
[[slnc 350]]
La C è sbagliata. Sbagliata: risolve un altro problema. Toglie il lavoro al sintetizzatore, ma i ricercatori continuano a cercare le stesse cose e i token spesi 2,6 volte restano. Cura il sintomo a valle, non la causa nella decomposizione.
[[slnc 350]]
La D è sbagliata. Sbagliata: prompt al posto di una garanzia, e per giunta dannoso. Abbassa la qualità delle fonti senza definire chi copre cosa: due agenti con lo stesso tema continueranno a sovrapporsi, solo su fonti peggiori.
[[slnc 350]]
[[slnc 1400]]

Fine della parte 3 del quiz su research pipeline provenance.
