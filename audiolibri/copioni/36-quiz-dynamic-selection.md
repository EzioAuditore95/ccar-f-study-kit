# Quiz: dynamic_selection

<!-- generato da build_quiz.py: non modificare a mano. anchor: task-dynamic-selection -->

Quiz audio sul task dynamic selection. 6 domande.
[[slnc 700]]
Lo stesso screener di candidature di narrow_task_decomposition, ma la domanda e' un'altra: non come spezzare il lavoro, bensi' QUALE pipeline, tra cinque gia' scritte, lanciare per ciascun curriculum. Un selector LLM sceglie da un catalogo chiuso; il codice decide quando fermarsi, come ripiegare (fallback, escalation) e come aggregare dichiarando cio' che non e' stato valutato. Gli ultimi item partono da un'esecuzione reale: 10 chiamate, nessun risparmio rispetto al routing in codice.
[[slnc 700]]
Per ogni domanda ascolti le quattro risposte, poi c'è una pausa per scegliere. Se ti serve più tempo, metti in pausa il lettore.
[[slnc 1400]]

## Domanda 1

Domanda 1, task statement 1.6.
[[slnc 700]]
Uno screener esegue sempre tre spoke (skill, seniority, red flag) su 500 candidature al giorno. Dal log: nel 62% dei casi keyword_scanner riporta meno di 2 skill su 4 e l'esito finale è 'reject' comunque. Il team propone di aggiungere un selector LLM che scelga una pipeline per ogni curriculum. Qual è l'intervento più efficace e meno invasivo per eliminare quello spreco?
[[slnc 700]]
Risposta A. Introdurre il selector LLM con cinque pipeline, così ogni curriculum riceve il percorso più adatto.
[[slnc 350]]
Risposta B. Eseguire prima keyword_scanner e fermarsi in codice, con un if sulle skill, se il gap è decisivo.
[[slnc 350]]
Risposta C. Sostituire keyword_scanner con una ricerca di parole chiave in codice, risparmiando quella chiamata.
[[slnc 350]]
Risposta D. Chiedere a red_flag_detector e deep_evaluator di rispondere in breve se le skill sono insufficienti.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la B.
[[slnc 350]]
La A è sbagliata. Sovra-ingegnerizzazione: la selezione dinamica vale quando input diversi richiedono controlli DIVERSI. Qui il controllo è lo stesso e cambia solo il punto in cui fermarsi, che è routing in codice.
[[slnc 350]]
La B è corretta. Il segnale che serve è un numero già prodotto dallo spoke: una soglia in codice basta ed è deterministica e testabile. Un selector aggiungerebbe una chiamata per ogni candidatura per ottenere lo stesso risultato.
[[slnc 350]]
La C è sbagliata. Risolve un altro problema e peggiora la qualità: il giudizio sulle skill non è meccanico (un curriculum può dimostrare 'distributed systems' senza usare quelle parole).
[[slnc 350]]
La D è sbagliata. Prompt al posto di una garanzia: le due chiamate sono comunque pagate (input compreso) e lo spoke non conosce l'esito di keyword_scanner.
[[slnc 350]]
[[slnc 1400]]

## Domanda 2

