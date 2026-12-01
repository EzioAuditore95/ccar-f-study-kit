# Quiz: structured_extraction_pipeline (2 di 2)

<!-- generato da build_quiz.py: non modificare a mano. anchor: task-extraction -->

Quiz audio sul task structured extraction pipeline, parte 2 di 2: domande da 10 a 18.
[[slnc 700]]

[[slnc 700]]

[[slnc 1400]]

## Domanda 10

Domanda 10, task statement 4.3.
[[slnc 700]]
Un classificatore di documenti usa l'enum invoice, receipt, contract, other. Nel campione stratificato, 12 documenti ambigui (fattura pro forma o preventivo?) sono classificati invoice con confidenza media 0,88, tutti approvati in automatico; 7 sono sbagliati. Qual è la modifica allo schema più efficace?
[[slnc 700]]
Risposta A. Alzare a 0,95 la soglia di approvazione automatica, così i 12 documenti ambigui finiscono in revisione.
[[slnc 350]]
Risposta B. Rendere document_type nullable, così il modello restituisce null quando non sa scegliere.
[[slnc 350]]
Risposta C. Istruire il modello a usare other quando è incerto, così i casi ambigui escono dalla categoria invoice.
[[slnc 350]]
Risposta D. Aggiungere unclear all'enum per l'incertezza fra categorie previste, e mandarlo in revisione umana.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. La confidenza non è calibrata su questo segmento: la soglia più alta manda in revisione molti documenti corretti e può lasciar passare quelli sbagliati.
[[slnc 350]]
La B è sbagliata. null vuol dire "informazione assente", non "incerto fra due": il codice a valle perde il tipo anche quando è chiaro.
[[slnc 350]]
La C è sbagliata. other serve per un tipo chiaramente non previsto: usarlo per l'incertezza mescola due segnali diversi.
[[slnc 350]]
La D è corretta. Dà al modello un'uscita onesta per l'incertezza, che diventa un segnale di revisione invece di una scelta forzata con confidenza alta.
[[slnc 350]]
[[slnc 1400]]

## Domanda 11

Domanda 11, task statement 4.3.
[[slnc 700]]
Una pipeline ha tre tool: extract_metadata, poi lookup_vendor e classify_expense per arricchire. Con tool_choice auto, nel 9% dei documenti il modello chiama prima lookup_vendor con un nome di fornitore indovinato, e solo dopo estrae. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Forzare extract_metadata nel primo turno con tool_choice di tipo tool, e tornare ad auto dopo.
[[slnc 350]]
Risposta B. Forzare extract_metadata in ogni turno della pipeline, per garantire che l'estrazione non venga saltata.
[[slnc 350]]
Risposta C. Scrivere nel system prompt di chiamare prima extract_metadata, con un esempio few-shot dell'ordine giusto.
[[slnc 350]]
Risposta D. Usare tool_choice: "any" in tutti i turni, così il modello deve chiamare un tool invece di indovinare.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Il tool forzato ({"type": "tool", "name": "extract_metadata"}) garantisce il primo passo; l'arricchimento resta libero nei turni dopo, con i metadati già estratti.
[[slnc 350]]
La B è sbagliata. Impedisce i passi di arricchimento: il modello non potrebbe mai chiamare gli altri due tool.
[[slnc 350]]
La C è sbagliata. Prompt al posto di una garanzia: anche con l'esempio riduce il 9%, non lo azzera, quando un parametro dell'API lo garantisce.
[[slnc 350]]
La D è sbagliata. Garantisce che venga chiamato un tool, non quale: lookup_vendor resta una scelta possibile al primo turno.
[[slnc 350]]
[[slnc 1400]]

## Domanda 12

