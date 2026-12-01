# Quiz: structured_extraction_pipeline (1 di 2)

<!-- generato da build_quiz.py: non modificare a mano. anchor: task-extraction -->

Quiz audio sul task structured extraction pipeline, parte 1 di 2: domande da 1 a 9.
[[slnc 700]]
Pipeline di estrazione dati da documenti non strutturati (fatture, contratti, ricevute, note di credito) validata con schemi JSON e Pydantic, elaborata anche in batch, con revisione umana sui casi incerti. Gli ultimi due item nascono dalle esecuzioni reali di extract.py con e senza few-shot.
[[slnc 700]]
Per ogni domanda ascolti le quattro risposte, poi c'è una pausa per scegliere. Se ti serve più tempo, metti in pausa il lettore.
[[slnc 1400]]

## Domanda 1

Domanda 1, task statement 4.3.
[[slnc 700]]
Lo schema di estrazione dei contratti ha un campo obbligatorio renewal_date. Il 15% dei contratti non ha clausola di rinnovo, e una revisione scopre che in quei casi il modello inventa una data plausibile. Qual è l'intervento?
[[slnc 700]]
Risposta A. Aggiungere al prompt «se la clausola di rinnovo manca, non inventare la data», con un esempio few-shot.
[[slnc 350]]
Risposta B. Quando la data manca, rilanciare l'estrazione includendo nel retry l'errore di validazione.
[[slnc 350]]
Risposta C. Rendere il campo nullable, così il modello può restituire null quando la clausola non c'è.
[[slnc 350]]
Risposta D. Aggiungere una validazione a valle che scarta le date di rinnovo nel passato o precedenti alla firma.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. L'istruzione contraddice lo schema, che continua a richiedere un valore: anche con l'esempio, il modello resta costretto a sceglierne uno.
[[slnc 350]]
La B è sbagliata. Il retry non può far comparire un'informazione assente dal documento.
[[slnc 350]]
La C è corretta. Un campo obbligatorio e non nullable costringe il modello a produrre un valore anche quando non esiste: è lo schema a chiedere l'invenzione.
[[slnc 350]]
La D è sbagliata. Risolve un altro problema: le date inventate possono essere benissimo plausibili e nel futuro, e la validazione le lascia passare.
[[slnc 350]]
[[slnc 1400]]

## Domanda 2

Domanda 2, task statement 4.3.
[[slnc 700]]
Il campo document_type è un enum [invoice, receipt, contract]. Il 6% dei documenti sono note di credito, che vengono classificate a forza come invoice e alterano i totali a valle. Qual è l'intervento?
[[slnc 700]]
Risposta A. Sostituire l'enum con una stringa libera, così il modello descrive il tipo senza forzature.
[[slnc 350]]
Risposta B. Aggiungere esempi few-shot che estraggono le note di credito come fatture con importo negativo.
[[slnc 350]]
Risposta C. Aggiungere other all'enum, più un campo stringa di dettaglio per descrivere il tipo.
[[slnc 350]]
Risposta D. Estendere l'enum a una ventina di valori, per coprire ogni tipo di documento possibile.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Elimina la forzatura ma anche la validazione: il codice a valle riceverebbe varianti infinite dello stesso tipo.
[[slnc 350]]
La B è sbagliata. Codifica l'errore invece di correggerlo: la nota di credito resta classificata come fattura.
[[slnc 350]]
La C è corretta. È il pattern «other + detail»: il modello ha un'uscita onesta per i casi non previsti, e il codice a valle può gestirli.
[[slnc 350]]
La D è sbagliata. Sovra-ingegnerizzazione che non si chiude mai: il prossimo tipo imprevisto finirà di nuovo in una categoria sbagliata.
[[slnc 350]]
[[slnc 1400]]

## Domanda 3

Domanda 3, task statement 4.4.
Attenzione: le risposte corrette sono due.
[[slnc 700]]
In un mese la validazione Pydantic ha segnalato 800 estrazioni non valide. Quali DUE tipi di errore si risolvono con un retry che include il documento, l'estrazione fallita e l'errore specifico?
[[slnc 700]]
Risposta A. Partita IVA del fornitore che compare solo in un allegato non fornito.
[[slnc 350]]
Risposta B. Totale che non corrisponde alla somma delle righe perché il documento originale contiene già l'errore.
[[slnc 350]]
Risposta C. Righe della fattura inserite nel campo notes invece che in line_items.
[[slnc 350]]
Risposta D. Date scritte come «12 marzo 2026» dove lo schema richiede ISO 8601.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
Le risposte corrette sono la D e la C.
[[slnc 350]]
La A è sbagliata. Il dato non è nel documento: nessun retry lo farà comparire.
[[slnc 350]]
La B è sbagliata. L'incoerenza è nella fonte: va segnalata (ad esempio con un flag conflict_detected), non corretta ritentando.
[[slnc 350]]
La C è corretta. È un errore strutturale di collocazione dei campi, correggibile con un feedback preciso.
[[slnc 350]]
La D è corretta. È un errore di formato: con l'errore specifico il modello sa esattamente cosa correggere.
[[slnc 350]]
[[slnc 1400]]

