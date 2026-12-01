# Quiz: ci_code_review (2 di 2)

<!-- generato da build_quiz.py: non modificare a mano. anchor: task-ci-review -->

Quiz audio sul task ci code review, parte 2 di 2: domande da 10 a 17.
[[slnc 700]]

[[slnc 700]]

[[slnc 1400]]

## Domanda 10

Domanda 10, task statement 4.2.
[[slnc 700]]
La review di una pipeline viene pubblicata come commento Markdown (nessuno schema JSON: la piattaforma mostra solo testo). Su 50 review, il 38% dei finding non ha la posizione o la correzione proposta, anche se il prompt dice "includi sempre file:riga, severità, problema e correzione". Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Aggiungere al prompt 2-3 esempi completi di finding nel formato atteso, con tutti i campi richiesti.
[[slnc 350]]
Risposta B. Passare a un modello più grande, che segue con più costanza istruzioni di formato articolate.
[[slnc 350]]
Risposta C. Ripetere l'istruzione sul formato in maiuscolo alla fine del prompt, dove pesa di più sull'output generato.
[[slnc 350]]
Risposta D. Scartare con una regex i finding senza file:riga, così sulla PR arrivano solo quelli completi.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Per la coerenza del formato, mostrare funziona molto meglio che descrivere: il modello copia la struttura degli esempi.
[[slnc 350]]
La B è sbagliata. Costa di più senza agire sulla causa: il modello non ha un esempio del formato da imitare.
[[slnc 350]]
La C è sbagliata. Prompt al posto di un meccanismo più efficace: l'istruzione c'è già, e ripeterla non mostra cosa produrre.
[[slnc 350]]
La D è sbagliata. Sopprime il segnale: butta via finding magari corretti invece di farli arrivare completi.
[[slnc 350]]
[[slnc 1400]]

## Domanda 11

Domanda 11, task statement 4.2.
[[slnc 700]]
Il 42% dei finding di una review automatica viene scartato dagli sviluppatori; tre quarti degli scarti sono except KeyError: return None dentro lookup opzionali, documentati come tali. I criteri dicono già "non segnalare la gestione degli errori intenzionale". Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Aggiungere ai criteri «be conservative and only report high-confidence findings» per ridurre gli scarti del team.
[[slnc 350]]
Risposta B. Esempi a coppie: except KeyError in un lookup opzionale (accettabile) contro except Exception: pass su un addebito.
[[slnc 350]]
Risposta C. Pubblicare solo i finding con confidenza auto-dichiarata sopra 0,9, così i casi dubbi restano fuori dalla PR.
[[slnc 350]]
Risposta D. Disattivare la categoria correctness finché gli scarti non scendono, per recuperare la fiducia degli sviluppatori.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la B.
[[slnc 350]]
La A è sbagliata. È l'istruzione vaga che la guida cita come inefficace: non dice cosa sia alta confidenza per questo team.
[[slnc 350]]
La B è corretta. Il criterio esiste ma il modello non lo applica a questo pattern: gli esempi a coppie, ciascuno con il suo perché, mostrano dove passa il confine e danno un ragionamento da generalizzare.
[[slnc 350]]
La C è sbagliata. La confidenza per finding serve a instradare i casi incerti alla revisione umana, dopo una calibrazione su un set etichettato (4.6-S3, 5.5-S3). Usata come filtro non calibrato e al posto del criterio, non corregge il pattern: i falsi positivi su except KeyError possono arrivare con confidenza alta.
[[slnc 350]]
La D è sbagliata. Spegne anche i veri positivi della categoria: il rumore è concentrato su un solo pattern, che si può correggere direttamente.
[[slnc 350]]
[[slnc 1400]]

## Domanda 12

