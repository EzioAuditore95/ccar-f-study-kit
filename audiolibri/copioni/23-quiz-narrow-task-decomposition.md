# Quiz: narrow_task_decomposition

<!-- generato da build_quiz.py: non modificare a mano. anchor: task-narrow-decomp -->

Quiz audio sul task narrow task decomposition. 10 domande.
[[slnc 700]]
Screener di candidature hub-and-spoke: stessi 4 candidati attraversano una decomposizione calibrata sulla vera unita' di giudizio e una spinta troppo in fondo su tre confini specifici (routing, split di un giudizio unico, aggregazione delegata a uno spoke). Gli item isolano il criterio per riconoscere ciascun errore nei log. Gli ultimi tre item riguardano la terza variante: la stessa decomposizione decisa da un coordinator dinamico, guidato solo dal proprio system prompt (debole vs forte).
[[slnc 700]]
Per ogni domanda ascolti le quattro risposte, poi c'è una pausa per scegliere. Se ti serve più tempo, metti in pausa il lettore.
[[slnc 1400]]

## Domanda 1

Domanda 1, task statement 1.6.
[[slnc 700]]
Il log di un'esecuzione dello screener hub-and-spoke mostra, per lo stesso candidato: keyword_scanner riporta 1 skill su 4 presenti, eppure il log prosegue con altre quattro chiamate (experience_evaluator, seniority_evaluator, red_flag_detector, score_aggregator) prima di restituire 'reject'. Su 200 candidature/giorno con questo pattern, il costo per candidatura è 5 volte quello necessario. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Addestrare un classificatore che predica l'esito dal curriculum e salti gli spoke quando è sicuro.
[[slnc 350]]
Risposta B. Istruire score_aggregator a rispondere in modo sintetico quando il gap di skill è già evidente.
[[slnc 350]]
Risposta C. Un'uscita anticipata in codice nell'Hub dopo keyword_scanner, quando il gap di skill è già decisivo.
[[slnc 350]]
Risposta D. Ridurre max_tokens sulle quattro chiamate successive, così ogni spoke risponde prima e costa meno.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Sovra-ingegnerizzazione: la stessa decisione è già ricavabile con un if sul risultato di keyword_scanner, senza nuova infrastruttura di training.
[[slnc 350]]
La B è sbagliata. Prompt al posto di una garanzia: non si può «chiedere» a un modello di annullare quattro chiamate già eseguite prima che lui entri in gioco.
[[slnc 350]]
La C è corretta. È la decisione di routing che manca: l'Hub deve decidere quanti spoke servono per QUESTO candidato, non limitarsi a un fan-out fisso su tutti. Una condizione in codice, non un'altra chiamata.
[[slnc 350]]
La D è sbagliata. Risolve un altro problema: abbassa costo e latenza per chiamata, ma non tocca l'overhead strutturale di farle comunque tutte e quattro.
[[slnc 350]]
[[slnc 1400]]

## Domanda 2

Domanda 2, task statement 1.6.
[[slnc 700]]
Nel log dello screener, per lo stesso candidato: experience_evaluator riporta years_meets_minimum: true (8 anni), seniority_evaluator riporta seniority_level: mid (il titolo di lavoro non è mai cambiato). Il quinto spoke deve arbitrare i due giudizi, e su una ri-esecuzione a distanza di una settimana, a parità di input, la decisione finale cambia da 'interview' a 'reject'. Qual è la causa più probabile?
[[slnc 700]]
Risposta A. seniority_evaluator usa un modello poco capace, che si ferma al titolo senza leggere le mansioni svolte.
[[slnc 350]]
Risposta B. Esperienza e seniority sono in due spoke isolati: nessuno vede sia gli anni sia lo scope reale del ruolo.
[[slnc 350]]
Risposta C. Il quinto spoke usa un modello troppo debole per arbitrare due giudizi in conflitto in modo stabile.
[[slnc 350]]
Risposta D. Il prompt di seniority_evaluator non ha few-shot su profili con lo stesso titolo per molti anni.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la B.
[[slnc 350]]
La A è sbagliata. Risolve un altro problema: anche un modello più capace, isolato dagli anni di esperienza, si affiderebbe comunque solo a ciò che riceve: il limite è nel confine dello spoke, non nella sua capacità.
[[slnc 350]]
La B è corretta. Il confine di decomposizione, non un singolo spoke, è la causa strutturale del conflitto: nessuno dei due ha il contesto per giudicare la seniority tenendo conto di entrambi i fatti.
[[slnc 350]]
La C è sbagliata. Sopprime il sintomo (la volatilità della decisione finale) invece della causa: resta comunque un arbitraggio non deterministico su un conflitto che non dovrebbe esistere.
[[slnc 350]]
La D è sbagliata. Prompt al posto di una garanzia: nessun esempio risolve la mancanza strutturale di contesto, dato che lo spoke non vede mai gli anni di esperienza dell'altro spoke.
[[slnc 350]]
[[slnc 1400]]

