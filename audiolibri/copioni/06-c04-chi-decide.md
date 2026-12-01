# Concetto 4. Chi decide: routing o model-driven

Dominio 1, task statement 1.1. Stesso ticket di supporto, due filosofie opposte su chi ha l'ultima parola sull'azione.

[[slnc 800]]

## Il centralino e l'operatore

Pensa a due modi di gestire le chiamate in un servizio clienti.

Nel primo c'è un centralino con uno script fisso: se il cliente dice X, premi uno; se dice Y, premi due. Prevedibile, verificabile, ma rigido.

Nel secondo c'è un operatore esperto che ascolta il problema e decide lui come instradarlo. Flessibile, gestisce le eccezioni, ma non è detto che due operatori decidano allo stesso modo.

Nei sistemi con Claude esistono esattamente queste due architetture.

[[slnc 800]]

## Il pattern routing

Nel routing, Claude classifica soltanto. Legge il ticket e restituisce, con output strutturato, tre valori: categoria, urgenza, sentiment. Fine del suo lavoro.

A decidere l'azione finale è un albero di decisione scritto in anticipo nel codice. Una serie di if ed elif: se fatturazione, urgenza alta e sentiment negativo, allora escalation al responsabile fatturazione. E così via.

Questo albero ha una proprietà preziosa: non chiama mai Claude. Si può testare in totale isolamento, con classificazioni scritte a mano, senza costi e senza variabilità.

[[slnc 800]]

## Il pattern model-driven

Nel model-driven, Claude riceve il testo grezzo del ticket e sceglie lui stesso l'azione. Ha a disposizione otto tool, uno per ogni azione possibile, e ne chiama uno.

Nota una cosa sottile: qui il tool scelto non serve a recuperare un dato esterno. Il tool è la decisione. Chiamare escalate_to_billing_lead significa decidere di fare escalation.

[[slnc 800]]

## Il confronto, punto per punto

Determinismo. Nel routing è totale: stessa classificazione, stessa azione, sempre. Nel model-driven non è garantito: la scelta può variare tra un'esecuzione e l'altra.

Testabilità offline. Nel routing sì, senza mai chiamare Claude. Nel model-driven no: la logica vive dentro il modello, e per testarla bisogna chiamarlo.

Quando conviene. Il routing conviene quando le regole sono note, stabili, e devono restare verificabili da un revisore, magari per motivi di conformità. Il model-driven conviene quando le combinazioni e le eccezioni sono troppe perché un albero resti gestibile.

[[slnc 800]]

## Come lo riconosci all'esame

Le domande su questo tema raramente usano le parole routing e model-driven. Ti descrivono un sintomo.

Se lo scenario parla di regole di business che devono essere applicate sempre allo stesso modo, di audit, di conformità, di decisioni che devono essere spiegabili, la direzione è spostare la decisione nel codice. Il modello classifica, il codice decide.

Se invece lo scenario mostra un albero di regole esploso, pieno di eccezioni che nessuno riesce più a mantenere, e i casi reali sono molto vari, la direzione è lasciare più spazio al modello, con buoni tool e buone descrizioni.

E una combinazione frequente: il modello classifica, ma la classificazione resta un input, non un ordine. Nel repository le stesse otto azioni esistono in entrambe le versioni, con gli stessi nomi e le stesse condizioni: cambia solo chi decide, non lo spazio delle decisioni. È questo che rende i due approcci confrontabili ticket per ticket.

[[slnc 1000]]

## Riepilogo

Routing: Claude classifica, un albero nel codice decide. Deterministico, testabile senza il modello, adatto a regole stabili e auditabili.
Model-driven: Claude sceglie l'azione chiamando un tool, e il tool è la decisione. Flessibile, ma non deterministico e testabile solo chiamando il modello.
La scelta dipende da quanto le regole sono stabili, e da quanto devono essere garantite.

Riferimenti nel repository: decision_making, con decision_tree e model_driven_example.