Domanda 12, task statement 4.5.
[[slnc 700]]
Un team usa l'API sincrona per due lavori: (1) un controllo di sicurezza bloccante prima del merge, circa 300 PR al giorno, con gli sviluppatori in attesa; (2) un audit notturno dell'intero repository. Il manager propone di spostarli entrambi su Message Batches per risparmiare il 50%. Qual è la risposta corretta?
[[slnc 700]]
Risposta A. Entrambi in batch, con polling ogni 5 minuti per il controllo pre-merge.
[[slnc 350]]
Risposta B. Entrambi sincroni, perché il batch non supporta l'output strutturato.
[[slnc 350]]
Risposta C. Batch solo per l'audit notturno; il controllo pre-merge resta sincrono.
[[slnc 350]]
Risposta D. Entrambi in batch, con ripiego sulla chiamata sincrona se il batch supera i 10 minuti.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Il polling frequente non accorcia l'elaborazione: senza SLA, una PR può aspettare ore.
[[slnc 350]]
La B è sbagliata. Falso: il tool forzato per l'output strutturato funziona anche in batch, perché non va eseguito.
[[slnc 350]]
La C è corretta. Il criterio è chi aspetta il risultato: il batch può impiegare fino a 24 ore senza SLA di latenza, quindi il lavoro non bloccante va in batch e quello bloccante no (sample question 11).
[[slnc 350]]
La D è sbagliata. Sovra-ingegnerizzazione: nella maggior parte dei casi si pagherebbero tutte e due le chiamate per il controllo pre-merge.
[[slnc 350]]
[[slnc 1400]]

## Domanda 13

Domanda 13, task statement 4.5.
[[slnc 700]]
Al primo invio in batch di 40.000 contratti, il 18% dei risultati non era valido: reinviati per custom_id, sono costati due giorni. Fra un mese arriva un lotto da 60.000 contratti. Qual è il primo passo?
[[slnc 700]]
Risposta A. Raffinare il prompt in sincrono su un campione stratificato di 100-200 contratti, poi lanciare il batch.
[[slnc 350]]
Risposta B. Lanciare subito il batch e reinviare i falliti per custom_id, con un prompt di retry che include l'errore.
[[slnc 350]]
Risposta C. Dividere il lotto in 600 batch da 100 contratti, così un prompt difettoso costa meno a ogni giro.
[[slnc 350]]
Risposta D. Passare tutto all'API sincrona, così gli errori si vedono subito e si correggono durante l'elaborazione.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Ogni errore del prompt in batch costa un giro di reinvio fino a 24 ore; sul campione si corregge in minuti.
[[slnc 350]]
La B è sbagliata. È la gestione giusta dei falliti, ma a valle: non previene il 18%, e ogni giro costa fino a un giorno.
[[slnc 350]]
La C è sbagliata. Non cambia la qualità del prompt: se i batch partono insieme, lo stesso 18% fallisce distribuito; se partono uno alla volta, è un test su campione con attese fino a 24 ore per giro.
[[slnc 350]]
La D è sbagliata. Raddoppia il costo su 60.000 contratti senza toccare la causa, che è il prompt: le chiamate sincrone servono solo per il campione.
[[slnc 350]]
[[slnc 1400]]

## Domanda 14

Domanda 14, task statement 4.2.
[[slnc 700]]
Un'estrazione da contratti deve leggere termination_notice_days. Nel 70% dei contratti il dato è in un articolo numerato ("Art. 12 – Recesso"), nel 30% in una tabella riassuntiva in prima pagina ("Preavviso: 60 gg"). I tre esempi few-shot del prompt sono tutti in formato articolo. Il campo torna null nel 41% dei contratti con la tabella e nel 2% di quelli ad articoli. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Rendere il campo obbligatorio e non nullable nello schema, così il modello cerca il dato fino a trovarlo.
[[slnc 350]]
Risposta B. Classificare prima il formato del contratto e mandarlo a una di due pipeline con prompt diversi.
[[slnc 350]]
Risposta C. Aggiungere al prompt: «leggi tutto il documento con attenzione, comprese le tabelle in prima pagina».
[[slnc 350]]
Risposta D. Aggiungere esempi few-shot con la tabella riassuntiva, indicando per ciascuno dove si trova il dato.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Sopprime il segnale: il null sparisce, ma dove il modello non trova il dato è costretto a inventarlo. E nei contratti senza clausola il null era la risposta giusta.
[[slnc 350]]
La B è sbagliata. Sovra-ingegnerizzazione: un passo di classificazione e due prompt da mantenere, per un problema che si chiude con un paio di esempi nello stesso prompt.
[[slnc 350]]
La C è sbagliata. Prompt generico: aiuta poco. Il modello non sa ancora che forma ha il dato nella tabella, e un esempio lo mostra meglio di una frase.
[[slnc 350]]
La D è corretta. I null si concentrano su un formato: il modello ha imparato dagli esempi dove guardare, e la tabella non c'è mai. Gli esempi devono coprire le strutture dei documenti, non solo i contenuti.
[[slnc 350]]
[[slnc 1400]]