Domanda 2, task statement 1.6.
[[slnc 700]]
Lo stesso screener gestisce tre popolazioni di candidature: il 45% è lineare e pulito (serve solo skill + seniority), il 20% mostra segnali di rischio evidenti già alla lettura (il rischio va valutato per primo e di solito basta), il 35% è ambiguo. Una pipeline fissa a tre spoke costa 3 chiamate per tutte. Quale disegno sfrutta questa differenza mantenendo il controllo sul comportamento?
[[slnc 700]]
Risposta A. Un catalogo chiuso di pipeline testate dal team, e un selector che sceglie il nome di una di esse.
[[slnc 350]]
Risposta B. La pipeline fissa a tre spoke, con l'istruzione a ogni spoke di essere rapido sui profili semplici.
[[slnc 350]]
Risposta C. Un classificatore addestrato sullo storico che predice l'esito e salta gli spoke quando è sicuro.
[[slnc 350]]
Risposta D. Un coordinator con un solo tool delegate_to_specialist(focus), libero di decidere quante deleghe fare.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. È la selezione dinamica: adattività su QUALE percorso eseguire, senza lasciare al modello la costruzione del percorso. Ogni pipeline resta codice noto e verificabile.
[[slnc 350]]
La B è sbagliata. Prompt al posto di una garanzia: le tre chiamate partono comunque, e il costo è per chiamata, non per quanto il modello si dilunga.
[[slnc 350]]
La C è sbagliata. Sovra-ingegnerizzazione, e cambia il problema: si sostituisce il giudizio con una predizione addestrata invece di scegliere quanto lavoro serve.
[[slnc 350]]
La D è sbagliata. Funziona, ma sposta nel modello anche la decomposizione: la granularità diventa variabile (nel task precedente il prompt debole frammentava) e non c'è nulla di testabile offline.
[[slnc 350]]
[[slnc 1400]]

## Domanda 3

Domanda 3, task statement 4.3.
Attenzione: le risposte corrette sono due.
[[slnc 700]]
Il selector restituisce il nome della pipeline come stringa libera. Nel 3% delle esecuzioni il valore è un nome plausibile ma inesistente ('deep_audit') e lo screener va in KeyError. Quali DUE interventi eliminano il problema alla radice, senza dipendere dalla buona volontà del modello? (Scegline due.)
[[slnc 700]]
Risposta A. Validare la scelta in codice e, se sconosciuta, ripiegare sulla pipeline completa.
[[slnc 350]]
Risposta B. Aggiungere al prompt del selector «usa SOLO i nomi elencati» con l'elenco del catalogo.
[[slnc 350]]
Risposta C. Rieseguire il selector fino a 5 volte finché il nome restituito esiste nel catalogo.
[[slnc 350]]
Risposta D. Dichiarare il campo come enum nello schema, generato dalle chiavi del catalogo.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
Le risposte corrette sono la D e la A.
[[slnc 350]]
La A è corretta. Anche con lo schema una risposta mancante è possibile; il fallback sul percorso più sicuro degrada in costo, non in qualità della decisione.
[[slnc 350]]
La B è sbagliata. Prompt al posto di una garanzia: riduce la frequenza ma non la azzera, ed è proprio il 3% residuo a causare l'errore.
[[slnc 350]]
La C è sbagliata. Maschera il difetto con costo e latenza variabili, e non dà alcuna garanzia: le 5 risposte possono essere tutte sbagliate.
[[slnc 350]]
La D è corretta. Lo schema vincola l'output a valori esistenti, e derivare l'enum dal catalogo evita che i due si disallineino aggiungendo una pipeline.
[[slnc 350]]
[[slnc 1400]]

## Domanda 4

Domanda 4, task statement 1.6.
[[slnc 700]]
In produzione il selector sceglie 'skills_triage' (solo skill) per l'8% delle candidature, convinto che manchino skill, ma keyword_scanner le trova tutte e 4. A quel punto la pipeline non ha un giudizio di seniority e l'aggregazione va in errore. Qual è il comportamento corretto dell'esecutore?
[[slnc 700]]
Risposta A. Rilevare che l'esito non è decidibile, eseguire gli spoke mancanti e segnalare l'escalation.
[[slnc 350]]
Risposta B. Togliere il selector ed eseguire full_screening per ogni candidatura, eliminando il caso alla radice.
[[slnc 350]]
Risposta C. Restituire 'interview' come esito predefinito, dato che keyword_scanner ha trovato tutte e 4 le skill.
[[slnc 350]]
Risposta D. Rieseguire il selector con un prompt più dettagliato finché sceglie una pipeline con la seniority.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Una selezione sbagliata deve costare chiamate in più, non una decisione sbagliata. L'escalation è codice deterministico e rende il difetto visibile e misurabile.
[[slnc 350]]
La B è sbagliata. Risolve il caso ma elimina il risparmio per le altre candidature: l'escalation costa solo quando serve.
[[slnc 350]]
La C è sbagliata. Sopprime il segnale: si decide senza il giudizio che la pipeline ha saltato, e la decisione sembra completa senza esserlo.
[[slnc 350]]
La D è sbagliata. Prompt al posto di una garanzia: nessuna selezione è perfetta, e il sistema deve restare corretto anche quando sbaglia.
[[slnc 350]]
[[slnc 1400]]

