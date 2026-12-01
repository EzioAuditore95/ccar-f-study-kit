# Quiz: multi_agent_orchestration_parallel

<!-- generato da build_quiz.py: non modificare a mano. anchor: task-multi-agent -->

Quiz audio sul task multi agent orchestration parallel. 6 domande.
[[slnc 700]]
Pipeline di ricerca: decomposizione della richiesta, esecuzione di N worker in parallelo, sintesi finale. Gli item riguardano la qualita' della decomposizione, il parallelismo reale e cosa deve sopravvivere all'aggregazione.
[[slnc 700]]
Per ogni domanda ascolti le quattro risposte, poi c'è una pausa per scegliere. Se ti serve più tempo, metti in pausa il lettore.
[[slnc 1400]]

## Domanda 1

Domanda 1, task statement 1.2.
[[slnc 700]]
Alla richiesta «tutto sull'UltraBook Pro 14» il sistema produce un report ricco ma esclusivamente sul prezzo: nulla su specifiche, recensioni e spedizione. Ogni worker ha lavorato correttamente. Nei log, la decomposizione aveva prodotto tre domini: «prezzo di listino», «sconti attivi», «confronto prezzi concorrenti». Qual è la causa più probabile?
[[slnc 700]]
Risposta A. Decomposizione troppo stretta: tre sotto-temi del prezzo invece dei domini distinti della richiesta.
[[slnc 350]]
Risposta B. I worker usano query troppo generiche sul prodotto e restituiscono solo i risultati più popolari.
[[slnc 350]]
Risposta C. L'aggregatore scarta i contenuti non legati al prezzo con un criterio di rilevanza troppo restrittivo.
[[slnc 350]]
Risposta D. L'aggregatore non ha istruzioni per rilevare i buchi di copertura nei risultati ricevuti dai worker.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. I log lo mostrano direttamente: i worker hanno eseguito bene ciò che è stato loro assegnato, e il problema è cosa è stato assegnato.
[[slnc 350]]
La B è sbagliata. I worker hanno prodotto risultati corretti nel loro dominio: il difetto sta a monte.
[[slnc 350]]
La C è sbagliata. Non c'è nulla da filtrare: quei contenuti non sono mai entrati nella pipeline.
[[slnc 350]]
La D è sbagliata. L'aggregatore non può sintetizzare informazioni che nessun worker ha raccolto: incolpa uno stadio a valle che sta funzionando.
[[slnc 350]]
[[slnc 1400]]

## Domanda 2

