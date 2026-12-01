# Quiz: support_agent_escalation (1 di 2)

<!-- generato da build_quiz.py: non modificare a mano. anchor: task-support-agent -->

Quiz audio sul task support agent escalation, parte 1 di 2: domande da 1 a 10.
[[slnc 700]]
Agente di supporto clienti con tool MCP custom (get_customer, lookup_order, process_refund, escalate_to_human), hook PreToolUse e PostToolUse, errori strutturati ed escalation con handoff. Gli ultimi due item nascono da comportamenti osservati eseguendo agent.py.
[[slnc 700]]
Per ogni domanda ascolti le quattro risposte, poi c'è una pausa per scegliere. Se ti serve più tempo, metti in pausa il lettore.
[[slnc 1400]]

## Domanda 1

Domanda 1, task statement 2.1.
[[slnc 700]]
L'agente ha due tool, analyze_content e analyze_document, con descrizioni quasi identiche («Analyzes content and returns insights»). Il 31% delle richieste su pagine web finisce su analyze_document, che fallisce sull'HTML. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Rinominare analyze_content in extract_web_results e riscrivere le due descrizioni con input, output e casi d'uso.
[[slnc 350]]
Risposta B. Aggiungere al system prompt una regola esplicita: «per le pagine web usa analyze_content», così il routing è chiaro.
[[slnc 350]]
Risposta C. Forzare tool_choice su analyze_content quando l'input contiene «http», per instradare il web in modo deterministico.
[[slnc 350]]
Risposta D. Unire i due tool in un unico analyze che riconosce da solo il tipo di contenuto, eliminando la scelta ambigua.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. La sovrapposizione è nell'interfaccia: nome e descrizione sono ciò che il modello usa per scegliere, e vanno resi distinti dicendo input attesi, output e quando usare l'uno invece dell'altro.
[[slnc 350]]
La B è sbagliata. Compensa un'interfaccia ambigua con un'istruzione. In più, istruzioni basate su parole chiave nel system prompt possono creare associazioni involontarie con altri tool.
[[slnc 350]]
La C è sbagliata. Routing a parole chiave fuori dal modello: fragile (un documento può contenere link) e sovra-ingegnerizzato per un primo intervento.
[[slnc 350]]
La D è sbagliata. Va nella direzione opposta alla guida, che suggerisce di dividere i tool generici in tool con contratti di input/output definiti.
[[slnc 350]]
[[slnc 1400]]

## Domanda 2

Domanda 2, task statement 2.2.
[[slnc 700]]
Il tool lookup_order restituisce per ogni fallimento {"isError": true, "content": "Operation failed"}. Nei log il 22% dei fallimenti sono timeout del backend e il 9% ordini inesistenti. L'agente ritenta tutto tre volte, anche gli ordini inesistenti, e dopo un timeout dice al cliente che l'ordine non esiste. Qual è l'intervento?
[[slnc 700]]
Risposta A. Aggiungere dentro il tool un retry con backoff esponenziale, lasciando «Operation failed» come messaggio finale.
[[slnc 350]]
Risposta B. Far restituire al tool una lista vuota per ogni errore, così l'agente smette di ritentare e risponde subito.
[[slnc 350]]
Risposta C. Scrivere nel system prompt di ritentare solo i timeout e di non ritentare gli ordini che risultano inesistenti.
[[slnc 350]]
Risposta D. Restituire metadati strutturati (errorCategory, isRetryable, descrizione) e trattare «ordine non trovato» come vuoto valido.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Ritenta anche gli ordini inesistenti, e alla fine il modello riceve lo stesso messaggio generico: il segnale resta nascosto.
[[slnc 350]]
La B è sbagliata. Sopprime il segnale: dopo un timeout il cliente si sentirebbe dire che non ha ordini.
[[slnc 350]]
La C è sbagliata. Il modello non può applicare l'istruzione: il messaggio d'errore è identico nei due casi, quindi non sa distinguere un timeout da un ordine inesistente.
[[slnc 350]]
La D è corretta. Con la categoria e il flag di retry il modello sa cosa ritentare. Distinguere il risultato vuoto valido dal fallimento d'accesso evita di dire al cliente una cosa falsa dopo un timeout.
[[slnc 350]]
[[slnc 1400]]

## Domanda 3

