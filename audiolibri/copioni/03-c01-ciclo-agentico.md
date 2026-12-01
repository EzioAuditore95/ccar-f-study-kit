# Concetto 1. Il ciclo agentico e stop_reason

Dominio 1, task statement 1.1. È il primo mattone di tutto il percorso: se questo è chiaro, gli altri concetti ci si appoggiano sopra.

[[slnc 800]]

## Perché il modello si è fermato

Ogni volta che si chiama Claude, la risposta porta con sé un'informazione piccola ma decisiva: il motivo per cui il modello ha smesso di generare proprio in quel punto. Questo campo si chiama stop_reason.

I due valori che contano qui sono due. Il primo è end_turn: la risposta è completa, Claude ha finito. Il secondo è tool_use: Claude si è fermato perché, prima di continuare, vuole usare uno strumento. Per esempio leggere un dato, cercare un ordine, chiedere il meteo di una città.

Pensa a una telefonata. Il tuo interlocutore a un certo punto dice: "aspetta, controllo una cosa". La conversazione non è finita. È in pausa. tool_use è esattamente quel "aspetta, controllo". end_turn invece è il saluto finale.

L'idea da fissare è questa: una sola domanda dell'utente può richiedere più andate e ritorni verso il modello. Claude non risponde sempre in un colpo solo. Si ferma, aspetta un risultato, poi riprende.

[[slnc 800]]

## Il ciclo, ridotto all'osso

Un ciclo agentico, tolto tutto il superfluo, ha quattro passi.

Uno: chiami Claude.
Due: se stop_reason è tool_use, esegui lo strumento che ha chiesto.
Tre: rimandi a Claude il risultato, insieme a tutta la conversazione fino a quel momento.
Quattro: ripeti, finché non arriva end_turn.

Tutto qui. Un agente, nella sostanza, è questo ciclo. Quello che cambia da un sistema all'altro è chi lo scrive, e chi decide quando fermarsi.

[[slnc 800]]

## Due modi di scriverlo: API grezza e Agent SDK

Nel repository lo stesso esempio esiste in due versioni gemelle. Uno strumento finto, get_weather, risponde per tre città: Parigi, Tokyo e Atlantide. Atlantide manca apposta, per vedere come torna un errore.

Con l'API grezza di Anthropic, il ciclo lo scrivi tu, riga per riga. A ogni turno chiami il modello, leggi response.stop_reason, che è un semplice attributo della risposta, e decidi tu se continuare. E sei sempre tu a costruire i messaggi: prima appendi il turno dell'assistente, con i blocchi tool_use che Claude ha prodotto; poi appendi un turno utente con i tool_result, cioè i risultati calcolati dal tuo codice. Se uno strumento fallisce, come per Atlantide, il risultato torna comunque come tool_result, con is_error a vero. Non è un crash del programma: è un'informazione che il modello legge e su cui ragiona.

Con il Claude Agent SDK, lo stesso ciclo gira dentro la funzione query, gestito dal motore. stop_reason c'è ancora, lo trovi su ogni AssistantMessage, ma a decidere se continuare non è il tuo codice: è il motore. E il messaggio con il risultato dello strumento lo costruisce e lo appende il motore da solo.

Quindi la differenza non sta nell'informazione, che è la stessa. Sta in chi la usa. Nell'API grezza decide il tuo ciclo. Nell'SDK decide il motore, e tu osservi.

Una nota pratica: con l'API grezza serve una API key esplicita. L'SDK invece riusa la sessione della CLI di Claude Code già autenticata. Uno script che funziona con l'SDK non funziona automaticamente con l'API grezza solo perché sei loggato.

[[slnc 800]]

## I tipi di messaggio che vedi passare nell'SDK

Quando osservi un ciclo dell'SDK, ti passano davanti quattro tipi di messaggio.

AssistantMessage: un turno di Claude. Può contenere testo, oppure una richiesta di strumento.
UserMessage: il risultato dello strumento, costruito dal motore, non da te.
StreamEvent: il flusso grezzo sottostante, visibile se attivi include_partial_messages. È da lì che il valore di stop_reason nasce.
ResultMessage: il riepilogo finale della sessione, con costo, numero di turni ed esito.

[[slnc 800]]

## L'anti-pattern che l'esame cerca

La guida d'esame è esplicita. Elenca tre anti-pattern nel controllo del ciclo, e vale la pena ricordarli tutti e tre.

Primo: decidere che il ciclo è finito leggendo segnali in linguaggio naturale. Per esempio uscire quando il testo contiene la parola "completato".

Secondo: usare un tetto arbitrario di iterazioni come meccanismo principale di arresto.

Terzo: considerare la presenza di testo dell'assistente come segnale di completamento.

Tutti e tre sostituiscono un segnale autorevole del protocollo con un'interpretazione. E l'interpretazione, prima o poi, sbaglia.

Attenzione però al secondo punto, perché è sottile. Il contatore di turni non è vietato. Anzi, ci vuole. Ma deve restare un paracadute, un backstop di sicurezza per il caso patologico in cui il modello chiede strumenti all'infinito. Non deve mai essere il modo in cui il codice decide che il lavoro è finito. Quel ruolo spetta sempre a stop_reason.

Nel codice del repository questo si vede con un costrutto Python poco noto: il for con else. Il ciclo gira al massimo per un numero fisso di turni, ma esce con un break appena stop_reason non è più tool_use. Il ramo else, che scatta solo se il ciclo si esaurisce senza mai fare break, registra il caso limite come un avviso esplicito. Così le due uscite, quella normale e quella di emergenza, restano ben distinte.

[[slnc 800]]

## Come lo riconosci in una domanda d'esame

Se una domanda ti descrive un agente che si ferma troppo presto, o che chiude conversazioni prima di aver davvero eseguito un'azione, guarda come viene deciso l'arresto. Se c'è di mezzo il testo del modello, una parola chiave, o anche un campo come done uguale a vero chiesto al modello, siamo nell'anti-pattern: è sempre un segnale autodichiarato, solo in un formato diverso.

E diffida delle risposte che propongono di alzare il limite di turni, o di aggiungere un'istruzione al prompt. La prima risolve un altro problema. La seconda riduce la frequenza dell'errore, ma non lo elimina.

[[slnc 1000]]

## Riepilogo

stop_reason dice perché il modello si è fermato. tool_use significa "aspetta, controllo una cosa"; end_turn significa "ho finito".
Il ciclo agentico è: chiama, esegui lo strumento, rimanda il risultato, ripeti fino a end_turn.
Con l'API grezza il ciclo e i messaggi li scrivi tu; con l'Agent SDK li gestisce il motore, ma il meccanismo sotto è identico.
Il contatore di turni è un paracadute, non la condizione di uscita.

Riferimenti nel repository: la cartella stop_reason, con weather_example e il suo gemello weather_example_raw_api. Il concetto ritorna anche in decision_making e in coordinator_agent_basic.