Domanda 2, task statement 1.3.
[[slnc 700]]
La decomposizione produce correttamente quattro domini, ma nei log i tool call dei quattro worker sono distanziati di circa otto secondi l'uno dall'altro e la latenza totale è la somma delle quattro. Qual è la causa più probabile?
[[slnc 700]]
Risposta A. max_turns è troppo basso e il motore serializza le chiamate per restare entro il limite di turni.
[[slnc 350]]
Risposta B. Il modello dei worker è troppo lento: ne serve uno più veloce per ridurre gli otto secondi a chiamata.
[[slnc 350]]
Risposta C. I worker partono in turni successivi: le chiamate di spawning vanno emesse nella stessa risposta.
[[slnc 350]]
Risposta D. Ogni worker avvia il successivo al termine del proprio lavoro, creando una catena di dipendenze.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Il limite di turni non ha effetto sulla concorrenza: riguarda quanti passi può fare una sessione.
[[slnc 350]]
La B è sbagliata. Renderebbe più rapido ogni singolo worker lasciando intatto il fatto che girano uno dopo l'altro.
[[slnc 350]]
La C è corretta. Il parallelismo si ottiene avviando i worker nello stesso momento (più chiamate di spawning in un'unica risposta, o sessioni lanciate in modo concorrente); distribuiti su turni diversi, l'esecuzione resta sequenziale per costruzione.
[[slnc 350]]
La D è sbagliata. Descrive un incatenamento che nel codice non c'è: i worker sono indipendenti.
[[slnc 350]]
[[slnc 1400]]

## Domanda 3

Domanda 3, fondamenti tecnici.
[[slnc 700]]
Nella versione con API grezza, quattro coroutine worker vengono lanciate con asyncio.gather, ma la latenza totale resta la somma delle quattro (circa 32 s invece di 8). Ogni worker chiama client.messages.create() su un client creato con anthropic.Anthropic(). Cosa manca?
[[slnc 700]]
Risposta A. Unire le quattro richieste in un'unica chiamata al modello con quattro tool, uno per dominio.
[[slnc 350]]
Risposta B. Sostituire gather con asyncio.wait, così i risultati si raccolgono man mano che arrivano.
[[slnc 350]]
Risposta C. Il client asincrono: creare anthropic.AsyncAnthropic() e fare le chiamate con await.
[[slnc 350]]
Risposta D. Avviare i worker con asyncio.create_task prima del gather, così partono subito in background.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Diventerebbe una sola richiesta sequenziale al modello: elimina il parallelismo invece di ottenerlo.
[[slnc 350]]
La B è sbagliata. Cambia solo come si raccolgono i risultati: entrambi schedulano le stesse coroutine bloccanti.
[[slnc 350]]
La C è corretta. Una chiamata sincrona blocca l'event loop finché non ritorna: gather può interlacciare solo operazioni che cedono il controllo.
[[slnc 350]]
La D è sbagliata. Crea i task prima, ma ognuno resta bloccato nella chiamata sincrona: l'event loop non può farli avanzare insieme.
[[slnc 350]]
[[slnc 1400]]

## Domanda 4

Domanda 4, fondamenti tecnici.
[[slnc 700]]
La decomposizione usa query() con output_format (schema JSON). Su 1.000 run, 14 sollevano TypeError: 'NoneType' object is not subscriptable alla riga result.structured_output["domains"]. In quei run il ResultMessage ha subtype uguale a error_max_structured_output_retries. Qual è l'intervento corretto?
[[slnc 700]]
Risposta A. Sostituire il None con {"domains": []}, così i run falliti proseguono con una lista vuota.
[[slnc 350]]
Risposta B. Aggiungere al prompt di rispettare lo schema alla lettera, così il modello non esaurisce i tentativi.
[[slnc 350]]
Risposta C. Ripiegare su json.loads dell'ultimo testo dell'assistente quando structured_output è None.
[[slnc 350]]
Risposta D. Controllare subtype prima di leggere structured_output, e gestire il fallimento come errore esplicito.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Sopprime il segnale: un fallimento diventa una decomposizione vuota che sembra riuscita, e i worker non partono senza che nessuno lo sappia.
[[slnc 350]]
La B è sbagliata. Prompt al posto di una garanzia: può ridurre l'1,4% ma non lo azzera, e il codice resta senza gestione del caso.
[[slnc 350]]
La C è sbagliata. Aggira proprio la validazione che è fallita: accetta come buono un testo che lo schema ha già rifiutato.
[[slnc 350]]
La D è corretta. Il sottotipo documentato dice che l'SDK non è riuscito a produrre un output valido entro i tentativi: in quel caso non c'è nessun risultato strutturato da leggere, e il fallimento va reso visibile (retry applicativo o errore). (Item sull'SDK: la guida non lo misura direttamente.)
[[slnc 350]]
[[slnc 1400]]

## Domanda 5

Domanda 5, task statement 5.6.
[[slnc 700]]
Il report finale afferma «il prezzo è 1.299 euro» senza indicare la fonte. Nei log, due worker avevano riportato valori diversi (1.299 e 1.349 euro) da due fonti entrambe credibili, con date di rilevazione diverse. Come va corretta la pipeline?
[[slnc 700]]
Risposta A. Worker con affermazioni strutturate (fonte, excerpt, data); la sintesi riporta il conflitto con le due fonti.
[[slnc 350]]
Risposta B. Rieseguire i due worker in disaccordo finché concordano, e solo allora passare il valore alla sintesi.
[[slnc 350]]
Risposta C. Chiedere all'aggregatore di citare fra parentesi la fonte di ogni cifra nel testo libero del report.
[[slnc 350]]
Risposta D. Istruire l'aggregatore a scegliere il valore della fonte più recente e a scartare quello più vecchio.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Il conflitto è un'informazione, non un errore da nascondere: preservare la mappatura affermazione-fonte e la data è ciò che permette al lettore di interpretarlo.
[[slnc 350]]
La B è sbagliata. Le fonti dicono davvero cose diverse: la ripetizione non le farà convergere.
[[slnc 350]]
La C è sbagliata. L'attribuzione in prosa si perde alla prima compressione a valle: serve una struttura che i passaggi successivi debbano conservare.
[[slnc 350]]
La D è sbagliata. Fa sparire il conflitto con un'euristica: il lettore non sa più che esisteva né quale alternativa è stata scartata.
[[slnc 350]]
[[slnc 1400]]

## Domanda 6

Domanda 6, task statement 5.3.
[[slnc 700]]
Nel 6% dei run il worker «recensioni» va in timeout dopo 30 s, mentre gli altri tre completano. Come deve arrivare l'informazione al coordinator perché possa recuperare in modo intelligente?
[[slnc 700]]
Risposta A. Ritentando con backoff nel worker e restituendo «servizio non disponibile» dopo l'ultimo tentativo.
[[slnc 350]]
Risposta B. Come errore strutturato (tipo di fallimento, tentativi, risultati parziali); la sintesi annota il gap.
[[slnc 350]]
Risposta C. Come lista vuota con esito riuscito, così la sintesi procede con i tre domini disponibili senza blocchi.
[[slnc 350]]
Risposta D. Propagando l'eccezione a un handler di primo livello che ferma il workflow e avvisa l'operatore.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la B.
[[slnc 350]]
La A è sbagliata. Il recupero locale sui transitori è corretto, ma lo stato generico che ne esce nasconde al coordinator il contesto che gli serve per decidere.
[[slnc 350]]
La B è corretta. Il coordinator può decidere solo se sa cosa è fallito e cosa è stato comunque raccolto: è l'informazione che abilita retry mirati o una sintesi parziale dichiarata.
[[slnc 350]]
La C è sbagliata. Trasforma un fallimento in un successo: nessun recupero possibile, e il report esce incompleto senza che nessuno lo sappia.
[[slnc 350]]
La D è sbagliata. Butta via tre risultati validi su quattro per un guasto su cui esistevano strategie di recupero.
[[slnc 350]]
[[slnc 1400]]

Fine del quiz su multi agent orchestration parallel.