Domanda 3, task statement 1.5.
[[slnc 700]]
Tre tool MCP restituiscono le date in formati diversi: timestamp Unix, ISO 8601 e «03/04/2026». Nel 7% dei casi l'agente calcola male la finestra di reso di 30 giorni, scambiando giorno e mese. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Chiedere ai team backend di uniformare le tre API su ISO 8601, correggendo il problema alla fonte.
[[slnc 350]]
Risposta B. Aggiungere un passo in cui il modello ricontrolla i propri calcoli sulle date prima di rispondere.
[[slnc 350]]
Risposta C. Un hook PostToolUse che converte le date in ISO 8601 prima che il modello veda il risultato.
[[slnc 350]]
Risposta D. Spiegare nel system prompt i tre formati, con un esempio few-shot di conversione per ciascuno.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Giusto come obiettivo di lungo periodo, ma è lento e fuori dal perimetro dell'agente. L'hook ottiene lo stesso effetto subito.
[[slnc 350]]
La B è sbagliata. L'autoverifica sulla stessa ambiguità non aggiunge informazione: «03/04» resta ambiguo al secondo passaggio come al primo.
[[slnc 350]]
La C è corretta. È l'uso tipico di PostToolUse: normalizzare dati eterogenei nel punto in cui passano tutti i risultati, in modo deterministico.
[[slnc 350]]
La D è sbagliata. Affida al modello una conversione che il codice può garantire: resta un tasso d'errore non nullo.
[[slnc 350]]
[[slnc 1400]]

## Domanda 4

Domanda 4, task statement 1.5.
Attenzione: le risposte corrette sono due.
[[slnc 700]]
Per policy, i rimborsi oltre 500 € richiedono approvazione umana. Oggi la regola è nel system prompt, e un audit trova 3 rimborsi su 1.200 oltre soglia processati in automatico. Quali DUE interventi, insieme, garantiscono il rispetto della regola?
[[slnc 700]]
Risposta A. Quando il blocco scatta, passare il caso a escalate_to_human con un riepilogo strutturato (cliente, importo, causa).
[[slnc 350]]
Risposta B. Un hook che intercetta la chiamata a process_refund e la blocca se l'importo supera 500 €.
[[slnc 350]]
Risposta C. Abbassare la soglia scritta nel prompt a 400 €, così anche gli errori di qualche decina di euro restano sotto i 500 €.
[[slnc 350]]
Risposta D. Rafforzare la regola nel prompt, in maiuscolo e con un esempio few-shot di rimborso oltre soglia rifiutato e passato a un umano.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
Le risposte corrette sono la B e la A.
[[slnc 350]]
La A è corretta. Bloccare non basta: il caso va passato a un umano, che non ha la trascrizione e ha bisogno di un handoff completo (ID cliente, importo, causa, azione raccomandata).
[[slnc 350]]
La B è corretta. L'intercettazione della tool call trasforma la regola da probabilistica a deterministica.
[[slnc 350]]
La C è sbagliata. Sposta la soglia ma non cambia il meccanismo: continua a dipendere dal fatto che il modello la rispetti.
[[slnc 350]]
La D è sbagliata. Resta un'istruzione: con soldi in gioco un tasso d'errore basso ma non nullo non è accettabile.
[[slnc 350]]
[[slnc 1400]]

## Domanda 5

Domanda 5, task statement 5.2.
[[slnc 700]]
Un cliente scrive: «Voglio parlare con una persona, adesso». Il suo problema è un cambio di indirizzo che l'agente potrebbe risolvere in un turno. Come deve comportarsi l'agente?
[[slnc 700]]
Risposta A. Passarlo subito a un operatore umano, senza tentare prima di risolvere.
[[slnc 350]]
Risposta B. Valutare il sentiment del messaggio ed escalare solo se è negativo, per non sovraccaricare la coda.
[[slnc 350]]
Risposta C. Proporre prima la soluzione, visto che è semplice, e passarlo a un umano solo se insiste.
[[slnc 350]]
Risposta D. Recuperare prima i dati del cliente e dell'ordine, per preparare un passaggio completo.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. La richiesta esplicita di un umano è un trigger di escalation da onorare immediatamente.
[[slnc 350]]
La B è sbagliata. Il sentiment non è il criterio: conta la richiesta esplicita, che c'è a prescindere dal tono.
[[slnc 350]]
La C è sbagliata. Questo è il comportamento giusto quando il cliente è frustrato ma non ha chiesto un umano. Qui l'ha chiesto esplicitamente.
[[slnc 350]]
La D è sbagliata. La guida indica di onorare la richiesta senza prima avviare un'indagine: il cliente ha già detto cosa vuole.
[[slnc 350]]
[[slnc 1400]]

## Domanda 6