## Domanda 3

Domanda 3, task statement 1.6.
[[slnc 700]]
score_aggregator riceve sempre lo stesso identico input strutturato (skill trovate/mancanti, anni, seniority, red flag con severità) per lo stesso candidato, ma su due esecuzioni consecutive restituisce prima 'interview' e poi 'strong_match'. Nessun altro spoke è cambiato tra le due esecuzioni. Qual è il primo passo corretto?
[[slnc 700]]
Risposta A. Sostituire score_aggregator con una funzione deterministica nell'Hub, a soglie sui valori strutturati.
[[slnc 350]]
Risposta B. Aggiungere un secondo score_aggregator e far votare i due, scegliendo l'esito più prudente se divergono.
[[slnc 350]]
Risposta C. Impostare temperature=0 sulla chiamata di score_aggregator, così lo stesso input dà lo stesso esito.
[[slnc 350]]
Risposta D. Loggare ogni chiamata di score_aggregator per capire quali candidati generano più variabilità.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Il compito non richiede comprensione del linguaggio naturale, solo logica condizionale su valori già noti: non ha bisogno di un'inferenza del modello, e l'aggregazione appartiene all'Hub.
[[slnc 350]]
La B è sbagliata. Sovra-ingegnerizzazione: raddoppia il costo per mitigare un sintomo, mentre la causa (delegare a un modello un calcolo deterministico) resta intatta.
[[slnc 350]]
La C è sbagliata. Riduce la varianza ma non la elimina, e lascia comunque un giudizio non verificabile offline per un compito che non ne richiede uno.
[[slnc 350]]
La D è sbagliata. Risolve un altro problema: è osservabilità aggiuntiva, utile ma non correttiva, e la causa è già visibile (stesso input, output diverso).
[[slnc 350]]
[[slnc 1400]]

## Domanda 4

Domanda 4, task statement 1.2.
[[slnc 700]]
Uno screener hub-and-spoke ha tre spoke di giudizio. L'aggregazione finale applica soglie su valori già calcolati (almeno 3 skill su 4, nessun red flag 'high') ed è oggi una quarta chiamata a Claude: aggiunge 1,2 s e il 25% del costo per candidatura, e su 200 candidati rieseguiti dà un esito diverso nel 4% dei casi. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Tenerla come spoke con temperature=0 e uno schema di output, per coerenza con gli altri passi.
[[slnc 350]]
Risposta B. Spostarla su un modello più economico, così il costo cala senza toccare la struttura dello screener.
[[slnc 350]]
Risposta C. Aggiungere al prompt dell'aggregatore few-shot con le soglie, così l'esito resta stabile fra i run.
[[slnc 350]]
Risposta D. Implementare l'aggregazione come funzione di codice nell'Hub, con le stesse soglie.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Uniformare «ogni passo è uno spoke» ignora se quel passo richieda un giudizio linguistico; la temperatura a 0 riduce la varianza ma non toglie costo e latenza.
[[slnc 350]]
La B è sbagliata. Risolve un altro problema: abbassa il costo per chiamata, ma lascia la variabilità del 4% e una chiamata che non serve.
[[slnc 350]]
La C è sbagliata. Prompt al posto di una garanzia: gli esempi possono ridurre il 4% ma non azzerarlo, per un calcolo che in codice è esatto.
[[slnc 350]]
La D è corretta. Il passo non richiede comprensione del linguaggio naturale ma solo di combinare giudizi già presi: in codice diventa deterministico, testabile e gratuito. È la divisione di responsabilità hub-and-spoke: routing e aggregazione all'Hub, giudizio genuino agli spoke.
[[slnc 350]]
[[slnc 1400]]

