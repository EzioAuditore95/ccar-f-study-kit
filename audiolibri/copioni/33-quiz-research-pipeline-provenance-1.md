# Quiz: research_pipeline_provenance (1 di 3)

<!-- generato da build_quiz.py: non modificare a mano. anchor: task-research -->

Quiz audio sul task research pipeline provenance, parte 1 di 3: domande da 1 a 8.
[[slnc 700]]
Sistema di ricerca multi-agente: un coordinator delega a ricercatori in parallelo e a un sintetizzatore, e produce report con fonti citate; più la gestione delle sessioni. Gli ultimi due item nascono dalle esecuzioni reali di research.py e sessions.py.
[[slnc 700]]
Per ogni domanda ascolti le quattro risposte, poi c'è una pausa per scegliere. Se ti serve più tempo, metti in pausa il lettore.
[[slnc 1400]]

## Domanda 1

Domanda 1, task statement 1.3.
[[slnc 700]]
Il coordinator delega al subagente di sintesi con il prompt «sintetizza i risultati della ricerca». Il subagente restituisce un testo generico e senza fonti. Nei log si vede che non ha mai ricevuto i risultati raccolti dagli altri subagenti. Qual è l'intervento?
[[slnc 700]]
Risposta A. Passare esplicitamente i risultati (claim, fonti, estratti) nel prompt di delega al subagente.
[[slnc 350]]
Risposta B. Dare al subagente lo stesso system prompt del coordinator, così condivide istruzioni e obiettivi.
[[slnc 350]]
Risposta C. Alzare max_turns del subagente di sintesi, così ha il tempo di raccogliere ciò che gli serve.
[[slnc 350]]
Risposta D. Dare al subagente di sintesi i tool di ricerca, perché ritrovi da solo le informazioni.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. I subagenti non ereditano automaticamente il contesto del coordinator: ciò che serve loro va messo nel prompt.
[[slnc 350]]
La B è sbagliata. Il system prompt trasmette istruzioni, non i risultati raccolti durante la sessione.
[[slnc 350]]
La C è sbagliata. Più turni non gli danno dati che non ha mai ricevuto: risolve un altro problema.
[[slnc 350]]
La D è sbagliata. Rifà un lavoro già fatto, con un costo in più, e viola il principio del minimo privilegio.
[[slnc 350]]
[[slnc 1400]]

## Domanda 2

Domanda 2, task statement 1.3.
[[slnc 700]]
Il coordinator lancia quattro subagenti di ricerca indipendenti fra loro, ma emette una chiamata Task per turno: i quattro girano in sequenza, circa 90 secondi ciascuno. Come riduci la latenza?
[[slnc 700]]
Risposta A. Inviare i quattro subagenti con la Message Batches API, che li elabora insieme.
[[slnc 350]]
Risposta B. Far emettere al coordinator le quattro chiamate Task nella stessa risposta.
[[slnc 350]]
Risposta C. Unire i quattro subagenti in uno solo con tutti i tool, per evitare tre giri di delega.
[[slnc 350]]
Risposta D. Ridurre max_tokens dei subagenti, così ognuno chiude la sua ricerca in meno tempo.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la B.
[[slnc 350]]
La A è sbagliata. I batch non supportano il tool calling multi-turno e possono impiegare fino a 24 ore.
[[slnc 350]]
La B è corretta. Più chiamate Task nella stessa risposta sono il meccanismo per l'esecuzione parallela dei subagenti: la latenza scende da circa 6 minuti a quella del subagente più lento.
[[slnc 350]]
La C è sbagliata. Perde la specializzazione e concentra tutto il contesto in un unico agente: la latenza non migliora e la qualità peggiora.
[[slnc 350]]
La D è sbagliata. Accorcia le risposte, ma i quattro subagenti restano in sequenza.
[[slnc 350]]
[[slnc 1400]]

## Domanda 3

