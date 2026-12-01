# Concetto 2. Tool: built-in, custom, MCP

Dominio 2, task statement 2.1, 2.3 e 2.5. Un'idea guida tutto l'episodio: Claude non esegue mai codice da solo. Chiede, e qualcun altro esegue davvero.

[[slnc 800]]

## Una richiesta, non un'esecuzione

Quando Claude ha bisogno di un'informazione o di un'azione che non può ottenere solo scrivendo testo, produce un blocco tool_use. Dentro ci sono due cose: il nome dello strumento e i parametri, in formato strutturato.

Chi esegue davvero la funzione è il nostro codice. Oppure, con l'Agent SDK, il motore, per conto nostro. Claude vede solo il risultato che gli torna indietro.

Questa distinzione è importante per tutto il resto del percorso: ogni volta che c'è un tool di mezzo, c'è un punto in cui il nostro codice ha il controllo. È lì che si mettono le garanzie.

[[slnc 800]]

## Tre famiglie di tool

I tool custom sono funzioni nostre. Nell'Agent SDK una funzione Python si decora con tool, poi si impacchetta in un piccolo server MCP che gira dentro lo stesso processo, con create_sdk_mcp_server. Claude la vede con un nome a tre parti: mcp, doppio trattino basso, nome del server, doppio trattino basso, nome del tool.

I tool built-in sono già pronti nell'Agent SDK: Read, Edit, Bash e altri. Sono gli stessi di Claude Code. Non serve scriverne l'implementazione.

Con l'API grezza, invece, non esiste nulla di built-in. Anche solo leggere un file richiede uno schema JSON scritto a mano, più la funzione che lo esegue, più ogni controllo di sicurezza. Nel repository, l'esempio hello world lo mostra bene: un agente deve trovare e correggere un bug reale in uno script Ruby, put al posto di puts. Con l'SDK bastano i tool built-in; con l'API grezza ogni strumento va costruito.

[[slnc 800]]

## Il dettaglio dei nomi

Un dettaglio pratico che fa perdere tempo a tutti. Un tool MCP arriva sempre con il suo prefisso. Se nel codice controlli il nome del tool chiamato, troverai mcp, triage, escalate_to_billing_lead, non solo escalate_to_billing_lead. Va confrontato con il nome completo, oppure ripulito dal prefisso, non con il nome nudo che hai scritto nel decoratore.

[[slnc 800]]

## Chi può fare cosa: tools, allowed_tools, disallowed_tools

Nell'Agent SDK tre opzioni decidono cosa un agente può davvero fare, e vanno distinte con precisione.

tools stabilisce quali tool built-in esistono per quell'agente.
allowed_tools pre-approva quelli elencati: girano senza chiedere il permesso.
disallowed_tools li toglie.

Attenzione a non confondere "consentito" con "l'unico possibile". allowed_tools non è una lista bianca: significa "approvato senza conferma". La guida d'esame usa la formula "allowedTools deve includere Task", per dire che il coordinator deve poter delegare. Va letta così: il tool di delega deve essere approvato.

[[slnc 800]]

## Perché un tool viene scelto male

Ora la parte che conta di più all'esame: la scelta del tool.

La prima leva è la descrizione. Ogni tool ha una descrizione, ed è il modo principale con cui il modello capisce quando usarlo. Due tool con descrizioni sovrapposte, tipo "cerca informazioni sul cliente" e "cerca informazioni sull'ordine", verranno confusi.

Ma c'è una cosa che pesa ancora di più: il system prompt. Una frase come "quando il cliente parla di un ordine, controlla l'ordine" spinge verso lookup_order anche quando l'ordine non ha un identificativo, e quindi il tool fallirà. Se un tool viene scelto male nonostante descrizioni corrette, la prima cosa da rileggere è il system prompt.

Poi ci sono le correzioni di progettazione. Rinominare tool che si sovrappongono. Spezzare un tool generico con un parametro mode, che fa tre cose diverse, in tre tool ognuno con il proprio contratto. Sostituire un tool troppo libero, come fetch_url che scarica qualsiasi indirizzo, con un tool vincolato, come load_document, che carica solo documenti ammessi. E per un bisogno frequente che attraversa più agenti, come verificare un fatto, offrire un tool trasversale ma limitato, invece di dare a tutti tutto.

[[slnc 800]]

## Un trucco con Grep

Un'ultima tecnica, utile quando un agente deve esplorare codice. Per tracciare dove viene usata una funzione, Grep va usato in due passi. Prima si cercano i nomi con cui la funzione viene ri-esportata o avvolta. Poi si cercano i chiamanti di ciascuno di quei nomi. Cercare solo il nome originale fa perdere tutti gli usi indiretti.

[[slnc 1000]]

## Riepilogo

Claude chiede, il codice esegue: il blocco tool_use è una richiesta.
Tool custom impacchettati in MCP, tool built-in nell'SDK, nulla di built-in nell'API grezza.
I nomi MCP arrivano con il prefisso.
allowed_tools significa approvato senza conferma, non lista bianca.
Se un tool è scelto male, rileggi il system prompt prima delle descrizioni; poi separa i tool sovrapposti e vincola quelli troppo liberi.

Riferimenti nel repository: stop_reason, hello-world, decision_making, e per la scelta dei tool support_agent_escalation.
