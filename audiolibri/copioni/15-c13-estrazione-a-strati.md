# Concetto 13. Estrazione affidabile, a strati

Dominio 4, task statement da 4.2 a 4.5, e il 5.5. Il concetto si riassume in una catena: lo schema garantisce la forma, la validazione il significato, gli esempi il giudizio, la revisione umana il resto. E la misura per segmento dice se tutto questo funziona davvero.

[[slnc 800]]

## Strato uno: uno schema che permette di essere onesti

Il task structured_extraction_pipeline estrae dati da documenti non strutturati: fatture, contratti, ricevute, note di credito.

Lo schema è progettato per dare al modello un'uscita onesta. Tre accorgimenti.

Un enum del tipo di documento con il valore other, più un campo di dettaglio per dire che cosa è.

Campi nullable per tutto ciò che può mancare. Se il documento non contiene la partita IVA, il valore giusto è null, non un numero inventato. Ricordi lo schema che costringeva a inventare, nell'episodio sulla decomposizione? Questo è il rimedio.

E il totale calcolato accanto a quello dichiarato: il modello riporta sia il totale scritto nel documento, sia la somma delle righe. Se non coincidono, c'è un conflitto da segnalare.

[[slnc 800]]

## Strato due: la validazione

Lo schema JSON non può esprimere tutto. Pydantic controlla il resto: che le date siano in formato ISO, che le somme tornino, che il campo conflict_detected sia coerente con i numeri.

Se la validazione fallisce, si fa un retry. Ma un retry ben fatto: porta al modello il documento, l'estrazione fallita, e l'errore specifico. Non "riprova", ma "la data che hai scritto non è in formato ISO".

E un limite importante: il retry serve solo quando l'informazione c'è e il modello l'ha estratta male. Quando l'informazione non c'è, ritentare non la fa comparire. Per quello c'è null.

[[slnc 800]]

## Strato tre: gli esempi, e il caso della nota di credito

Ora il risultato più istruttivo del task. Stessi otto documenti, con e senza esempi few-shot.

Con gli esempi: quarantotto campi corretti su quarantotto.

Senza: quarantasette su quarantotto. Novantotto per cento. Sembra ottimo.

Ma guarda dov'è l'errore. Una nota di credito, senza esempi, viene classificata come fattura, con confidenza zero virgola ottantacinque. La soglia per la revisione umana era zero virgola otto. Quindi il documento passa in automatico, sbagliato, senza che nessuno lo veda.

Con gli esempi, la stessa nota di credito viene classificata come other, con il dettaglio "nota di credito", e va in revisione come tipo inatteso.

È il peggior tipo di errore: sicuro di sé, quindi invisibile a ogni soglia di confidenza.

[[slnc 800]]

## Strato quattro e cinque: revisione e misura per segmento

Chi lo vede, allora, quell'errore? Due cose.

La misura per segmento. Il novantotto per cento complessivo nasconde che sul segmento other l'accuratezza è cinque su sei. Le medie nascondono i segmenti piccoli.

E il campione stratificato delle estrazioni approvate in automatico. Ogni tanto si fa rivedere a un umano anche una parte di ciò che è passato senza revisione, scelta per tipo di documento. Quel campione, infatti, conteneva la nota di credito.

All'esame: quando lo scenario dà un'accuratezza complessiva alta e chiede il primo passo, la risposta è spesso misurare per segmento prima di cambiare qualunque cosa.

Altri due casi dal vivo. La partita IVA "nell'allegato non incluso": null in entrambe le versioni, corretto. Una fattura con righe che sommano a centonovantotto e un totale dichiarato di duecentootto: conflitto rilevato e mandato in revisione, in entrambe.

[[slnc 800]]

## Message Batches

Per i grandi volumi c'è l'API dei Message Batches. I numeri da sapere: cinquanta per cento di costo, risultati fino a ventiquattro ore, nessuna garanzia di tempo, nessun tool calling su più turni, e un custom_id per correlare ogni risposta alla sua richiesta.

Il ciclo completo è: invio, polling, correlazione per custom_id, e nuovo invio dei soli falliti. Per i falliti si può spezzare il documento in parti più piccole, o usare un prompt di retry.

E un calcolo che compare all'esame: se l'impegno di consegna è di trenta ore e il batch può impiegarne fino a ventiquattro, restano sei ore per l'attesa prima dell'invio. Un documento arrivato subito dopo un invio aspetta tutto l'intervallo fino al successivo, poi fino a ventiquattro ore di elaborazione. Con un invio ogni quattro ore, il caso peggiore è ventotto ore: dentro la scadenza, con un po' di margine.

[[slnc 1000]]

## Riepilogo

Schema onesto: other con dettaglio, campi nullable, totale calcolato accanto al dichiarato.
Validazione con Pydantic e retry con l'errore specifico; nessun retry per l'informazione che non c'è.
L'errore sicuro di sé sfugge a ogni soglia: lo trovano la misura per segmento e il campione stratificato.
Batch: metà costo, fino a ventiquattro ore, niente tool multi-turno, custom_id.

Riferimenti nel repository: structured_extraction_pipeline, con extraction_core e batch_raw_api.
