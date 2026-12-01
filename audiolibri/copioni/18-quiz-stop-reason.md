# Quiz: stop_reason

<!-- generato da build_quiz.py: non modificare a mano. anchor: task-stop-reason -->

Quiz audio sul task stop reason. 6 domande.
[[slnc 700]]
Agente di supporto clienti costruito sul ciclo agentico elementare del task: una tool call, il suo risultato, il turno successivo. Gli item isolano il segnale che governa il ciclo e la forma in cui torna un errore di tool.
[[slnc 700]]
Per ogni domanda ascolti le quattro risposte, poi c'è una pausa per scegliere. Se ti serve più tempo, metti in pausa il lettore.
[[slnc 1400]]

## Domanda 1

Domanda 1, task statement 1.1.
[[slnc 700]]
Un collega ha scritto il ciclo agentico con l'API grezza. Il ciclo esce quando il testo dell'ultima risposta contiene la parola «completato», e un for turn in range(10) fa da limite. In produzione il 6% delle conversazioni si chiude prima che il rimborso sia stato davvero eseguito. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Alzare il limite da 10 a 30 turni, così il modello ha margine per completare il rimborso prima di uscire.
[[slnc 350]]
Risposta B. Chiedere al modello un campo JSON done: true e uscire solo quando il parser lo trova a true.
[[slnc 350]]
Risposta C. Uscire dal ciclo solo quando stop_reason == "end_turn", tenendo il contatore come backstop.
[[slnc 350]]
Risposta D. Aggiungere al system prompt di non scrivere «completato» prima di avere chiamato il tool del rimborso.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Il cap non c'entra: le conversazioni non si chiudono perché finiscono i turni, ma perché il parser di testo scatta troppo presto.
[[slnc 350]]
La B è sbagliata. È ancora un segnale autodichiarato dal modello, solo in un formato più rigido: stesso anti-pattern del parsing di linguaggio naturale.
[[slnc 350]]
La C è corretta. Il protocollo espone già un segnale autoritativo sulla fine del turno: la terminazione va agganciata a quello, non a un testo generato dal modello. Il contatore resta solo come rete di sicurezza.
[[slnc 350]]
La D è sbagliata. Compliance probabilistica su un'operazione finanziaria: riduce la frequenza dell'errore, non lo elimina.
[[slnc 350]]
[[slnc 1400]]

## Domanda 2

Domanda 2, task statement 1.1.
[[slnc 700]]
Porti lo stesso agente sul Claude Agent SDK con query(). Vuoi loggare lo stop_reason di ogni turno: su 200 sessioni da 3-5 turni ciascuna, il tuo codice lo legge solo da ResultMessage e ottiene un unico valore, end_turn, per sessione. Come lo osservi turno per turno?
[[slnc 700]]
Risposta A. Dedurlo dai blocchi: se l'AssistantMessage contiene un ToolUseBlock, il turno era tool_use.
[[slnc 350]]
Risposta B. Accettare che non sia esposto per turno: nell'SDK il ciclo e il suo stop_reason li gestisce il motore.
[[slnc 350]]
Risposta C. Leggere message.stop_reason su ogni AssistantMessage che arriva dallo stream.
[[slnc 350]]
Risposta D. Attivare include_partial_messages=True e leggerlo dagli StreamEvent, l'unico punto in cui compare.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Inferenza che indovina un solo valore e non distingue end_turn da max_tokens o stop_sequence: è il tipo di segnale ricostruito che il ciclo non deve usare.
[[slnc 350]]
La B è sbagliata. Il ciclo è gestito dal motore, ma il valore di ogni turno resta esposto su AssistantMessage.
[[slnc 350]]
La C è corretta. Ogni AssistantMessage porta lo stop_reason del proprio turno (tool_use, poi end_turn); ResultMessage ha solo quello finale.
[[slnc 350]]
La D è sbagliata. Gli eventi grezzi lo contengono, ma non sono l'unico punto: servono a vedere da dove nasce il valore, non a leggerlo turno per turno.
[[slnc 350]]
[[slnc 1400]]

## Domanda 3

Domanda 3, task statement 1.1.
[[slnc 700]]
Nel ciclo scritto a mano, dopo avere eseguito il tool appendi a messages solo il turno user con il tool_result. Il 100% delle chiamate successive fallisce con un errore 400 sulla struttura della conversazione. Cosa manca?
[[slnc 700]]
Risposta A. Ricostruire messages da zero a ogni turno, con un riassunto dei passi precedenti e del risultato del tool.
[[slnc 350]]
Risposta B. Rimandare l'intero oggetto response serializzato come stringa dentro il turno user con il risultato.
[[slnc 350]]
Risposta C. Il tool_result va passato nel parametro system della chiamata successiva, non nella lista messages.
[[slnc 350]]
Risposta D. Il turno assistant con i tool_use originali, prima del tool_result correlato per tool_use_id.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Butta via la storia esatta che serve al modello, e reintroduce a mano un problema che il protocollo risolve già.
[[slnc 350]]
La B è sbagliata. Perde la struttura dei blocchi e i tool_use_id: il modello non può collegare il risultato alla chiamata che l'ha prodotto.
[[slnc 350]]
La C è sbagliata. Il system prompt è statico e non trasporta l'esito di una chiamata: il risultato appartiene alla storia dei messaggi.
[[slnc 350]]
La D è corretta. La storia della conversazione deve contenere sia la richiesta di tool sia il risultato, appaiati per id: è così che il modello ragiona sul passo successivo.
[[slnc 350]]
[[slnc 1400]]