## Domanda 15

Domanda 15, task statement 4.2.
[[slnc 700]]
Nelle fatture il campo obbligatorio total arriva vuoto nel 15% dei casi, e il ciclo di validazione rimanda la richiesta con "total is required". Al secondo tentativo il campo è sempre pieno, ma nel 30% dei casi il valore è sbagliato: il modello somma le righe e sbaglia gli sconti. Un campione mostra che tutte le fatture con total vuoto riportano il totale in prosa ("per un importo complessivo di ...") o nel piè di pagina, mentre gli esempi few-shot lo hanno sempre in tabella. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Aggiungere esempi few-shot con il totale in prosa e nel piè di pagina, letto dal testo e non calcolato.
[[slnc 350]]
Risposta B. Rendere total nullable e mandare in revisione umana le fatture che arrivano senza totale.
[[slnc 350]]
Risposta C. Aggiungere al prompt: «non calcolare il totale sommando le righe, estrailo dal documento».
[[slnc 350]]
Risposta D. Portare i retry da 2 a 5, includendo ogni volta l'errore di validazione «total is required».
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Il dato c'è, ma in una forma che gli esempi non mostrano mai. Esempi su formati vari insegnano dove trovarlo, e il retry non deve più forzare un valore.
[[slnc 350]]
La B è sbagliata. Sopprime il segnale: il totale è nel documento, quindi il null è un errore di estrazione, non un dato mancante. Si sposta sulle persone un lavoro che il modello può fare.
[[slnc 350]]
La C è sbagliata. Prompt al posto di una soluzione: vieta la somma, ma non insegna dove guardare. Il campo torna vuoto e il ciclo resta bloccato.
[[slnc 350]]
La D è sbagliata. Il retry funziona quando il feedback porta l'informazione mancante. "total is required" non dice dove si trova il totale: altri tentativi producono altre somme sbagliate.
[[slnc 350]]
[[slnc 1400]]

## Domanda 16

Domanda 16, task statement 4.3.
[[slnc 700]]
Un'estrazione di fatture usa un tool con input_schema, ma senza strict. Su 20.000 documenti, lo 0,6% degli input del tool non rispetta lo schema (manca currency, total arriva come stringa) e il 3% ha righe che non sommano al totale. Il team propone di attivare strict: true e, a quel punto, eliminare la validazione a valle. Qual è la valutazione corretta?
[[slnc 700]]
Risposta A. Strict mode elimina entrambi i tipi di errore, perché verifica anche la coerenza fra righe e totale quando i campi sono definiti nello schema.
[[slnc 350]]
Risposta B. Strict mode va evitato: impedisce al modello di segnalare i totali incoerenti, perché lo costringe a produrre comunque valori conformi allo schema.
[[slnc 350]]
Risposta C. Strict mode elimina lo 0,6% di errori di schema, ma il 3% di totali incoerenti resta: la validazione semantica a valle va mantenuta.
[[slnc 350]]
Risposta D. Strict mode non cambia nulla, perché il tool use con input_schema garantisce già la conformità allo schema e lo 0,6% dipende da un altro difetto.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Lo schema descrive tipi e struttura, non relazioni aritmetiche fra campi: nessuna opzione di strict mode controlla che le righe sommino al totale.
[[slnc 350]]
La B è sbagliata. Confonde due cose: strict vincola la forma, e un campo come conflict_detected nello schema permette comunque di segnalare l'incoerenza.
[[slnc 350]]
La C è corretta. Con strict: true l'input del tool rispetta sempre lo schema: campi obbligatori presenti, tipi giusti. Il significato non è controllato: un totale che non torna è un JSON perfettamente valido (4.3-K3).
[[slnc 350]]
La D è sbagliata. Senza strict lo schema è un'indicazione molto forte ma non una garanzia: lo 0,6% di input non conformi è esattamente ciò che strict mode elimina.
[[slnc 350]]
[[slnc 1400]]

## Domanda 17

