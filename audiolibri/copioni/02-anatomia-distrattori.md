# Anatomia di un distrattore

Nei dodici item d'esempio della guida ufficiale, le risposte sbagliate non sono casuali. Ricadono in cinque famiglie ricorrenti. Riconoscerle vale più che ricordare una definizione, perché la stessa opzione può essere giusta in uno scenario e sbagliata in un altro. Cambia il perché.

Le cinque famiglie sono: prompt al posto di una garanzia; sovra-ingegnerizzazione; risolve un altro problema; feature inesistente; sopprime il segnale. Vediamole una alla volta.

[[slnc 800]]

## Famiglia uno: prompt al posto di una garanzia

Chiede, invece di imporre.

L'esca è che costa poco, si annulla in un minuto, e spesso migliora davvero i numeri. Il problema è quello che resta. Un'istruzione abbassa la frequenza dell'errore, ma non la porta a zero.

Un esempio dagli item di studio. Un agente di supporto avvia il due virgola uno per cento dei rimborsi senza aver verificato il cliente. Se un prompt migliore portasse l'errore allo zero virgola cinque per cento, su tremilaquattrocento rimborsi resterebbero comunque diciassette errori. Su un'operazione di denaro, non basta.

Come si presenta: "aggiungi al system prompt", "ripeti il divieto in maiuscolo", "istruisci l'agente a", "tre esempi few-shot in cui", "chiedi al modello di dichiarare". Il campanello d'allarme è il contesto: soldi, identità, sicurezza, conformità, oppure un ordine dei passi che non si può saltare.

Le varianti sono quattro. L'istruzione con più enfasi. I few-shot usati come vincolo. Il segnale dichiarato dal modello, ma in un formato più rigido, come un campo done uguale a vero. E l'istruzione che il modello non può eseguire, perché il dato che servirebbe per distinguere i casi non gli arriva proprio.

Quando invece è giusta? Quando il problema è un confine di giudizio, non una regola. Casi ambigui da classificare, resi fuori finestra scambiati per vuoti di policy, il formato dei commenti di una review. Lì un esempio o un'istruzione migliore sono la leva giusta.

La domanda di controllo è semplice: il codice potrebbe verificare la regola da solo? Se sì, la regola va nel codice.

[[slnc 800]]

## Famiglia due: sovra-ingegnerizzazione

Più componenti del necessario.

L'esca è che sembra la risposta da architetto: più pezzi, più robustezza. Ma aggiunge costo, latenza e manutenzione, e di solito lascia intatta la causa, che era piccola.

Come si presenta: "addestrare un classificatore", "un nuovo agente che controlla", "un tool per ogni caso", "una seconda passata che rivaluta", "ripiego automatico se", "eseguire tre volte e tenere la maggioranza".

Il campanello: la domanda chiede il primo passo, o l'intervento più efficace, e nessun rimedio semplice è stato ancora provato.

Varianti tipiche: un modello addestrato dove bastava un esempio; una passata in più per compensare un'istruzione che non funziona; tool e schemi moltiplicati; un'infrastruttura di ripiego che fa pagare due volte; la ridondanza usata per stabilizzare un confine che nessuno ha mai definito.

Quando è giusta? Quando lo scenario dice che il rimedio semplice è già stato provato e misurato, oppure quando i numeri mostrano un limite strutturale. Per esempio: diciotto tool ben descritti, scelti correttamente solo nell'ottanta per cento dei casi. Lì il problema è la quantità di tool per agente, e partizionarli tra agenti con ruoli diversi è la risposta.

[[slnc 800]]

## Famiglia tre: risolve un altro problema

Leva vera, variabile sbagliata.

L'esca è che la leva esiste ed è utile, quindi suona competente. Ma agisce su una variabile diversa da quella che i numeri dello scenario indicano.

Le forme più frequenti: una finestra di contesto più grande, quando il problema è che un'informazione non è stata passata. Un modello più grande. Più turni o più tentativi. Il sentiment del cliente usato come misura della complessità del caso. La pulizia a valle di un difetto che nasce a monte.

Come si scarta: prima trova la variabile nello scenario. Chi non ha visto quale dato? Quale segnale è identico in due casi diversi? Dove si concentra l'errore? Poi chiedi a ogni opzione: cambia proprio questa variabile?

Un esempio: dei subagenti producono risultati incoerenti con la fase precedente del lavoro. A loro non manca spazio nel contesto: manca il riassunto della fase uno, che nessuno gli ha passato. Una finestra più grande non lo fa comparire.

Quando è giusta? Mai, in quell'item. Ma spesso è la risposta giusta di un altro item.

[[slnc 800]]

## Famiglia quattro: feature inesistente, o fraintesa

Il nome promette più di quanto fa.

L'esca è che il nome è plausibile, spesso preso in prestito da altri strumenti, e chi non ricorda il nome esatto non può escluderlo.