## Domanda 5

Domanda 5, task statement 1.6.
Attenzione: le risposte corrette sono due.
[[slnc 700]]
In uno screener hub-and-spoke a sei spoke, il 18% delle decisioni cambia fra due esecuzioni a parità di input. Quali DUE segnali, osservati nei log, indicano più fortemente che la decomposizione è troppo granulare, piuttosto che un problema di prompt o di scelta del modello? (Scegline due.)
[[slnc 700]]
Risposta A. Uno spoke usa un modello più economico degli altri e restituisce motivazioni più brevi e sintetiche.
[[slnc 350]]
Risposta B. Il numero di spoke è passato da tre a sei in due mesi, con un aumento del costo per candidatura.
[[slnc 350]]
Risposta C. Due spoke giudicano la seniority da input parziali, senza vedersi, e a volte si contraddicono.
[[slnc 350]]
Risposta D. Un passo che applica una soglia a output già strutturati è una chiamata al modello, non codice.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
Le risposte corrette sono la C e la D.
[[slnc 350]]
La A è sbagliata. Non è un segnale di granularità sbagliata: scegliere un modello più piccolo per un compito più semplice è normale, indipendentemente da come sono tracciati i confini.
[[slnc 350]]
La B è sbagliata. Il conteggio da solo non dice nulla: più spoke, ciascuno con un giudizio genuino e indipendente, sono corretti quanto uno solo. Il criterio è il tipo di confine, non il numero.
[[slnc 350]]
La C è corretta. Segnale diretto di un giudizio unico spezzato in due confini che non condividono contesto.
[[slnc 350]]
La D è corretta. Segnale diretto di un confine di spoke messo dove non serve giudizio: un compito meccanico delegato a un'inferenza.
[[slnc 350]]
[[slnc 1400]]

## Domanda 6

Domanda 6, task statement 1.2.
[[slnc 700]]
Un secondo team, ispirandosi allo stesso screener, spezza red_flag_detector in due spoke separati: gap_detector (solo gap di occupazione) e job_hopping_detector (solo cambi di lavoro frequenti). Su un candidato con 5 aziende in 4 anni e un gap di 14 mesi subito prima dell'ultimo impiego, i due spoke restituiscono singolarmente severity: 'low', ma il quadro complessivo è quello di un rischio alto. Qual è la causa più probabile della severità sottostimata?
[[slnc 700]]
Risposta A. Le soglie di severità nei due system prompt sono troppo permissive per segnali di rischio presi da soli.
[[slnc 350]]
Risposta B. Nessuno dei due spoke vede la timeline dell'altro, quindi la correlazione fra gap e job-hopping si perde.
[[slnc 350]]
Risposta C. Il modello dei due spoke è datato e sottovaluta i red flag: uno più recente li peserebbe meglio.
[[slnc 350]]
Risposta D. Manca un terzo spoke che riceva gli output dei due detector e ricalcoli la severità complessiva.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la B.
[[slnc 350]]
La A è sbagliata. Prompt al posto di una garanzia: soglie più severe non farebbero comunque vedere a un solo spoke un segnale che dipende dalla correlazione tra i due fatti.
[[slnc 350]]
La B è corretta. La correlazione tra segnali deboli è un'informazione che vive solo nel contesto condiviso, non nella somma dei due giudizi isolati: la frammentazione l'ha resa invisibile a entrambi.
[[slnc 350]]
La C è sbagliata. Risolve un altro problema: il limite non è la capacità del modello, è che nessuno dei due spoke riceve mai l'informazione raccolta dall'altro.
[[slnc 350]]
La D è sbagliata. Sovra-ingegnerizzazione: aggiunge un altro giro di inferenza per ricostruire un contesto che un red_flag_detector unico, per costruzione, avrebbe già.
[[slnc 350]]
[[slnc 1400]]