Domanda 17, task statement 4.2.
[[slnc 700]]
Si estraggono ordini scritti a mano dai clienti di una gastronomia, con un campo numerico quantity_grams. Nel 23% delle righe la quantità è informale («un paio di etti», «una fetta spessa», «mezzo chilo abbondante»), e una revisione trova che in quasi tutti questi casi il modello inventa un numero preciso (200, 120, 550). Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Aggiungere due o tre esempi few-shot di misure informali: testo originale in un campo apposito, numero solo se la conversione è univoca, altrimenti null.
[[slnc 350]]
Risposta B. Aggiungere al prompt una tabella di conversione per le espressioni più frequenti («un etto» = 100 g, «un paio» = 2), da applicare a tutte le righe informali.
[[slnc 350]]
Risposta C. Aggiungere al prompt l'istruzione «non inventare quantità: se la misura non è precisa, non indicarla», mantenendo invariato lo schema attuale.
[[slnc 350]]
Risposta D. Aggiungere una validazione che scarta le quantità tonde (multipli di 50) e rimanda la riga in revisione umana, perché sono il segnale tipico dell'invenzione.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Gli esempi few-shot riducono le allucinazioni nell'estrazione di misure informali, e mostrano una regola che il modello generalizza anche a espressioni mai viste (4.2-K4). Il campo testuale conserva l'informazione senza inventare.
[[slnc 350]]
La B è sbagliata. Copre solo le espressioni previste: «una fetta spessa» o «abbondante» non hanno una conversione univoca, e il modello continua a inventare dove la tabella tace.
[[slnc 350]]
La C è sbagliata. Istruzione vaga che contrasta con lo schema: senza un campo per il testo e senza esempi, il modello non sa cosa fare della misura informale.
[[slnc 350]]
La D è sbagliata. Euristica fragile: molte quantità vere sono tonde («300 g»), e quelle inventate non sempre lo sono. Intercetta il sintomo invece di insegnare il comportamento.
[[slnc 350]]
[[slnc 1400]]

## Domanda 18

Domanda 18, task statement 4.3.
[[slnc 700]]
Un'estrazione di fatture da fornitori di 9 paesi usa tool use con input_schema (issue_date stringa, total numero, currency stringa). Su 12.000 documenti ci sono zero errori di schema, ma il report mensile per fornitore è inutilizzabile: le date arrivano come «21/09/2026», «Sept 21st» e «2026-09-21», le valute come «€», «EUR» ed «euro», e nel 4% delle fatture tedesche «1.250,00» diventa 1.25. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Passare a un tool per paese, con uno schema dedicato a ciascun formato locale, e sceglierlo in base alla nazione del fornitore.
[[slnc 350]]
Risposta B. Attivare strict: true sul tool, così il modello resta vincolato allo schema anche sul formato con cui scrive i valori.
[[slnc 350]]
Risposta C. Scrivere in codice un parser per ogni formato di data e valuta visto finora, da applicare dopo l'estrazione e aggiornare quando serve.
[[slnc 350]]
Risposta D. Mettere nel prompt, accanto allo schema, le regole di formato: date ISO 8601, valuta in codice ISO, punto decimale senza separatori.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Sbagliata: sovra-ingegnerizzazione. Nove tool e nove schemi per un problema che una regola di formato risolve. Inoltre gli schemi continuerebbero a non dire in che formato scrivere le date.
[[slnc 350]]
La B è sbagliata. Sbagliata: feature fraintesa. Strict mode garantisce che l'input rispetti lo schema, cioè tipi e campi, e qui gli errori di schema sono già zero. Una stringa «Sept 21st» è valida per lo schema: il formato non cambia.
[[slnc 350]]
La C è sbagliata. Sbagliata: risolve solo una parte. I formati sono aperti e il parser va inseguito. Soprattutto, «1.250,00» è già diventato 1.25 dentro l'estrazione: a valle l'informazione è persa e nessun parser la recupera.
[[slnc 350]]
La D è corretta. Lo schema garantisce la forma (una stringa, un numero), non il formato dei valori. Le regole di normalizzazione vanno nel prompt vicino allo schema (4.3-S6): così i valori diventano confrontabili, e il modello converte «1.250,00» leggendo il documento, quando l'informazione c'è ancora.
[[slnc 350]]
[[slnc 1400]]

Fine della parte 2 del quiz su structured extraction pipeline.