Domanda 3, task statement 1.7.
[[slnc 700]]
Ieri la sessione audit-pagamenti ha analizzato 30 file. Stamattina un collega ne ha modificati 3. Vuoi proseguire l'analisi. Come procedi?
[[slnc 700]]
Risposta A. Riprendere con --resume audit-pagamenti e indicare alla sessione i 3 file modificati.
[[slnc 350]]
Risposta B. Aprire una sessione nuova e rianalizzare da zero tutti i 30 file, per avere un contesto pulito.
[[slnc 350]]
Risposta C. Riprendere la sessione senza dire nulla: Claude rileggerà i file se ne avrà bisogno.
[[slnc 350]]
Risposta D. Creare un fork della sessione di ieri con fork_session e rianalizzare lì i file cambiati.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Il contesto è ancora valido per 27 file su 30: si riprende, e si segnalano le modifiche per una rianalisi mirata.
[[slnc 350]]
La B è sbagliata. Spreca il lavoro valido: ripartire da capo conviene quando la maggior parte del contesto è superata, non per 3 file su 30.
[[slnc 350]]
La C è sbagliata. La sessione crede di conoscere quei file e ragiona su risultati di tool ormai superati.
[[slnc 350]]
La D è sbagliata. Il fork serve a esplorare rami divergenti da una base comune, non ad aggiornare un'analisi su file modificati.
[[slnc 350]]
[[slnc 1400]]

## Domanda 4

Domanda 4, task statement 1.7.
[[slnc 700]]
Dopo 40 minuti di analisi di un codebase vuoi confrontare due strategie di test (mock contro container), senza rifare l'analisi e senza che il lavoro su una strategia influenzi l'altra. Come procedi?
[[slnc 700]]
Risposta A. Proseguire nella stessa sessione, prima con una strategia e poi con l'altra, confrontandole alla fine.
[[slnc 350]]
Risposta B. Aprire due sessioni nuove, ciascuna delle quali rifà da zero l'analisi del codebase.
[[slnc 350]]
Risposta C. Salvare un riassunto dell'analisi e incollarlo in due sessioni nuove, una per strategia.
[[slnc 350]]
Risposta D. Usare fork_session dalla sessione di analisi, con un ramo per ciascuna strategia.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. La seconda esplorazione eredita tutto il ragionamento della prima: il confronto non è indipendente.
[[slnc 350]]
La B è sbagliata. Funziona, ma paga due volte i 40 minuti di analisi.
[[slnc 350]]
La C è sbagliata. Funziona in parte, ma il riassunto perde dettagli dell'analisi che il fork conserva per intero.
[[slnc 350]]
La D è corretta. Il fork crea rami indipendenti a partire dalla stessa base di analisi: è il caso d'uso descritto dalla guida.
[[slnc 350]]
[[slnc 1400]]

## Domanda 5

Domanda 5, task statement 5.1.
[[slnc 700]]
Un agente di supporto è al 25° turno di conversazione. Il riassunto progressivo della storia ora dice: «il cliente ha avuto problemi con alcuni ordini e vuole un rimborso». Si sono persi l'importo di 347,20 € e la data di consegna promessa. Qual è l'intervento?
[[slnc 700]]
Risposta A. Tenere importi, date, ordini e stati in un blocco «case facts» persistente, fuori dal riassunto.
[[slnc 350]]
Risposta B. Chiedere al riassunto di essere «più dettagliato», con l'istruzione di conservare importi e date.
[[slnc 350]]
Risposta C. Usare un modello con una finestra di contesto più grande, così il riassunto serve più tardi.
[[slnc 350]]
Risposta D. Riassumere la storia meno spesso, ogni 15 turni invece che ogni 5, così i dettagli restano più a lungo.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. I fatti precisi non devono passare dal riassunto, che per natura comprime numeri e date in formule vaghe: il blocco va incluso in ogni prompt.
[[slnc 350]]
La B è sbagliata. Istruzione al posto di una garanzia: migliora la media, ma non garantisce che importi e date sopravvivano a ogni compressione.
[[slnc 350]]
La C è sbagliata. Non tocca la causa: il riassunto comprimerebbe i dati allo stesso modo.
[[slnc 350]]
La D è sbagliata. Rimanda il problema: al primo riassunto i numeri si perdono comunque.
[[slnc 350]]
[[slnc 1400]]

## Domanda 6