## Domanda 4

Domanda 4, task statement 2.2.
[[slnc 700]]
Il tool get_weather solleva KeyError per una città assente dai dati (nel task: Atlantis) e lo script va in crash; nei log succede nel 2% delle richieste. L'agente deve poter proseguire e spiegare la situazione all'utente. Qual è la risposta di tool corretta?
[[slnc 700]]
Risposta A. Un tool_result con is_error: true, errorCategory: "validation", isRetryable: false e una descrizione.
[[slnc 350]]
Risposta B. Un tool_result con is_error: true e il testo «Operation failed», così l'agente sa che la chiamata non è andata.
[[slnc 350]]
Risposta C. Catturare il KeyError nel tool, non restituire nulla e chiudere il ciclo per evitare risposte inventate.
[[slnc 350]]
Risposta D. Ritentare tre volte con backoff esponenziale dentro il tool e rispondere solo dopo l'ultimo tentativo.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. L'errore torna al modello come dato su cui ragionare, e la categoria più il flag di ritentabilità gli dicono che riprovare non serve.
[[slnc 350]]
La B è sbagliata. Il flag c'è, ma il messaggio è uniforme: l'agente non può distinguere un timeout ritentabile da un input non valido, e tipicamente ritenta a vuoto.
[[slnc 350]]
La C è sbagliata. Sopprimere l'errore interrompe il turno senza spiegazione: l'utente resta senza risposta e il coordinatore senza informazione.
[[slnc 350]]
La D è sbagliata. Il retry è la strategia giusta per gli errori transitori; qui il dato semplicemente non esiste, quindi ogni tentativo fallirà identico.
[[slnc 350]]
[[slnc 1400]]

## Domanda 5

Domanda 5, task statement 1.1.
[[slnc 700]]
In produzione circa l'1,5% delle risposte arriva troncato a metà di un oggetto JSON e il parser a valle solleva un'eccezione. Nei log, quelle risposte hanno stop_reason: "max_tokens". Come va gestito questo caso?
[[slnc 700]]
Risposta A. Trattarlo come end_turn e rendere il parser tollerante, recuperando i campi completi del JSON troncato.
[[slnc 350]]
Risposta B. Aggiungere al prompt «rispondi in modo conciso», così le risposte restano sotto il limite di token.
[[slnc 350]]
Risposta C. Trattarlo come esito distinto: non passare il testo al parser e rilanciare con un max_tokens adeguato.
[[slnc 350]]
Risposta D. Cercare nei blocchi una tool_use interrotta da eseguire, poi continuare il ciclo come per tool_use.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Ripara il sintomo accettando dati parziali come validi: è il caso peggiore, perché l'errore diventa silenzioso.
[[slnc 350]]
La B è sbagliata. Mitigazione probabilistica della lunghezza: abbassa la frequenza ma non gestisce il caso quando si ripresenta.
[[slnc 350]]
La C è corretta. max_tokens significa «tagliato», non «finito»: la risposta è incompleta per costruzione e non va interpretata come completa. Si rilancia con più spazio o chiedendo un output più compatto.
[[slnc 350]]
La D è sbagliata. Non c'è nessuna tool call: il turno è stato interrotto dal limite di token.
[[slnc 350]]
[[slnc 1400]]

## Domanda 6

Domanda 6, task statement 2.4.
[[slnc 700]]
Il tool custom è definito con @tool("get_weather", ...) e registrato con create_sdk_mcp_server(name="weather", ...). Su 300 chiamate al tool registrate nei log, il codice che le intercetta confronta block.name == "get_weather" e non entra mai nel ramo. Perché?
[[slnc 700]]
Risposta A. A runtime block.name vale mcp__weather__get_weather: va confrontato il nome qualificato.
[[slnc 350]]
Risposta B. Togliere il parametro name da create_sdk_mcp_server, così il server non aggiunge prefissi ai tool.
[[slnc 350]]
Risposta C. Intercettare il TextBlock con cui il modello annuncia la chiamata, che riporta il nome nudo del tool.
[[slnc 350]]
Risposta D. Rinominare il tool in @tool("mcp__weather__get_weather", ...), così il decoratore coincide col runtime.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Il namespacing mcp__<server>__<tool> è come il modello vede il tool: il nome nudo passato al decoratore non compare mai a runtime. In alternativa si rimuove il prefisso prima del confronto.
[[slnc 350]]
La B è sbagliata. Il nome del server è parte dell'identità del tool, non un'etichetta rimovibile.
[[slnc 350]]
La C è sbagliata. Un testo che annuncia un'azione non è l'azione: è l'anti-pattern del testo dell'assistente usato come indicatore.
[[slnc 350]]
La D è sbagliata. Il prefisso lo aggiunge il server: dichiararlo di nuovo produrrebbe un doppio namespace.
[[slnc 350]]
[[slnc 1400]]

Fine del quiz su stop reason.
