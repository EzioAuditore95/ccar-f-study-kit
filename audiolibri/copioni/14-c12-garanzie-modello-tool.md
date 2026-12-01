# Concetto 12. Garanzie fra il modello e i tool

Dominio 1, task statement 1.4 e 1.5; dominio 2, task statement 2.1 e 2.2; e il 5.2. L'idea in una frase: le regole che devono valere non si chiedono al modello. Si mettono nel punto in cui la chiamata al tool parte, o nel punto in cui il risultato torna.

[[slnc 800]]

## L'agente di supporto

Il task support_agent_escalation costruisce un agente di supporto clienti con quattro tool: get_customer, lookup_order, process_refund ed escalate_to_human.

Tre regole vivono nel codice, tra il modello e i tool.

Uno: nessuna operazione sugli ordini prima di aver verificato il cliente.
Due: nessun rimborso oltre cinquecento euro senza un umano.
Tre: le date vengono normalizzate prima che il modello le legga.

[[slnc 800]]

## I punti d'aggancio

Nell'Agent SDK il motore offre due punti d'aggancio.

Un hook PreToolUse gira prima che il tool venga eseguito. Può rispondere deny, con un motivo. Il modello riceve il motivo e può reagire, per esempio facendo escalation.

Un hook PostToolUse gira dopo, e può sostituire l'output del tool prima che il modello lo veda. È lì che si normalizzano le date.

Con l'API grezza gli stessi punti esistono nel tuo ciclo: subito prima e subito dopo la funzione che esegue il tool. Stessa logica, scritta a mano.

[[slnc 800]]

## Cosa è successo dal vivo

Un rimborso di settecentoquaranta euro: process_refund viene bloccato dall'hook, e l'agente passa a escalate_to_human con un handoff completo, cioè un riassunto che permette all'operatore umano di non rifare domande.

Un cliente che dà solo il nome, e ci sono due omonimi: l'agente chiede l'email, non sceglie a caso.

"Voglio parlare con una persona": escalation immediata, prima di qualunque verifica. La richiesta esplicita di un umano si rispetta subito.

Due richieste nello stesso messaggio: entrambe gestite. E un errore transitorio ritentato una volta.

E il caso più istruttivo: senza l'hook delle date, la data di consegna arriva come timestamp Unix, un numero. Il modello la converte da solo e dice "primo ottobre". La data giusta era il tre. Un errore sicuro di sé, che nessuno avrebbe notato. Con l'hook PostToolUse il modello riceve già la data leggibile.

[[slnc 800]]

## Errori strutturati

Gli errori dei tool, in questo task, non sono stringhe generiche. Sono strutturati, con una categoria: transitorio, di validazione, di business, di permesso. Un flag che dice se ha senso ritentare, isRetryable. E un messaggio da mostrare al cliente.

Con questa struttura il modello sa cosa fare. Un errore transitorio si ritenta. Un errore di business, come "ordine non rimborsabile", no: si spiega al cliente. Un errore di permesso si porta a un umano.

E un dettaglio che l'esame verifica: un risultato vuoto valido non è un errore. "Nessun ordine trovato per questo cliente" è una risposta, non un guasto. Confondere i due casi, in un senso o nell'altro, è la famiglia che sopprime il segnale.

[[slnc 800]]

## Due tool simili

search_customers e get_customer sembrano fare la stessa cosa. La differenza sta nella descrizione: solo il secondo verifica l'identità. Ed è la descrizione a far scegliere al modello quello giusto nel momento giusto. Due tool simili si distinguono per descrizione, e se la confusione persiste, si rinominano.

[[slnc 800]]

## Due lezioni emerse costruendo il task

La prima. Con la regola dei cinquecento euro scritta anche nel prompt, l'hook non scattava mai. Il blocco c'era, ma non si vedeva: il modello obbediva al prompt e l'hook non veniva mai messo alla prova. Ora la regola vive solo nel codice. Con un'opzione per disattivare gli hook, la regola torna nel prompt, per confrontare i due comportamenti.

La seconda. Un reso fuori dalla finestra consentita veniva mandato in escalation come "vuoto di policy". Ma la policy copre benissimo quel caso: la risposta è semplicemente no. Un solo esempio few-shot, "la policy copre questo caso e la risposta è no", ha corretto il confine. Ecco un caso in cui il few-shot è la leva giusta: un confine di giudizio, non una regola da imporre.

[[slnc 1000]]

## Riepilogo

Le regole che devono valere vivono tra il modello e i tool: PreToolUse per bloccare, PostToolUse per normalizzare. Con l'API grezza, prima e dopo l'esecuzione nel tuo ciclo.
Escalation con handoff completo; richiesta esplicita di un umano rispettata subito; con due omonimi si chiede, non si indovina.
Errori strutturati con categoria e isRetryable; un risultato vuoto non è un errore.
Few-shot per i confini di giudizio, hook per le regole.

Riferimenti nel repository: support_agent_escalation, con agent e agent_raw_api.