Feature inesistenti tipiche: una variabile CLAUDE_HEADLESS, un flag batch, un file config.json dentro la cartella punto claude. Campi di frontmatter inventati, come applies_to o alwaysApply. Limiti inventati, come "il batch non supporta l'output strutturato".

Poi c'è la parente più insidiosa: la feature esiste, ma non fa quello che l'opzione promette. strict a vero garantisce tipi e campi, non il formato dei valori. Il plan mode impedisce le modifiche, ma non isola l'output verboso. fork_session eredita anche la storia ormai superata. Il comando compact riassume i contenuti superati come se fossero fatti. E l'extended thinking nella stessa sessione non toglie il bias di chi rivede il proprio lavoro.

La difesa è conoscere i nomi esatti. Il flag meno p, o print, per l'uso non interattivo. output-format json insieme a json-schema. resume per riprendere una sessione. paths nelle regole. context fork nelle skill. allowed-tools. Il file punto mcp punto json, con le variabili d'ambiente scritte come dollaro e graffe. isError nei risultati dei tool. tool_choice con auto, any, o un tool forzato. custom_id nei batch. I comandi memory e compact.

E per ogni feature vera, ricorda anche che cosa non fa.

Quando è giusta? Mai.

[[slnc 800]]

## Famiglia cinque: sopprime il segnale

Il sintomo sparisce, il problema no.

L'esca è che funziona subito: niente più errori nei log, niente retry, un report pulito. Proprio per questo è la famiglia più pericolosa in produzione.

Come si presenta: "restituire una lista vuota", "trattarlo come un successo", "interrompere tutto al primo errore", "rendere il parser tollerante", "leggere solo le prime righe", "togliere il controllo, tanto non scatta mai".

Varianti: un errore travestito da risultato vuoto. Tutto il workflow fermato per un guasto solo. Dati parziali accettati come validi. Informazione tagliata alla fonte. La guardia tolta perché non è mai scattata. Uno stato generico, come "servizio non disponibile", che nasconde il contesto.

Il test: dopo l'intervento, qualcuno potrebbe ancora accorgersi del problema? Se la risposta è no, è questa famiglia.

Quando è giusta? Mai.

[[slnc 800]]

## Fuori dalle cinque: la risposta giusta di un altro scenario

Negli item difficili c'è spesso una sesta forma. L'opzione è la mossa corretta in una situazione vicina, ma non in questa.

Riprendere una sessione e indicare i file cambiati è giusto se sono cambiati tre file su trenta. È sbagliato se ne sono cambiati quarantuno su sessanta: lì conviene ripartire da capo con un riassunto.

Togliere a un agente lo strumento Bash è una garanzia deterministica. Ma se lo scenario chiede di mantenere la verifica, che passa proprio da Bash, è sbagliato.

Queste si scartano rileggendo proporzioni e vincoli: "quarantuno file su sessanta", "senza togliergli", "prima di".

[[slnc 800]]

## Stessa leva, due verdetti

Ecco perché imparare le leve come regole porta a sbagliare. Bisogna imparare la condizione che le rende giuste.

I few-shot sono giusti quando il confine di giudizio è difficile da dire a parole. Sono sbagliati quando serve una regola rispettata sempre.

Un controllo nel codice, o un hook, è giusto per soldi, identità, ordine obbligato dei passi. È sbagliato quando blocca anche i casi legittimi che il criterio doveva distinguere.

Il comando compact è giusto quando il contesto è pieno di output già sfruttato e i risultati chiave sono salvati altrove. È sbagliato quando i contenuti superati finirebbero nel riassunto come fatti, o quando arriva troppo tardi, a contesto già pieno.

L'API dei Message Batches è giusta quando nessuno aspetta il risultato, come un audit notturno. È sbagliata quando qualcuno è in attesa, come un controllo prima del merge, o quando servono tool in più turni.

Il retry è giusto per un errore transitorio, gestito dentro il subagente. È sbagliato per un errore di business, o non ritentabile.

La confidenza dichiarata dal modello è utile per instradare i casi, ma solo dopo una calibrazione su dati etichettati. Come criterio di escalation, o con una soglia mai calibrata, è sbagliata.

E un valore unclear in un enum è giusto quando il caso è davvero indeterminabile dal testo. È sbagliato quando una risposta corretta esiste e va insegnata al modello.

[[slnc 1000]]

## Riepilogo

Cinque famiglie. Prompt al posto di una garanzia: chiede invece di imporre. Sovra-ingegnerizzazione: più pezzi del necessario. Risolve un altro problema: leva vera, variabile sbagliata. Feature inesistente o fraintesa. Sopprime il segnale: il sintomo sparisce, il problema resta.

Le ultime due non sono mai giuste. Le prime tre lo sono in altri scenari: per questo conta la condizione, non la leva.

Nei quiz audio, ascolta i razionali delle risposte sbagliate pensando a quale famiglia appartengono.