Domanda 6, task statement 5.2.
Attenzione: le risposte corrette sono due.
[[slnc 700]]
Rivedendo i log di una settimana trovi quattro casi che l'agente ha chiuso da solo. In quali DUE non avrebbe dovuto procedere con una propria scelta?
[[slnc 700]]
Risposta A. Sostituzione standard di un prodotto arrivato danneggiato, con foto, per un cliente molto arrabbiato che minacciava una recensione negativa. L'agente ha risolto.
[[slnc 350]]
Risposta B. Un messaggio con quattro ordini e due resi diversi, tutti coperti dalla policy. L'agente ha scomposto le richieste e le ha risolte una per una.
[[slnc 350]]
Risposta C. get_customer ha restituito tre account con lo stesso nome e la stessa città; l'agente ha scelto quello con l'ordine più recente.
[[slnc 350]]
Risposta D. La policy prevede adeguamenti solo al prezzo del proprio sito; il cliente chiedeva quello di un concorrente, e l'agente l'ha concesso.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
Le risposte corrette sono la D e la C.
[[slnc 350]]
La A è sbagliata. Giusto risolvere: il caso rientra nella policy e nelle capacità dell'agente. La frustrazione si riconosce, ma non è di per sé un motivo di escalation.
[[slnc 350]]
La B è sbagliata. Giusto: la complessità non è un trigger di escalation. Lo sono i vuoti di policy, la richiesta di un umano e l'impossibilità di andare avanti.
[[slnc 350]]
La C è corretta. Con più corrispondenze va chiesto un identificativo aggiuntivo, non selezionato un account con un'euristica.
[[slnc 350]]
La D è corretta. Quando la policy è silente sulla richiesta specifica, è un caso di escalation: l'agente non deve inventare la regola.
[[slnc 350]]
[[slnc 1400]]

## Domanda 7

Domanda 7, task statement 1.5.
[[slnc 700]]
La soglia dei 500 € è sia nel system prompt sia in un hook PreToolUse. In 200 conversazioni di test l'hook non è scattato nemmeno una volta: l'agente escala sempre da solo. Il team propone di togliere l'hook perché «non serve». Qual è la valutazione corretta?
[[slnc 700]]
Risposta A. Togliere la regola dal prompt e anche l'hook, lasciando il controllo al backend dei pagamenti, che vede ogni rimborso.
[[slnc 350]]
Risposta B. Sostituire l'hook con tre esempi few-shot di rimborsi oltre soglia rifiutati, più leggeri da mantenere di un hook.
[[slnc 350]]
Risposta C. Tenere l'hook, e testarlo con un caso in cui scatta davvero, ad esempio togliendo la regola dal prompt in un test.
[[slnc 350]]
Risposta D. Togliere l'hook: 200 casi su 200 dimostrano che il prompt basta, e un controllo in meno semplifica la manutenzione.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Sposta il controllo in un sistema che, come la maggior parte dei gestionali, esegue ciò che riceve: la garanzia va messa fra il modello e il tool.
[[slnc 350]]
La B è sbagliata. Prompt al posto di una garanzia: gli esempi migliorano il giudizio, non rendono impossibile la chiamata.
[[slnc 350]]
La C è corretta. È successo davvero costruendo il task: con la regola anche nel prompt, l'hook non scattava mai. Il prompt ha retto in quei 200 casi, non garantisce i successivi: 200 esecuzioni corrette non misurano un tasso d'errore di 3 su 1.200. E un controllo che non viene mai esercitato non è testato: serve un caso (o un test del ciclo che simula la chiamata oltre soglia) in cui l'hook scatta.
[[slnc 350]]
La D è sbagliata. Confonde assenza di errori in un campione piccolo con una garanzia. Con soldi in gioco, un tasso d'errore basso ma non nullo non basta.
[[slnc 350]]
[[slnc 1400]]

## Domanda 8

Domanda 8, task statement 5.2.
[[slnc 700]]
Nei log, l'agente escala al team umano il 18% delle richieste di reso fuori dalla finestra di 30 giorni, classificandole come «policy gap» e suggerendo un'eccezione di cortesia. La policy però è chiara: fuori finestra il reso non si fa. Qual è il primo intervento?
[[slnc 700]]
Risposta A. Un hook che blocca ogni escalation con reason_category='policy_gap', così le eccezioni di cortesia non arrivano agli operatori.
[[slnc 350]]
Risposta B. Addestrare un classificatore sui ticket storici che decide l'escalation al posto del modello, con criteri appresi dai dati.
[[slnc 350]]
Risposta C. Aggiungere ai criteri un esempio few-shot: reso fuori finestra -> la policy copre il caso e dice no, nessuna escalation.
[[slnc 350]]
Risposta D. Escalare solo quando il sentiment del cliente è negativo, così le richieste tranquille vengono chiuse dall'agente.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Bloccherebbe anche i veri vuoti di policy, come l'adeguamento al prezzo di un concorrente: risolve un problema creandone un altro.
[[slnc 350]]
La B è sbagliata. Sovra-ingegnerizzazione: il problema è un confine mal descritto nel prompt, che si corregge con un esempio.
[[slnc 350]]
La C è corretta. È successo davvero con lo scenario «late»: il confine fra «la policy non copre il caso» e «la policy dice no» non era chiaro. Un esempio mirato («ordine consegnato tre mesi fa: spiega la finestra di 30 giorni, nessuna escalation») l'ha corretto al primo tentativo.
[[slnc 350]]
La D è sbagliata. Il sentiment non dice nulla sul fatto che la policy copra o no il caso.
[[slnc 350]]
[[slnc 1400]]