Domanda 6, task statement 5.1.
Attenzione: le risposte corrette sono due.
[[slnc 700]]
lookup_order restituisce più di 40 campi per ordine. Dopo sei ordini, il 70% del contesto è occupato da output di tool. Inoltre il report che aggrega i risultati di 12 subagenti omette spesso quelli presentati a metà. Quali DUE interventi?
[[slnc 700]]
Risposta A. Ordinare alfabeticamente i risultati dei subagenti e numerarli, per renderli più facili da ritrovare.
[[slnc 350]]
Risposta B. Ridurre l'output dei tool ai soli campi rilevanti, prima che si accumuli nel contesto.
[[slnc 350]]
Risposta C. Mettere una sintesi dei risultati chiave in testa all'input aggregato, con intestazioni per sezione.
[[slnc 350]]
Risposta D. Passare a un modello con una finestra di contesto più grande, così sei ordini e 12 risultati ci stanno.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
Le risposte corrette sono la B e la C.
[[slnc 350]]
La A è sbagliata. Cambia l'ordine ma lascia comunque dei risultati al centro.
[[slnc 350]]
La B è corretta. I campi irrilevanti consumano token senza aggiungere informazione utile.
[[slnc 350]]
La C è corretta. Contrasta l'effetto «lost in the middle»: l'inizio e la fine di un input lungo vengono elaborati in modo più affidabile del centro.
[[slnc 350]]
La D è sbagliata. Più spazio non cambia né lo spreco di token né l'attenzione minore al centro dell'input.
[[slnc 350]]
[[slnc 1400]]

## Domanda 7

Domanda 7, task statement 5.3.
[[slnc 700]]
Un subagente cerca il fatturato 2025 di un'azienda e ottiene zero risultati. Un altro subagente va in timeout. Entrambi restituiscono {"results": []}, e il coordinator scrive nel report «nessun dato disponibile». Qual è l'intervento?
[[slnc 700]]
Risposta A. Interrompere il flusso di ricerca al primo errore, per non pubblicare un report con dati mancanti.
[[slnc 350]]
Risposta B. Ritentare in automatico ogni ricerca che restituisce zero risultati, con backoff, prima di rispondere.
[[slnc 350]]
Risposta C. Distinguere il vuoto valido dal fallimento d'accesso, con tipo di errore, query e risultati parziali.
[[slnc 350]]
Risposta D. Istruire il coordinator a considerare sospetti i risultati vuoti e a segnalarli nel report come incerti.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Anti-pattern: un singolo guasto non deve fermare tutto quando gli altri risultati sono utilizzabili.
[[slnc 350]]
La B è sbagliata. Spreca tentativi sui vuoti validi, e resta indistinguibile dal caso di timeout.
[[slnc 350]]
La C è corretta. Sono due situazioni diverse: la prima è una risposta, la seconda richiede una decisione di recupero. Il coordinator deve poterle distinguere.
[[slnc 350]]
La D è sbagliata. Il coordinator non ha il segnale per distinguere: l'istruzione non può funzionare.
[[slnc 350]]
[[slnc 1400]]

## Domanda 8

Domanda 8, task statement 5.6.
[[slnc 700]]
Due fonti autorevoli riportano la quota di mercato di un'azienda: 23% in un report e 31% in un altro. Il report finale le presenta come «dati contraddittori». Scopri poi che il primo report è del 2024 e il secondo del 2026. Qual è l'intervento?
[[slnc 700]]
Risposta A. Tenere il valore più recente e scartare l'altro, perché un dato del 2026 supera quello raccolto nel 2024.
[[slnc 350]]
Risposta B. Riportare la media dei due valori, indicando entrambe le fonti come base della stima.
[[slnc 350]]
Risposta C. Chiedere al subagente di sintesi di «risolvere le contraddizioni» prima di scrivere il report.
[[slnc 350]]
Risposta D. Chiedere ai subagenti la data di pubblicazione o di raccolta del dato in ogni mapping claim → fonte.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Scelta arbitraria che perde la provenienza, e non funziona quando i valori sono davvero in conflitto.
[[slnc 350]]
La B è sbagliata. Produce un numero che nessuna fonte ha mai riportato.
[[slnc 350]]
La C è sbagliata. Istruzione vaga: senza le date non ha le informazioni per farlo.
[[slnc 350]]
La D è corretta. Senza date, una differenza temporale viene letta come una contraddizione. Con le date, il report può mostrare l'evoluzione.
[[slnc 350]]
[[slnc 1400]]

Fine della parte 1 del quiz su research pipeline provenance.