## Domanda 4

Domanda 4, task statement 4.5.
[[slnc 700]]
I documenti arrivano in continuo e vanno elaborati con la Message Batches API, che può impiegare fino a 24 ore. Lo SLA chiede risultati entro 30 ore dall'arrivo di ogni documento. Con che frequenza invii i batch?
[[slnc 700]]
Risposta A. Un batch almeno ogni 4 ore, per restare con margine sotto le 30 ore dello SLA.
[[slnc 350]]
Risposta B. Un batch ogni 6 ore: 6 ore di attesa più 24 di elaborazione fanno esattamente 30.
[[slnc 350]]
Risposta C. Un batch ogni 12 ore, che dimezza l'attesa rispetto a un invio giornaliero.
[[slnc 350]]
Risposta D. Passare all'API sincrona, che rispetta lo SLA con certezza a prescindere dall'invio.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Il calcolo va fatto sul caso peggiore: un documento arrivato subito dopo un invio aspetta un'intera finestra (4 ore), poi fino a 24 ore di elaborazione, cioè 28 ore. Restano 2 ore di margine per preparare e inviare il batch e per i ritardi. È l'esempio della guida (4.5-S2): finestre di 4 ore per garantire uno SLA di 30 ore.
[[slnc 350]]
La B è sbagliata. 6 ore (30 − 24) è il limite teorico, senza alcun margine: basta il tempo di preparare e caricare il batch, o un ritardo nell'invio, per sforare lo SLA sul documento arrivato subito dopo un invio.
[[slnc 350]]
La C è sbagliata. Caso peggiore: 12 ore di attesa più 24 di elaborazione, cioè 36 ore, fuori SLA.
[[slnc 350]]
La D è sbagliata. Rinuncia al 50% di risparmio senza bisogno: lo SLA si rispetta regolando la frequenza di invio.
[[slnc 350]]
[[slnc 1400]]

## Domanda 5

Domanda 5, task statement 4.5.
[[slnc 700]]
Un batch di 10.000 documenti termina con 180 richieste fallite, identificate dal loro custom_id. 150 di queste sono documenti che superavano il limite di contesto. Cosa fai?
[[slnc 700]]
Risposta A. Reinviare l'intero batch, così tutti i risultati vengono da un'unica esecuzione coerente.
[[slnc 350]]
Risposta B. Scartare le richieste fallite, registrarle come estrazioni vuote e chiudere il lotto nei tempi previsti.
[[slnc 350]]
Risposta C. Reinviare solo le 180 richieste fallite per custom_id, dividendo in chunk i documenti troppo lunghi.
[[slnc 350]]
Risposta D. Rielaborare le 180 richieste con l'API sincrona, senza modifiche, per avere i risultati in giornata.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Paga di nuovo 9.820 elaborazioni riuscite, e i 150 documenti troppo lunghi falliscono una seconda volta.
[[slnc 350]]
La B è sbagliata. Sopprime il segnale: a valle nessuno saprà che quei documenti non sono mai stati elaborati.
[[slnc 350]]
La C è corretta. custom_id serve proprio a correlare richieste e risposte, e la modifica (chunking) affronta la causa del fallimento.
[[slnc 350]]
La D è sbagliata. Costa il doppio e non risolve nulla: i documenti oltre il limite di contesto falliscono anche in sincrono.
[[slnc 350]]
[[slnc 1400]]

## Domanda 6

Domanda 6, task statement 5.5.
[[slnc 700]]
L'estrazione ha un'accuratezza complessiva del 97% su 20.000 documenti. Il team propone di eliminare la revisione umana per le estrazioni ad alta confidenza. Qual è il primo passo?
[[slnc 700]]
Risposta A. Misurare l'accuratezza per tipo di documento e per campo prima di ridurre la revisione.
[[slnc 350]]
Risposta B. Chiedere al modello un voto di confidenza da 1 a 10 ed eliminare la revisione sopra 9.
[[slnc 350]]
Risposta C. Raddoppiare i revisori per un mese, così si raccolgono più dati prima di decidere.
[[slnc 350]]
Risposta D. Procedere: il 97% supera la soglia interna del 95%, e la revisione resta per la bassa confidenza.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Un 97% aggregato può nascondere un tipo di documento o un campo con prestazioni molto più basse.
[[slnc 350]]
La B è sbagliata. La confidenza del modello può instradare la revisione umana, ma solo dopo una calibrazione su un set di validazione etichettato (5.5-S3). Qui la soglia 9 è scelta a occhio, senza calibrazione, e salta comunque la misura per tipo di documento e per campo che deve venire prima.
[[slnc 350]]
La C è sbagliata. Più revisione non produce la misura che manca, cioè le prestazioni per segmento.
[[slnc 350]]
La D è sbagliata. La media aggregata maschera i segmenti deboli: è esattamente il rischio che la guida segnala.
[[slnc 350]]
[[slnc 1400]]

## Domanda 7