## Domanda 9

Domanda 9, task statement 5.2.
[[slnc 700]]
Un cliente scrive: «Secondo pacco rotto quest'anno, assurdo. Forse dovrei parlare con qualcun altro». Il reso è nella finestra dei 30 giorni e l'agente potrebbe chiuderlo in un turno. Nei log, il 40% di questi messaggi finisce in escalation, e la coda degli operatori è satura. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Un criterio esplicito con due esempi few-shot: a un accenno si offre di risolvere subito; si escala se il cliente lo ribadisce.
[[slnc 350]]
Risposta B. Escalare in automatico ogni messaggio che contiene «parlare con» o «qualcun altro», per non ignorare chi vuole un operatore.
[[slnc 350]]
Risposta C. Un classificatore di sentiment che escala sopra una soglia di negatività, così passano all'umano solo i clienti più arrabbiati.
[[slnc 350]]
Risposta D. Istruire l'agente a escalare solo se il cliente scrive esattamente «voglio un operatore umano», per svuotare la coda.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Un accenno non è una richiesta esplicita (5.2-S3): si riconosce la frustrazione e si offre la soluzione quando il caso è alla portata dell'agente, e si onora la preferenza se viene ribadita.
[[slnc 350]]
La B è sbagliata. Una regola sulle parole chiave scambia l'accenno per una richiesta: è proprio il comportamento che satura la coda.
[[slnc 350]]
La C è sbagliata. Il sentiment misura lo stato d'animo, non la complessità: questi clienti sono arrabbiati ma il loro caso è semplice. Risolve un altro problema, con più costo.
[[slnc 350]]
La D è sbagliata. Sopprime il segnale: un cliente che ribadisce la richiesta con altre parole non verrebbe passato a una persona.
[[slnc 350]]
[[slnc 1400]]

## Domanda 10

Domanda 10, task statement 5.2.
[[slnc 700]]
Per calibrare le escalation il team fa dichiarare al modello una confidenza da 0 a 1 ed escala sotto 0,7. Dopo un mese: il 30% dei casi semplici finisce agli operatori, e 12 richieste fuori policy (adeguamenti ai prezzi dei concorrenti) sono state risolte dall'agente con confidenza 0,9. Qual è la causa più probabile?
[[slnc 700]]
Risposta A. Aggiungere l'analisi del sentiment alla confidenza, ed escalare se uno dei due segnali scatta, per coprire più casi.
[[slnc 350]]
Risposta B. La soglia è troppo bassa: alzarla a 0,85 dopo un mese di dati riporta all'umano i casi fuori policy più incerti.
[[slnc 350]]
Risposta C. La confidenza auto-dichiarata non è un criterio di escalation affidabile: servono criteri espliciti sul caso, con esempi.
[[slnc 350]]
Risposta D. Il modello è troppo piccolo per stimare bene la propria confidenza: con un modello più grande la soglia diventa affidabile.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Combina due indicatori che non misurano la complessità: più escalation inutili, e le eccezioni di policy con cliente cortese restano scoperte.
[[slnc 350]]
La B è sbagliata. Sposta il punto di taglio di un segnale che non misura la cosa giusta: le 12 eccezioni erano a 0,9 e resterebbero all'agente, mentre aumenterebbero i casi semplici escalati.
[[slnc 350]]
La C è corretta. Per l'escalation la confidenza auto-dichiarata è un indicatore inaffidabile (5.2-K3): il modello può essere sicuro proprio quando sbaglia, come nei 12 casi fuori policy a 0,9. I criteri devono descrivere il caso (richiesta di un umano, policy che tace, approvazione necessaria, impossibilità di procedere), non lo stato interno del modello. Contesto diverso: nell'estrazione dati una confidenza per campo può instradare la revisione umana, ma solo dopo una calibrazione su un set etichettato (5.5-S3); qui la soglia 0,7 non è calibrata su nulla e il problema non è di revisione ma di escalation.
[[slnc 350]]
La D è sbagliata. Un modello più grande produce comunque una confidenza non calibrata, e la domanda resta quella sbagliata.
[[slnc 350]]
[[slnc 1400]]

Fine della parte 1 del quiz su support agent escalation.
