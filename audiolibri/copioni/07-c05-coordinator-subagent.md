# Concetto 5. Il pattern coordinator e subagenti

Dominio 1, task statement 1.2 e 1.3. Quando un solo agente deve conoscere troppe regole insieme, si scompone il problema su due livelli.

[[slnc 800]]

## Due livelli

Al primo livello c'è il coordinator. Legge il ticket grezzo e decide una cosa sola: a chi delegarlo. Non decide l'azione. E soprattutto, nel suo prompt non ci sono le regole delle singole categorie.

Al secondo livello ci sono i subagenti, uno per area: fatturazione, tecnico, account, generale. Ognuno ha un prompt dedicato e soltanto due o tre tool. Il subagente scelto riceve il ticket e decide l'azione vera, con un contesto molto più mirato.

Il vantaggio è il contesto. Un agente unico con tutte le regole e tutti i tool si confonde: più regole ha davanti, più è facile che applichi quella sbagliata. Ogni subagente invece vede solo il proprio pezzo di mondo.

Questa forma si chiama anche hub-and-spoke: un mozzo al centro, i raggi intorno. Tutta la comunicazione passa dal centro: i subagenti non parlano tra loro.

[[slnc 800]]

## La delega con l'Agent SDK

Nell'Agent SDK un subagente si definisce con AgentDefinition: un nome, una descrizione, un prompt, una lista di tool. La delega avviene attraverso un tool built-in, Agent, che il coordinator chiama. Il motore esegue il subagente in modo asincrono, come un'attività in background, e notifica il coordinator quando ha finito.

Perché il coordinator possa delegare, il tool di delega deve essere tra quelli approvati. È la formula della guida: "allowedTools deve includere Task", dal vecchio nome del tool.

E un punto che l'esame verifica: il subagente non eredita la conversazione del coordinator. Riceve solo quello che il coordinator gli scrive nel messaggio di delega. Se un'informazione serve al subagente, va passata esplicitamente.

[[slnc 800]]

## Il problema del bypass

Ora il punto più delicato. Nell'SDK, il server MCP con i tool azione è una proprietà dell'intera sessione, non del singolo subagente. Quindi quei tool restano visibili anche al coordinator.

Che cosa significa? Che il coordinator può saltare la delega e chiamare direttamente un tool azione, per esempio fare lui l'escalation. Anche se il suo prompt glielo vieta.

E qui torna una regola che sentirai in tutta la serie: un divieto scritto solo in linguaggio naturale non è un controllo. Serve un controllo nel codice.

Nell'SDK questo controllo è un callback, can_use_tool, che il motore chiama prima di ogni uso di tool. Il callback riceve un contesto con un campo agent_id. Se agent_id è vuoto, la chiamata viene dal coordinator; se è valorizzato, viene da un subagente. Basta negare i tool azione quando agent_id è vuoto, e il bypass diventa impossibile.

[[slnc 800]]

## Lo stesso pattern con l'API grezza

Con l'API grezza il pattern diventa un ciclo agentico dentro un altro.

Il coordinator riceve soltanto quattro tool di delega, uno per subagente. Sono tool "vuoti": non serve nemmeno passargli il testo del ticket, perché quello lo tiene già il nostro codice. Quando il coordinator sceglie un tool di delega, è il nostro codice a fare una seconda chiamata, sincrona e indipendente, al subagente giusto, con il suo prompt e i suoi tool.

E qui il problema del bypass non si presenta proprio. Nella sua chiamata il coordinator riceve solo i quattro tool di delega: gli otto tool azione non compaiono mai nella sua lista. Non può chiamarli, per costruzione.

È un'asimmetria interessante tra le due versioni: nell'SDK serve un controllo in più, nell'API grezza la garanzia viene dalla struttura stessa.

[[slnc 800]]

## Osservato dal vivo

Eseguendo lo script più volte, è emerso un comportamento istruttivo. Con un modello piccolo come coordinator, Haiku, il recupero da un bypass negato era inaffidabile. A volte il coordinator ripeteva la stessa chiamata sbagliata. Altre volte si arrendeva, scrivendo un testo rassicurante come "ho instradato il ticket", senza aver mai chiamato davvero il tool di delega.

È l'anti-pattern del primo episodio, il testo dell'assistente preso come segnale di completamento, visto dal vivo. La soluzione adottata: un modello più capace, Sonnet, per il coordinator, che deve ragionare sulla delega; Haiku sui subagenti, che hanno compiti stretti.

[[slnc 1000]]

## Riepilogo

Il coordinator decide solo a chi delegare; i subagenti, con prompt e tool ristretti, decidono l'azione.
I subagenti non ereditano il contesto: ricevono solo ciò che il coordinator passa.
Nell'SDK i tool della sessione sono visibili anche al coordinator: il divieto nel prompt non basta, serve can_use_tool con agent_id.
Nell'API grezza il coordinator vede solo i tool di delega, quindi il bypass è impossibile per costruzione.
Il testo "ho fatto" non è una prova che sia stato fatto.

Riferimenti nel repository: coordinator_agent_basic, con main e main_raw_api.