Domanda 12, task statement 4.4.
[[slnc 700]]
Gli sviluppatori scartano il 30% dei finding di una review automatica. Il team vuole sapere quali criteri riscrivere, ma i finding scartati sono testo libero eterogeneo e nessuno riesce a raggrupparli. Qual è il primo passo?
[[slnc 700]]
Risposta A. Far spiegare a una seconda istanza di Claude il motivo di ogni scarto, per avere una diagnosi per finding.
[[slnc 350]]
Risposta B. Rilanciare la review della stessa PR passando i finding scartati come feedback, perché il modello li eviti.
[[slnc 350]]
Risposta C. Aggiungere allo schema dei finding un campo detected_pattern e contare gli scarti per pattern.
[[slnc 350]]
Risposta D. Abbassare di un livello la severità di tutti i finding, così quelli scartati pesano meno sulla PR.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Sovra-ingegnerizzazione: produce altro testo libero da analizzare, invece di un dato aggregabile.
[[slnc 350]]
La B è sbagliata. Corregge una PR alla volta, non i criteri: il prossimo pattern rumoroso tornerà nella PR successiva.
[[slnc 350]]
La C è corretta. Il campo (per esempio bare_except, float_money) rende misurabile quale costrutto produce i falsi positivi, e quindi quale criterio riscrivere.
[[slnc 350]]
La D è sbagliata. Sopprime il segnale in modo uniforme: non distingue i criteri rumorosi da quelli accurati.
[[slnc 350]]
[[slnc 1400]]

## Domanda 13

Domanda 13, task statement 4.2.
[[slnc 700]]
La CI genera test per le funzioni modificate in ogni PR. Il prompt dice già «copri tutti i branch e i casi limite». Sulle ultime 200 funzioni la copertura per riga dei test generati è dell'88%, ma quella per branch è del 41%: i rami else e i percorsi d'eccezione restano quasi sempre scoperti. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Passare nel contesto i file di test già esistenti per ogni funzione, così Claude vede cosa è coperto e non duplica i casi già presenti nella suite.
[[slnc 350]]
Risposta B. Aggiungere un gate di CI che fa fallire il job sotto l'80% di copertura per branch, così le PR con test insufficienti non vengono unite.
[[slnc 350]]
Risposta C. Riscrivere l'istruzione in maiuscolo e in cima al prompt, «COPRI OGNI BRANCH, COMPRESI ELSE ED ECCEZIONI», così da darle più peso rispetto al resto.
[[slnc 350]]
Risposta D. Aggiungere al prompt due o tre esempi: una funzione con if/else e un'eccezione, e un test per ciascun ramo con il ramo coperto.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Risolve un altro problema, i test duplicati. Qui i rami scoperti non sono coperti né dai test vecchi né da quelli nuovi.
[[slnc 350]]
La B è sbagliata. Rende visibile il problema ma non lo risolve: il generatore continua a produrre gli stessi test, e le PR restano bloccate.
[[slnc 350]]
La C è sbagliata. Più enfasi sulla stessa istruzione generica: dice cosa fare ma non mostra come, che è proprio ciò che manca al modello.
[[slnc 350]]
La D è corretta. L'istruzione c'è già e non basta: gli esempi mostrano come si traduce in test un caso ambiguo come la copertura per branch, e il modello generalizza il giudizio a funzioni nuove (4.2-K2).
[[slnc 350]]
[[slnc 1400]]

## Domanda 14

