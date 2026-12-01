# Concetto 3. Output strutturato

Dominio 4, task statement 4.3. Il punto di partenza: se il risultato di Claude deve alimentare un if, una frase discorsiva non basta. Serve una garanzia di forma.

[[slnc 800]]

## Il problema

Immagina un ticket di supporto: "sono stato addebitato due volte, sono furioso". Il nostro codice deve decidere cosa farne, e per farlo ha bisogno di tre valori precisi: categoria fatturazione, urgenza alta, sentiment negativo.

Se chiediamo a Claude di classificarlo e lui risponde "sembra un problema di fatturazione piuttosto urgente", abbiamo una frase corretta e inutilizzabile. Il codice a valle non sa cosa farsene. E se proviamo a estrarre i valori con delle espressioni regolari, il giorno in cui la frase cambia forma il sistema si rompe.

Quello che serve è la garanzia che l'output arrivi sempre nella forma attesa.

[[slnc 800]]

## Due meccanismi, uno per superficie

Con l'API grezza, il trucco è usare un tool. Si definisce un tool con uno schema JSON che descrive esattamente i campi che vogliamo. Poi lo si invoca con tool_choice forzato su quel tool specifico, scrivendo il tipo tool e il suo nome. A quel punto Claude è obbligato a produrre quel blocco: non può rispondere solo a parole. I parametri del blocco sono il nostro output strutturato.

Con l'Agent SDK c'è un campo apposito: output_format, dentro le opzioni dell'agente. Il risultato si legge già deserializzato dal messaggio finale, nel campo structured_output del ResultMessage.

Stesso obiettivo, due strade.

[[slnc 800]]

## I tre valori di tool_choice

Vale la pena fissare i valori possibili di tool_choice, perché all'esame tornano.

auto: il modello decide se chiamare un tool, e quale.
any: il modello deve chiamare un tool, ma sceglie lui quale.
Un tool specifico, forzato per nome: il modello deve chiamare proprio quello.

Attenzione alla differenza tra any e forzato. any garantisce che una chiamata ci sarà, non quale. In una pipeline a più passi, lo schema tipico è forzare il primo passo, per esempio extract_metadata, e poi tornare ad auto per i passi di arricchimento.

[[slnc 800]]

## Il limite dello schema

Ecco il punto che l'esame ama. Lo schema elimina gli errori di sintassi: Claude non può sbagliare le virgolette o dimenticare una graffa. Ma non elimina gli errori di semantica. Può comunque classificare male un caso ambiguo, mettendo il valore sbagliato nel campo giusto.

E c'è un secondo limite: lo schema garantisce la forma, non il formato dei valori. Un campo data sarà sempre una stringa, ma potrebbe essere "3 marzo" in un documento e "2026-03-03" in un altro. Per rendere i valori confrontabili serve una regola di normalizzazione nel prompt: date in formato ISO, importi come numeri, valute con il codice a tre lettere.

[[slnc 800]]

## other e unclear

Due valori di enum che sembrano uguali e non lo sono.

other serve per un tipo chiaramente non previsto: il documento è una cosa che lo schema non contempla.

unclear serve per l'incertezza tra categorie previste: potrebbe essere A o B, e il testo non basta per decidere. Ed è prezioso, perché diventa un segnale: i casi unclear vanno in revisione umana. Un modello costretto a scegliere tra A e B, senza poter dire "non lo so", nasconde l'incertezza dentro una risposta sicura.

[[slnc 800]]

## Un bug trovato eseguendo il codice

Una lezione nata dal repository, non dalla documentazione. Nei log, output_format passa da un tool automatico chiamato StructuredOutput, che a volte richiede due turni invece di uno. Con max_turns impostato a uno, questo ha causato un errore duro nella pipeline multi-agente parallela.

La lezione: con output_format, un limite di un solo turno è un'ottimizzazione prematura, non un default sicuro.

[[slnc 1000]]

## Riepilogo

Se l'output alimenta codice, serve una garanzia di forma, non una frase.
API grezza: tool con schema e tool_choice forzato. Agent SDK: output_format e structured_output.
any garantisce una chiamata, non quale; forzato garantisce quella.
Lo schema elimina gli errori di sintassi, non quelli di semantica, e non normalizza i valori.
other per il tipo non previsto, unclear per l'incertezza, che va in revisione.

Riferimenti nel repository: decision_making, con code_driven_example e il suo gemello raw, e multi_agent_orchestration_parallel per il bug dei due turni.
