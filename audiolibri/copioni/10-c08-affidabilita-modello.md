# Concetto 8. Affidabilità del modello

Dominio 1, task statement 1.4 e 1.5, con un'estensione nel dominio 4. Un pattern corretto sulla carta può comportarsi male con il modello sbagliato nel ruolo sbagliato.

[[slnc 800]]

## Capacità dove serve, non ovunque

La prima regola è di allocazione. Non serve il modello più capace su ogni agente. Serve dove il compito è più delicato o ambiguo: l'orchestrazione, la scelta di a chi delegare, il recupero da un errore.

Nel repository questo è stato verificato. Haiku, il modello più piccolo, si comporta bene nei ruoli circoscritti: due o tre tool, un prompt dedicato, un compito stretto. Nel ruolo di coordinator invece falliva ripetutamente, soprattutto quando doveva recuperare da una chiamata negata. Passare a Sonnet solo in quel ruolo ha risolto il problema, senza pagare di più su tutti gli altri.

[[slnc 800]]

## "Fatto" non è una prova

L'anti-pattern visto dal vivo è quello del primo episodio: il testo dell'assistente preso come segnale di completamento. Un coordinator che scrive "ho instradato il ticket" non ha necessariamente instradato niente.

Per questo il codice del repository non si fida di nessun blocco di testo. Per sapere se la delega è avvenuta, cerca solo blocchi tool_use reali, con l'identificativo del tool padre corretto, il campo parent_tool_use_id. La prova di un'azione è la traccia dell'azione, non il racconto dell'azione.

All'esame, tutte le risposte del tipo "chiedi al modello di confermare di aver fatto" o "accetta la dichiarazione del modello" appartengono alla famiglia che sopprime il segnale.

[[slnc 800]]

## Mitigazioni probabilistiche e garanzie strutturali

Le mitigazioni che hanno funzionato sono due.

Un piccolo few-shot nel system prompt che mostra la chiamata esatta da fare, invece di limitarsi a descriverla. Mostrare batte descrivere.

E un modello più capace nel ruolo critico.

Ma entrambe sono probabilistiche. Migliorano la frequenza, non danno una garanzia. L'unica garanzia strutturale resta il controllo dei permessi dell'episodio precedente. L'affidabilità comportamentale del modello si migliora; la sicurezza si impone.

[[slnc 800]]

## Few-shot per il formato e per i falsi positivi

Il tema si estende al prompt engineering, dominio 4.

Quando non c'è uno schema, per esempio nei commenti di una code review, il formato si ottiene con esempi. Posizione, severità, problema, correzione: mostrare un esempio completo funziona meglio di qualsiasi descrizione.

Quando i falsi positivi si concentrano su un pattern specifico, servono esempi a coppie: un caso accettabile e un caso problematico, molto simili tra loro, che mostrano dove passa il confine.

E per sapere dove si concentrano gli scarti, si aggiunge un campo all'output, come detected_pattern: quale costrutto ha fatto scattare il commento. Così l'errore diventa misurabile, e il prossimo intervento si fa sui dati.

[[slnc 800]]

## Batch o sincrono

Un'ultima scelta di affidabilità e costo: l'API dei Message Batches. Costa la metà, ma i risultati arrivano entro ventiquattro ore, senza garanzie di tempo.

Quindi il batch è giusto solo per ciò che nessuno aspetta, come un audit notturno su tutto il codice. Il controllo prima del merge, che uno sviluppatore sta aspettando, resta sincrono.

E prima di lanciare un batch grande, il prompt si raffina su un campione piccolo. Scoprire un difetto del prompt dopo diecimila documenti costa diecimila documenti.

[[slnc 1000]]

## Riepilogo

Capacità del modello dove il compito è delicato, non ovunque.
Il testo "ho fatto" non è una prova: si verificano i blocchi tool_use reali.
Few-shot e modelli migliori sono mitigazioni probabilistiche; i permessi sono la garanzia.
Few-shot per il formato senza schema, esempi a coppie per i falsi positivi, un campo come detected_pattern per misurarli.
Batch solo per ciò che nessuno aspetta, dopo aver raffinato il prompt su un campione.

Riferimenti nel repository: coordinator_agent_basic e decision_making; per il dominio 4, ci_code_review e structured_extraction_pipeline.