## Domanda 7

Domanda 7, task statement 1.6.
[[slnc 700]]
Nel log di un coordinator dinamico (un solo tool generico delegate_to_specialist(focus), nessun catalogo di sotto-agenti fissato in anticipo), lo stesso candidato produce due deleghe con il system prompt A e quattro con il system prompt B, e la decisione finale cambia da 'reject' a 'interview'. Codice, tool disponibili e candidato sono identici in entrambe le esecuzioni. Qual è la causa più probabile?
[[slnc 700]]
Risposta A. Il prompt del coordinator non fissa le dimensioni di decisione del ruolo, quindi le deleghe variano.
[[slnc 350]]
Risposta B. Manca un tool validate_decomposition che controlli il numero di deleghe prima della decisione finale.
[[slnc 350]]
Risposta C. La descrizione di delegate_to_specialist è ambigua e il modello interpreta focus in modi diversi.
[[slnc 350]]
Risposta D. Il modello del coordinator è troppo piccolo per pianificare con costanza un compito a più dimensioni.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. È la sola variabile che cambia tra le due esecuzioni: stesso tool, stesso schema, stesso candidato. Senza quel criterio, numero e contenuto delle deleghe dipendono dal giudizio estemporaneo del modello.
[[slnc 350]]
La B è sbagliata. Sovra-ingegnerizzazione: aggiunge un altro giro di inferenza per un problema che un system prompt scritto meglio risolve già da solo.
[[slnc 350]]
La C è sbagliata. Risolve un altro problema: la descrizione del tool è identica in entrambe le esecuzioni, quindi non è lì che vive la differenza osservata.
[[slnc 350]]
La D è sbagliata. Risolve un altro problema: stesso modello in entrambe le esecuzioni, stesso candidato; la capacità del modello non è la variabile testata.
[[slnc 350]]
[[slnc 1400]]

## Domanda 8

Domanda 8, task statement 1.3.
[[slnc 700]]
Un coordinator delega a specialisti con un solo tool. Con il prompt generico «delega le parti che ritieni utili», su 50 candidati ambigui la decisione coincide con la regola di riferimento del team nel 62% dei casi, e le deleghe variano da 2 a 6. Un prompt che indica le tre dimensioni di giudizio attese e vieta di spezzarle porta la coincidenza all'84%. Quale conclusione è supportata dai dati?
[[slnc 700]]
Risposta A. Il prompt più dettagliato riduce le deleghe superflue, e quindi garantisce un costo per candidato minore.
[[slnc 350]]
Risposta B. Bastavano pochi few-shot di deleghe corrette al posto dei criteri, con lo stesso effetto sul 16% residuo.
[[slnc 350]]
Risposta C. Il criterio andava imposto con output_format sulla risposta finale, che vincola anche come si delega.
[[slnc 350]]
Risposta D. Criteri espliciti nel prompt del coordinator riducono la variabilità, ma non la rendono deterministica.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. I dati misurano la coincidenza con la regola, non il costo: criteri migliori migliorano la qualità della delega, non garantiscono meno chiamate.
[[slnc 350]]
La B è sbagliata. Gli esempi aiutano su casi simili a quelli mostrati; qui serve un criterio generalizzabile (le dimensioni del ruolo), e nessun dato dice che avrebbero inciso sul 16%.
[[slnc 350]]
La C è sbagliata. Meccanismo sbagliato: output_format vincola la FORMA della risposta finale, non il PROCESSO con cui il coordinator decide come decomporre il lavoro.
[[slnc 350]]
La D è corretta. Specificare obiettivi e criteri di qualità guida la delega meglio di un'istruzione generica, e il dato lo mostra (dal 62% all'84%); ma resta un giudizio del modello, non una garanzia: il 16% residuo lo conferma.
[[slnc 350]]
[[slnc 1400]]

