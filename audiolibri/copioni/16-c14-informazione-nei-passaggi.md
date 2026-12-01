# Concetto 14. Nei sistemi multi-agente l'informazione si perde nei passaggi

Dominio 1, task statement 1.3 e 1.7; dominio 5, task statement 5.1, 5.3 e 5.6. Dal coordinator al subagente, dal tool al modello, dal ricercatore al sintetizzatore, da una sessione all'altra: ogni passaggio è un punto in cui l'informazione può perdersi. E ogni passaggio va protetto.

[[slnc 800]]

## Il sistema di ricerca

Il task research_pipeline_provenance costruisce un sistema di ricerca. Un coordinator lancia quattro ricercatori in parallelo, poi un sintetizzatore che scrive il report finale.

Il fatto chiave: il sintetizzatore vede solo ciò che il coordinator scrive nella delega. Non vede la conversazione del coordinator, non vede il lavoro dei ricercatori, se nessuno glielo passa. Il contesto va passato esplicitamente, ogni volta.

[[slnc 800]]

## Passaggio uno: dal ricercatore al sintetizzatore, la provenienza

Un ricercatore non restituisce "le vendite sono calate del ventuno per cento". Restituisce, per ogni affermazione, quattro cose: l'estratto testuale, la fonte, la data, e una nota di metodo.

Perché tanto rigore? Perché nei log il problema si è visto. In un'analisi in testo libero, il modello ha attribuito a una fonte un dato che veniva da un'altra. Una volta che il dato è staccato dalla sua fonte, nessuno a valle può più accorgersene. Da qui i mapping strutturati, affermazione per affermazione, verso la fonte.

[[slnc 800]]

## Conflitti e cambiamenti nel tempo

Due fonti danno numeri diversi sulle vendite del duemilaventiquattro: meno ventuno per cento su ventuno paesi, e meno diciassette per cento su quattordici mercati. Il sintetizzatore non sceglie uno dei due, e non fa la media. Li mette entrambi in una sezione di risultati contestati, con la ragione di metodo: perimetri diversi.

E c'è una distinzione sottile. Un dato passato dal dieci al tredici per cento, in date diverse, non è un conflitto. È un cambiamento nel tempo, e va in una sezione a parte. Confondere le due cose produce report sbagliati in entrambe le direzioni.

Il report, infine, dichiara i propri buchi. Una funzione deterministica, check_report, verifica tutto questo: sei controlli su sei, in entrambe le esecuzioni complete.

[[slnc 800]]

## Passaggio due: dal tool al modello, l'errore con il contesto

La ricerca sugli incentivi va sempre in timeout, di proposito. Il ricercatore non restituisce "ricerca non disponibile". Restituisce un errore strutturato, con i risultati parziali ottenuti fino a quel momento e le alternative possibili.

Così il coordinator può decidere: procedere con i parziali, provare un'alternativa, o dichiarare il buco nel report. Un "servizio non disponibile" generico gli toglierebbe ogni scelta. E fermare tutto il sistema per un timeout solo sarebbe l'errore opposto.

[[slnc 800]]

## Passaggio tre: da una sessione all'altra

Tre modi di continuare un lavoro, osservati dal vivo.

Resume: si riprende la stessa sessione, con lo stesso identificativo, dicendo "è cambiato solo questo documento". Il modello rilegge solo quel documento e aggiorna il dato, da meno diciassette a meno diciotto. Giusto quando sono cambiate poche cose, e gliele indichi.

Fork: due sessioni nuove biforcate dalla stessa base. Entrambe conoscono la storia comune, ma ciò che si fa in un ramo non si vede nell'altro. Ricorda però che il fork eredita anche la storia superata.

Sessione nuova con un riassunto: sette mila e seicento token in input invece di quasi diciottomila. Molto più leggera. Ma il riassunto aveva perso due parole, "in Europa", e il modello ha scritto "a livello globale". Il riassunto risparmia contesto, ma ciò che non ci finisce dentro è perso per sempre.

[[slnc 800]]

## Tre lezioni dai log

Prima lezione. Togliere tutti i tool con una lista vuota spegne anche il tool di delega. Il coordinator ha risposto che non poteva delegare. Per tenerlo serve indicarlo esplicitamente: tools con dentro Agent. A proposito di nomi: la guida d'esame chiama questo tool Task, il motore lo espone come Agent. All'esame vale il nome della guida; la sostanza è identica: la delega è una chiamata di tool, e va abilitata.

Seconda lezione. Senza un limite di ricerche, i ricercatori ne facevano fino a quindici ciascuno: settantatré in tutto, quarantasei centesimi. Con l'istruzione "al massimo tre", sono diventate dodici, ventotto centesimi, e il report era lo stesso.

Terza lezione. La provenienza strutturata non è burocrazia: è l'unico modo per accorgersi di un'attribuzione sbagliata.

[[slnc 1000]]

## Riepilogo

Il sintetizzatore vede solo ciò che il coordinator gli passa: il contesto va scritto nella delega.
Ogni affermazione porta estratto, fonte, data e metodo.
I conflitti si annotano con la ragione, non si risolvono a caso; un cambiamento nel tempo non è un conflitto.
Gli errori tornano strutturati, con i parziali e le alternative.
Resume per pochi cambiamenti indicati, fork per rami paralleli, riassunto per risparmiare: ma ciò che il riassunto perde non torna.

Riferimenti nel repository: research_pipeline_provenance, con research, research_raw_api e sessions, e coordinator_agent_basic.