Domanda 7, task statement 5.5.
Attenzione: le risposte corrette sono due.
[[slnc 700]]
Hai automatizzato le estrazioni ad alta confidenza. Quali DUE pratiche ti permettono di continuare a misurare il tasso d'errore e di intercettare nuovi tipi di errore?
[[slnc 700]]
Risposta A. Rivedere ogni giorno tutte le estrazioni a bassa confidenza, con una coda dedicata e un SLA per i revisori.
[[slnc 350]]
Risposta B. Monitorare i reclami dei sistemi a valle e aprire un'analisi per ogni nuovo tipo di errore segnalato.
[[slnc 350]]
Risposta C. Soglie di confidenza per campo, calibrate su un set di validazione etichettato.
[[slnc 350]]
Risposta D. Campionamento casuale stratificato delle estrazioni ad alta confidenza, per tipo di documento e campo.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
Le risposte corrette sono la D e la C.
[[slnc 350]]
La A è sbagliata. Lascia completamente scoperti gli errori ad alta confidenza, che sono proprio quelli da misurare.
[[slnc 350]]
La B è sbagliata. Segnale tardivo e parziale: molti errori non generano mai un reclamo.
[[slnc 350]]
La C è corretta. La confidenza diventa utile per instradare la revisione solo se è tarata su dati etichettati.
[[slnc 350]]
La D è corretta. È l'unico modo per vedere gli errori nella parte che nessuno rivede più, inclusi pattern nuovi.
[[slnc 350]]
[[slnc 1400]]

## Domanda 8

Domanda 8, task statement 5.5.
Attenzione: le risposte corrette sono due.
[[slnc 700]]
Accuratezza complessiva dell'estrazione: 98%. Analizzando i risultati scopri che l'unica nota di credito del campione è stata classificata come fattura, con confidenza 0,85, sopra la soglia di revisione di 0,8: è passata in automatico. Quali DUE interventi affrontano questo tipo di errore?
[[slnc 700]]
Risposta A. Campionamento casuale stratificato per tipo di documento delle estrazioni approvate in automatico.
[[slnc 350]]
Risposta B. Un esempio few-shot con un documento fuori categoria, estratto come other con il dettaglio.
[[slnc 350]]
Risposta C. Far ricontrollare allo stesso modello le classificazioni approvate in automatico, accettandole se conferma il tipo.
[[slnc 350]]
Risposta D. Nessun intervento: il 98% complessivo supera l'obiettivo del 95%, e un caso su tutto il campione è rumore.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
Le risposte corrette sono la A e la B.
[[slnc 350]]
La A è corretta. È il meccanismo che porta sotto gli occhi di un umano un errore ad alta confidenza che nessuna soglia intercetta, e ne misura il tasso. Nel task, il campione stratificato conteneva proprio quella nota di credito.
[[slnc 350]]
La B è corretta. Verificato: con l'esempio del preventivo ("quote" -> other) il modello ha generalizzato e classificato la nota di credito come other.
[[slnc 350]]
La C è sbagliata. Stesso modello, stesso prompt e stessi esempi: l'angolo cieco è negli esempi, quindi il secondo passaggio conferma «fattura» con la stessa sicurezza. L'autoverifica non aggiunge informazione e raddoppia le chiamate.
[[slnc 350]]
La D è sbagliata. La media nasconde il segmento: per tipo di documento, «other» era a 5 campi corretti su 6.
[[slnc 350]]
[[slnc 1400]]

## Domanda 9

Domanda 9, task statement 4.5.
[[slnc 700]]
Vuoi spostare in batch l'estrazione notturna di 50.000 fatture per risparmiare il 50%. Oggi, durante l'estrazione, il modello chiama un tool lookup_vendor per completare la partita IVA quando manca, e usa il risultato per finire l'estrazione. Come procedi?
[[slnc 700]]
Risposta A. Mandare in batch il flusso così com'è: le chiamate a lookup_vendor vengono eseguite durante l'elaborazione.
[[slnc 350]]
Risposta B. Recuperare prima i dati dei fornitori, metterli nel prompt e mandare in batch un'estrazione a turno singolo.
[[slnc 350]]
Risposta C. Restare sull'API sincrona per l'estrazione notturna, perché il batch non gestisce tool e dati mancanti.
[[slnc 350]]
Risposta D. Usare tool_choice: "any" nelle richieste del batch, così il modello può chiamare lookup_vendor quando serve.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la B.
[[slnc 350]]
La A è sbagliata. Feature inesistente: nel batch nessuno esegue i tool e restituisce i risultati al modello.
[[slnc 350]]
La B è corretta. La Message Batches API non supporta il tool calling multi-turno dentro una richiesta: il modello non può chiamare lookup_vendor, ricevere il risultato e continuare. I dati vanno forniti prima, e l'estrazione resta a turno singolo con il tool di output forzato.
[[slnc 350]]
La C è sbagliata. L'estrazione notturna è il caso ideale per il batch; va solo resa a turno singolo.
[[slnc 350]]
La D è sbagliata. Il modello può chiedere il tool, ma la richiesta finisce lì: nessun risultato torna indietro.
[[slnc 350]]
[[slnc 1400]]

Fine della parte 1 del quiz su structured extraction pipeline.