## Domanda 9

Domanda 9, task statement 1.3.
[[slnc 700]]
Un coordinator ha un solo tool, delegate_to_specialist(focus), la cui implementazione apre una nuova sessione query() per ogni delega. Su 100 candidati i log mostrano in media 3,4 deleghe, eseguite una dopo l'altra, e 41 s di latenza. Un collega propone di passare a subagenti dichiarati con AgentDefinition «perché quella annidata non è una vera delega». Quale valutazione è corretta?
[[slnc 700]]
Risposta A. Sono due meccanismi legittimi: uno gestito dal motore dell'SDK, l'altro scritto a mano dentro il tool.
[[slnc 350]]
Risposta B. La sessione annidata esegue già le deleghe in parallelo: i 41 s di latenza dipendono solo dal modello.
[[slnc 350]]
Risposta C. Le sessioni query() annidate in un tool non sono supportate dall'SDK e vanno sostituite subito.
[[slnc 350]]
Risposta D. delegate_to_specialist non è un vero tool, perché il suo input è una stringa libera senza schema tipizzato.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Con AgentDefinition la delega è gestita dal motore (esecuzione, notifica di completamento); qui la sessione annidata è invocata a mano dentro un tool custom. È un meccanismo di invocazione diverso, non un'astrazione mancante.
[[slnc 350]]
La B è sbagliata. Contraddetto dal log: le deleghe girano una alla volta, nell'ordine in cui il coordinator le chiede turno per turno, e nulla le rende parallele.
[[slnc 350]]
La C è sbagliata. Feature inesistente come limite: query() è una funzione async come un'altra, richiamabile da dentro l'esecuzione di un tool.
[[slnc 350]]
La D è sbagliata. Falso: ha uno schema JSON come ogni altro tool (un parametro focus di tipo stringa), quindi è un tool a tutti gli effetti.
[[slnc 350]]
[[slnc 1400]]

## Domanda 10

Domanda 10, task statement 1.6.
[[slnc 700]]
Richiesta: "aggiungi test completi a un servizio legacy di 120 moduli senza test". Primo tentativo: una pipeline fissa con un subagente per modulo. Risultato: il 70% dei test generati non gira, perché molti moduli dipendono da un client di database globale non sostituibile nei test. Qual è l'approccio migliore?
[[slnc 700]]
Risposta A. Mappare struttura e dipendenze, partire dai moduli più rischiosi e aggiornare il piano a ogni scoperta.
[[slnc 350]]
Risposta B. Generare tutti i test in una sola chiamata con il contesto completo dei 120 moduli e delle dipendenze.
[[slnc 350]]
Risposta C. Istruire ogni subagente a sostituire il client di database con un mock scritto da lui nei propri test.
[[slnc 350]]
Risposta D. Tenere la pipeline per modulo e aggiungere un retry automatico quando i test generati non girano.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. È un task aperto: i sotto-task giusti emergono da ciò che si scopre (per esempio, introdurre prima un punto d'iniezione per il client di database), e la pipeline fissa fallisce proprio dove la realtà diverge dal piano.
[[slnc 350]]
La B è sbagliata. Diluisce l'attenzione su un contesto enorme e non adatta comunque il piano alla scoperta.
[[slnc 350]]
La C è sbagliata. 120 soluzioni diverse e incoerenti allo stesso problema, scoperto 120 volte da subagenti senza contesto condiviso.
[[slnc 350]]
La D è sbagliata. L'errore è strutturale, non transitorio: ritentare produce lo stesso fallimento.
[[slnc 350]]
[[slnc 1400]]

Fine del quiz su narrow task decomposition.
