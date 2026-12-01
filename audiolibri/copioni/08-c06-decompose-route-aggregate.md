# Concetto 6. Decomporre, instradare, aggregare

Dominio 1, task statement 1.2, 1.3 e 1.6. È l'episodio più lungo della serie, perché qui convergono tre task del repository. La domanda di partenza: decomposizione, instradamento e aggregazione sono davvero passi separati, o restano annegati dentro un unico prompt?

[[slnc 800]]

## Tre passi, tre nature diverse

Prendiamo un messaggio come questo: "voglio sapere tutto sull'UltraBook Pro 14: prezzo, specifiche, recensioni e spedizione". Dentro ci sono quattro domande indipendenti.

Primo passo: decomporre. È un'unica chiamata a Claude, con output strutturato, che restituisce quali domini informativi indipendenti servono per rispondere. Zero, uno o più. Mai forzato a un valore singolo.

Secondo passo: instradare ed eseguire. E qui la sorpresa: questo passo è codice puro, non un altro prompt. Zero domini, zero agenti. Un dominio, un agente. N domini, N agenti eseguiti davvero in parallelo. È una decisione deterministica sulla forma stessa dell'esecuzione.

Terzo passo: aggregare. Di nuovo un'unica chiamata a Claude, sempre la stessa funzione per tutti i casi, che combina zero, uno o N risultati in una risposta coerente. Sintesi vera, non concatenazione di pezzi.

Nota che qui non si usa il tool Agent per delegare. Non serve un'altra chiamata a Claude per decidere a chi delegare: la scelta l'ha già fatta il codice. Bastano N sessioni indipendenti lanciate insieme.

[[slnc 800]]

## Parallelismo vero, non simulato

Come si dimostra che i quattro worker girano davvero in parallelo? Dai log. Le loro chiamate partono con timestamp entro un secondo e mezzo l'una dall'altra.

Un dettaglio tecnico importante: con l'API grezza serve il client asincrono, AsyncAnthropic. Con il client normale, asyncio.gather non produce nessuna concorrenza reale: le chiamate si mettono in fila una dopo l'altra, anche se il codice sembra parallelo.

[[slnc 800]]

## Quanto deve essere piccolo ogni pezzo

Il secondo task affronta lo stesso schema da un'altra angolazione: quanto devono essere granulari i pezzi?

La risposta non è "il più piccoli possibile". Il confine giusto è il punto in cui il giudizio smette di richiedere la comprensione del linguaggio, oppure smette di avere il contesto di cui ha bisogno.

L'esempio è uno screener di candidature, in due versioni, sugli stessi quattro candidati. La versione ottimale decide nel codice se vale la pena continuare dopo il primo controllo. La versione troppo granulare chiama sempre tutti i controlli.

Un candidato a cui mancano tre delle quattro competenze richieste: la versione ottimale si ferma dopo una chiamata. Quella troppo granulare ne fa comunque cinque. Stesso esito finale, cinque volte il costo.

Gli errori della versione troppo granulare sono tre, e vanno saputi riconoscere.

Uno: nessuna uscita anticipata. Il coordinatore fa sempre lo stesso ventaglio fisso di chiamate, che non è instradamento.

Due: un giudizio unico spezzato in due. Esperienza e seniority sono lo stesso giudizio, ma due agenti separati che non si vedono a vicenda. Su un candidato con un titolo di lavoro fuorviante, si sono davvero contraddetti.

Tre: un'aggregazione meccanica, una soglia, delegata a un quinto agente invece che scritta nel codice. E nel test dal vivo quell'agente ha risposto "colloquio" anche se il suo stesso prompt diceva che un grande buco di competenze era squalificante. La soglia affidata a un modello non si è comportata come l'if equivalente.

Un altro dettaglio istruttivo: su un curriculum senza titoli di lavoro, l'agente vincolato a giudicare "in base ai titoli" ha scritto che non poteva valutare. E poi ha prodotto comunque un valore, inventato, perché lo schema lo richiedeva. Uno schema senza una via d'uscita costringe a inventare.

Costo reale sui quattro candidati: ventotto centesimi la versione ottimale, quarantanove quella troppo granulare. Settantacinque per cento in più.

[[slnc 800]]

## Quando a decomporre è il coordinator

Una terza variante sposta la domanda: e se la decomposizione non la decide il nostro codice, ma un coordinator guidato solo dal suo system prompt?

Stesso unico tool generico di delega, due prompt diversi: uno debole e uno forte. Il prompt debole non degenera in mille deleghe, ma frammenta più del necessario. E su due candidati su quattro arriva a una decisione finale diversa: colloquio invece di scarto. Il prompt forte nomina esplicitamente le tre dimensioni da valutare e converge più spesso sulla decisione del codice deterministico. Ma costa un po' di più, non di meno: il prompt più lungo pesa a ogni turno.

[[slnc 800]]

## Selezione: quale pipeline lanciare

Il terzo task cambia ancora domanda. Non come spezzare il lavoro, ma quale pipeline, tra cinque già scritte, lanciare per ciascun curriculum.

Un selector, cioè una chiamata con output strutturato e un enum chiuso generato dal catalogo, legge il curriculum e sceglie una pipeline. Il codice esegue solo quella, si ferma quando l'esito è deciso, e se la scelta era troppo leggera fa escalation completando i controlli mancanti. Il modello sceglie il percorso; soglie, arresto, ripiego e aggregazione restano codice.

Ecco le tre parole da tenere distinte. Il routing decide se proseguire. La decomposizione decide come spezzare il lavoro. La selezione decide quale pipeline intera eseguire.

E una regola: se il controllo è lo stesso per tutti e cambia solo il punto in cui fermarsi, basta il routing nel codice. Un selector sarebbe sovra-ingegnerizzazione. La selezione serve quando input diversi richiedono controlli diversi.

Il risultato dal vivo è stato onesto, e scomodo: dieci chiamate, circa trentadue centesimi, nessun risparmio rispetto alla versione ottimale. Il valore della selezione è l'adattività, non la spesa.

[[slnc 800]]

## Attenzione: "troppo stretta" all'esame

Un'avvertenza di vocabolario. Nella guida d'esame, "decomposizione troppo stretta" non significa granularità eccessiva. Significa copertura incompleta. Nell'item d'esempio, un report su un tema ampio ha tre sottotemi, tutti dedicati alle arti visive: il resto dell'argomento non è mai stato cercato.

Il rimedio di sistema è un ciclo di raffinamento nel coordinator: valuta i buchi di copertura, ridelega solo i buchi, risintetizza su tutto, con un limite di giri.

E per un compito aperto, come scrivere test per un sistema legacy che nessuno conosce, la strategia è mappare, dare priorità, e riscrivere il piano a ogni scoperta. La pipeline fissa resta giusta per i lavori prevedibili.

[[slnc 1000]]

## Riepilogo

Decomporre è una chiamata strutturata, instradare è codice, aggregare è una sintesi vera.
Il parallelismo con l'API grezza richiede il client asincrono.
Il confine dei pezzi è il giudizio: niente giudizi spezzati in due, niente soglie delegate a un modello, sempre un'uscita anticipata.
Routing decide se proseguire, decomposizione come spezzare, selezione quale pipeline.
All'esame, "troppo stretta" vuol dire copertura incompleta.

Riferimenti nel repository: multi_agent_orchestration_parallel, narrow_task_decomposition e dynamic_selection.