## Domanda 5

Domanda 5, task statement 1.4.
[[slnc 700]]
Dopo tre settimane, un audit trova che il 9% dei candidati classificati 'strong_match' aveva date di certificazione impossibili. Il log mostra che per tutti era stata scelta 'skills_seniority', che salta red_flag_detector. Il team propone di aggiungere al prompt del selector 'non saltare mai i red flag per candidati molto forti'. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Aggiungere la frase proposta al prompt del selector e verificarla su un campione di 50 curriculum.
[[slnc 350]]
Risposta B. Imporre in codice che 'strong_match' richieda i red flag valutati, e dichiarare gli spoke saltati.
[[slnc 350]]
Risposta C. Far restituire al selector una confidenza e saltare i red flag solo quando questa supera il 90%.
[[slnc 350]]
Risposta D. Eliminare 'skills_seniority' dal catalogo, lasciando solo pipeline che includono red_flag_detector.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la B.
[[slnc 350]]
La A è sbagliata. Prompt al posto di una garanzia: nessun campione dimostra che la regola regga su tutti i curriculum futuri.
[[slnc 350]]
La B è corretta. È una garanzia programmatica sul punto in cui il costo di un errore è alto (senza red flag il massimo è 'interview'), e un campo 'not_assessed' rende esplicito ciò che non è stato verificato.
[[slnc 350]]
La C è sbagliata. L'autodichiarazione del modello non è una prova: la confidenza alta è proprio il caso in cui il rischio non viene guardato.
[[slnc 350]]
La D è sbagliata. Sovra-correzione: azzera il risparmio per il 45% di profili puliti per correggere un errore che è di enforcement, non di catalogo.
[[slnc 350]]
[[slnc 1400]]

## Domanda 6

Domanda 6, task statement 1.6.
[[slnc 700]]
Eseguendo il codice su 4 candidati: la selezione dinamica ha fatto 10 chiamate (4 del selector + 6 di spoke), contro 12 di una pipeline sempre completa e 10 di optimal.py, che esegue prima le skill e si ferma per codice. Un collega propone di adottare la selezione «perché dimezza il costo». Quale conclusione è supportata dai dati?
[[slnc 700]]
Risposta A. La selezione non serve, perché su questi dati non costa meno di optimal.py e aggiunge una chiamata.
[[slnc 350]]
Risposta B. Passando il selector a un modello più grande scenderebbero le chiamate di spoke, e quindi il costo.
[[slnc 350]]
Risposta C. Rispetto a optimal.py non c'è risparmio (10 contro 10); il vantaggio è l'adattività, non il costo.
[[slnc 350]]
Risposta D. Il costo si dimezza: le chiamate di spoke passano da 12 a 6, e il selector è un passo leggero.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Il costo non è l'unico criterio: la selezione cambia COSA viene verificato per ciascun input, e il campione di 4 è troppo piccolo per concludere sul costo.
[[slnc 350]]
La B è sbagliata. Risolve un altro problema: un modello più grande non cambia il numero di chiamate del selector e aumenta il costo di ognuna.
[[slnc 350]]
La C è corretta. Il confronto va fatto con l'alternativa più vicina: contare solo le 6 chiamate di spoke ignora le 4 del selector, che sono costo reale. Il valore della selezione (un candidato a rischio evidente scartato senza passare dalle skill) cresce con più pipeline e input più eterogenei.
[[slnc 350]]
La D è sbagliata. Conta solo una parte della spesa: il selector è una chiamata in più per ogni candidatura e legge l'intero curriculum.
[[slnc 350]]
[[slnc 1400]]

Fine del quiz su dynamic selection.