Domanda 14, task statement 4.6.
Attenzione: le risposte corrette sono due.
[[slnc 700]]
La review automatica produce circa 120 finding a settimana, con il 25% di falsi positivi. Tutti vengono pubblicati come commenti sulla PR, mentre il team ha tempo per controllare a mano solo 30 finding a settimana. I criteri per categoria sono già espliciti. Quali DUE interventi instradano bene i finding fra pubblicazione diretta e revisione umana? (Scegline due.)
[[slnc 700]]
Risposta A. Una passata di verifica in cui il modello dichiara una confidenza per ogni finding; quelli sotto soglia vanno alla revisione umana.
[[slnc 350]]
Risposta B. Sostituire i criteri per categoria con la regola «pubblica solo i finding con confidenza dichiarata superiore a 0,8», più semplice da mantenere.
[[slnc 350]]
Risposta C. Scegliere la soglia confrontando le confidenze con 300 finding passati già etichettati dal team come validi o falsi positivi.
[[slnc 350]]
Risposta D. Fissare la soglia a 0,7, scelta dal tech lead in base all'esperienza, e scartare senza revisione i finding sotto quel valore per ridurre il rumore.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
Le risposte corrette sono la A e la C.
[[slnc 350]]
La A è corretta. La confidenza dichiarata per finding serve a instradare: i finding sicuri si pubblicano, quelli incerti passano da una persona (4.6-S3). Non sostituisce i criteri, che restano.
[[slnc 350]]
La B è sbagliata. Usa la confidenza al posto dei criteri: il modello non sa cosa sia rilevante per il team, e i criteri espliciti sono ciò che migliora davvero la precisione (4.1).
[[slnc 350]]
La C è corretta. Senza calibrazione non si sa quanto valga «0,8»: il set etichettato dice a quale soglia corrisponde la precisione voluta, e quanti finding finiranno ai 30 slot di revisione.
[[slnc 350]]
La D è sbagliata. Soglia mai confrontata con dati etichettati: la confidenza non calibrata è spesso alta proprio sugli errori. E scartare senza revisione sopprime anche i veri positivi incerti.
[[slnc 350]]
[[slnc 1400]]

## Domanda 15

Domanda 15, task statement 4.1.
[[slnc 700]]
La dashboard della review automatica mostra un solo numero: il 71% dei finding è accettato dagli sviluppatori, contro l'85% di tre mesi fa. Nello stesso periodo il tempo medio di risposta ai finding è passato da 1 a 4 giorni, e molti vengono chiusi senza leggerli. Il team ha aggiunto due categorie nuove, «naming» e «documentazione». Qual è il primo intervento?
[[slnc 700]]
Risposta A. Aggiungere al prompt «sii conservativo e segnala solo i problemi ad alta confidenza», così da riportare la precisione complessiva verso l'85%.
[[slnc 350]]
Risposta B. Misurare la precisione per categoria e disattivare per ora quelle con molti falsi positivi, mentre se ne riscrivono i criteri.
[[slnc 350]]
Risposta C. Passare a un modello più grande per la review, perché la caduta di precisione coincide con l'aumento delle categorie da gestire nella stessa passata.
[[slnc 350]]
Risposta D. Sospendere del tutto la review automatica per due settimane, finché il team non ha rivisto i criteri di tutte le categorie, nuove e vecchie.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la B.
[[slnc 350]]
La A è sbagliata. Istruzione generica che la guida cita come inefficace: non dice quali finding siano rilevanti, e riduce anche quelli validi.
[[slnc 350]]
La B è corretta. Il dato aggregato nasconde dove sta il rumore. Misurato per categoria, si vede quali categorie erodono la fiducia anche in quelle accurate; spegnerle temporaneamente la ripristina mentre si correggono i criteri (4.1-K3, 4.1-S2).
[[slnc 350]]
La C è sbagliata. Ipotesi non verificata e costosa: senza dati per categoria non si sa se il problema sia la capacità del modello o, più probabilmente, i criteri delle categorie nuove.
[[slnc 350]]
La D è sbagliata. Spegne anche le categorie accurate, come sicurezza e correttezza: si perde il valore del sistema per colpa di una parte che non è stata nemmeno identificata.
[[slnc 350]]
[[slnc 1400]]

## Domanda 16

