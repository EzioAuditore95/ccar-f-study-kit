# Concetto 9. Agent SDK e API grezza: gli assi ricorrenti

Un concetto trasversale a tutti i task. Nel repository quasi ogni task ha due script gemelli: stesso problema, due implementazioni, una con il Claude Agent SDK e una con l'API grezza di Anthropic. Non per collezionismo, ma per rendere concreti sei assi di confronto che tornano sempre uguali.

Nessuna delle due superfici è più giusta in assoluto. Il filo conduttore del percorso è conoscere il meccanismo nativo equivalente di ciascuna, senza darle per intercambiabili.

Vediamo i sei assi uno alla volta. Per ognuno, prima l'SDK, poi l'API grezza.

[[slnc 800]]

## Asse uno: il ciclo agentico

Nell'SDK il ciclo è gestito dal motore, nascosto dentro query. Tu ricevi i messaggi uno alla volta e osservi.

Nell'API grezza il ciclo lo scrivi a mano, un turno alla volta: chiami, leggi stop_reason, esegui il tool, appendi i messaggi, richiami.

[[slnc 600]]

## Asse due: l'autenticazione

L'SDK eredita la sessione della CLI di Claude Code già loggata. Non serve nessuna chiave.

L'API grezza richiede una chiave esplicita, la variabile ANTHROPIC_API_KEY. Uno script che funziona con l'SDK non funziona con l'API grezza solo perché sei loggato su Claude Code. L'esempio hello world isola proprio questo asse: stesso agente di debug, due superfici, e l'unica differenza visibile all'avvio è la chiave.

[[slnc 600]]

## Asse tre: la visibilità dei tool

Nell'SDK la visibilità è una proprietà dell'intera sessione. Un server MCP registrato è visibile a tutti gli agenti della sessione, coordinator compreso.

Nell'API grezza è una proprietà di ogni singola chiamata: vedi solo i tool che passi a quella richiesta. Un tool non incluso non esiste.

[[slnc 600]]

## Asse quattro: l'output strutturato

Nell'SDK è dichiarativo: il campo output_format, e il risultato già pronto in structured_output.

Nell'API grezza si ottiene con un tool che ha lo schema desiderato e un tool_choice forzato su quel tool.

[[slnc 600]]

## Asse cinque: la concorrenza reale

Nell'SDK si lanciano più sessioni query insieme con asyncio.gather.

Nell'API grezza serve il client asincrono, AsyncAnthropic. Con il client sincrono, gather non dà nessuna concorrenza: le chiamate si accodano.

[[slnc 600]]

## Asse sei: il permission model

Nell'SDK è nativo: allowed_tools, il permission mode, il callback can_use_tool, gli hook.

Nell'API grezza non esiste: va costruito a mano. Il confinamento dei percorsi, la sandbox, ogni controllo. Se Claude chiede un tool, il tuo codice lo esegue e basta.

[[slnc 800]]

## Cosa l'SDK dà di default, e l'API grezza no

Mettendo insieme gli assi, l'SDK fornisce di default tre cose che nell'API grezza mancano del tutto. I tool built-in, come Read, Edit e Bash. Un system prompt agentico già pronto, quello del motore di Claude Code. E l'harness dei permessi.

In cambio, l'API grezza dà visibilità e controllo totale: ogni messaggio, ogni decisione, ogni turno passa dal tuo codice.

[[slnc 1000]]

## Riepilogo

Sei assi: ciclo agentico, autenticazione, visibilità dei tool, output strutturato, concorrenza, permessi.
SDK: motore che gestisce il ciclo, sessione ereditata, tool di sessione, output_format, gather su query, permessi nativi.
API grezza: ciclo a mano, chiave esplicita, tool per chiamata, tool_choice forzato, AsyncAnthropic, permessi da costruire.
Una domanda d'esame su una superficie spesso si risolve chiedendosi: qual è il meccanismo nativo di questa superficie?

Riferimenti nel repository: tutte le coppie di script gemelli, a partire da hello-world.