Domanda 16, task statement 1.6.
[[slnc 700]]
La review automatica analizza PR da 20-30 file con un'unica chiamata che riceve l'intero diff. Sulle ultime 40 PR, l'81% dei finding riguarda i primi 8 file del diff, e due bug di contratto fra api/orders.py e worker/billing.py non sono stati segnalati. Le PR hanno sempre la stessa struttura e il team vuole un processo prevedibile e ripetibile. Quale decomposizione scegli?
[[slnc 700]]
Risposta A. Tenere la chiamata unica e passare a un modello con una finestra di contesto più ampia, così tutti i file entrano senza tagli.
[[slnc 350]]
Risposta B. Una passata per file, eseguite in parallelo, e un'unione in codice dei loro finding, senza altre chiamate al modello.
[[slnc 350]]
Risposta C. Una catena fissa: una passata per ogni file sui problemi locali, poi una passata d'integrazione sui flussi fra i file.
[[slnc 350]]
Risposta D. Un coordinator che legge il diff e decide per ogni PR quali sotto-analisi lanciare, in base a ciò che trova nei primi file.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Sbagliata: risolve un altro problema. Il diff entra già tutto: non c'è troncamento. Il difetto è l'attenzione diluita su 30 file, che una finestra più grande non corregge.
[[slnc 350]]
La B è sbagliata. Sbagliata a metà. Le passate per file risolvono i problemi locali, ma nessuna vede i flussi fra api/orders.py e worker/billing.py: i bug di contratto continuerebbero a sfuggire. Manca la passata d'integrazione.
[[slnc 350]]
La C è corretta. È il prompt chaining (1.6-K2): passi sequenziali e sempre uguali, ognuno con un focus stretto. Le passate per file evitano che l'attenzione si concentri sui primi file; quella d'integrazione cerca i bug di contratto. Per una review prevedibile, una catena fissa è il pattern giusto.
[[slnc 350]]
La D è sbagliata. Sbagliata: pattern sbagliato per il caso. La decomposizione adattiva serve alle indagini aperte. Qui le PR hanno sempre la stessa struttura, e il team vuole un processo ripetibile: un piano deciso dal modello a ogni PR varia da un'esecuzione all'altra.
[[slnc 350]]
[[slnc 1400]]

## Domanda 17

Domanda 17, task statement 4.1.
[[slnc 700]]
La review automatica ha una precisione del 58%. Per ridurre il rumore il team aggiunge al prompt «be conservative and only report high-confidence findings». Dopo due settimane i finding sono calati del 35%, la precisione è salita solo al 61% e sono state segnalate due SQL injection reali in meno. Oltre a quella frase, il prompt dice soltanto «segnala i problemi importanti». Qual è il passo successivo più efficace?
[[slnc 700]]
Risposta A. Tenere la frase e aggiungere una seconda passata che rivaluta i finding scartati, per recuperare i problemi di sicurezza persi.
[[slnc 350]]
Risposta B. Togliere la frase e far votare i finding agli sviluppatori, pubblicando in futuro solo i tipi di finding con più voti positivi.
[[slnc 350]]
Risposta C. Rendere misurabile la frase con una soglia: riportare solo i finding con confidenza dichiarata di almeno 0,9.
[[slnc 350]]
Risposta D. Sostituire la frase con criteri espliciti per categoria: che cosa segnalare (sicurezza, correttezza) e che cosa no (stile, nomi).
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Sbagliata: sovra-ingegnerizzazione. Una passata in più per compensare un'istruzione che non funziona. La causa, cioè l'assenza di criteri, resta, e la seconda passata non ha criteri migliori della prima.
[[slnc 350]]
La B è sbagliata. Sbagliata: risolve un altro problema, e lentamente. Sposta il filtro sugli sviluppatori, che già ignorano il rumore, e promuove ciò che piace, non ciò che è corretto: una SQL injection scomoda può prendere voti negativi.
[[slnc 350]]
La C è sbagliata. Sbagliata: stessa famiglia della frase vaga. La confidenza dichiarata dal modello non è calibrata, e senza criteri il modello non sa che cosa sia un problema importante. Il filtro taglierebbe ancora finding veri, comprese le injection.
[[slnc 350]]
La D è corretta. «Sii conservativo» non dice al modello che cosa conta per il team: taglia i finding a caso, veri e falsi insieme, e la precisione quasi non si muove (4.1-K2). Criteri espliciti su cosa segnalare e cosa no agiscono sui falsi positivi senza perdere i problemi gravi (4.1-S1).
[[slnc 350]]
[[slnc 1400]]

Fine della parte 2 del quiz su ci code review.
