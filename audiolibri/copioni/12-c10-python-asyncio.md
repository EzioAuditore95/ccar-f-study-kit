# Concetto 10. Elementi tecnici di Python e asyncio

Un episodio breve di riferimento. Non mappa su un dominio d'esame: raccoglie i meccanismi di linguaggio e di SDK che tornano in quasi ogni script del repository. Conoscerli rende più facile leggere il codice, e capire alcune domande d'esame che li danno per scontati.

[[slnc 800]]

## async def e await

async def definisce una funzione asincrona, una coroutine. Al suo interno, await mette in pausa quella funzione mentre aspetta qualcosa, per esempio la risposta di Claude, senza bloccare il resto del programma.

Pensa a un cameriere che prende un'ordinazione, la passa in cucina, e intanto serve un altro tavolo invece di restare fermo davanti ai fornelli.

[[slnc 600]]

## async for

async for scorre uno stream asincrono, un elemento alla volta, man mano che arriva. È così che si ricevono i messaggi della funzione query dell'Agent SDK: AssistantMessage, UserMessage, ResultMessage, uno dopo l'altro.

[[slnc 600]]

## asyncio.run

asyncio.run è il punto di ingresso. Da uno script normale, sincrono, avvia il ciclo asincrono ed esegue la coroutine principale fino alla fine. Di solito è l'ultima riga di ogni script.

[[slnc 600]]

## asyncio.gather

asyncio.gather lancia più coroutine insieme e restituisce i loro risultati nello stesso ordine in cui sono state passate, non nell'ordine in cui finiscono.

È il cuore dell'esecuzione parallela dei worker. Ma ricorda il limite dell'episodio precedente: con l'API grezza funziona solo con il client asincrono, AsyncAnthropic. Con il client sincrono ogni chiamata blocca, e il parallelismo è solo apparente.

[[slnc 600]]

## for con else

Un costrutto Python poco noto. La clausola else di un ciclo for viene eseguita solo se il ciclo finisce senza mai incontrare un break.

Nel ciclo agentico scritto a mano serve a distinguere le due uscite possibili. Uscita con break: stop_reason ha detto che il lavoro è finito, successo. Uscita senza break: si è esaurito il numero massimo di turni, è scattato il paracadute, e il ramo else lo registra come un avviso.

[[slnc 600]]

## Il decoratore tool e create_sdk_mcp_server

Il decoratore tool dell'Agent SDK trasforma una normale funzione Python in uno strumento utilizzabile da Claude: le dà un nome, una descrizione e uno schema dei parametri.

create_sdk_mcp_server impacchetta uno o più di questi tool in un server MCP che gira dentro lo stesso processo. È il modo con cui l'SDK accetta tool custom: non funzioni nude, ma un server.

[[slnc 600]]

## AsyncAnthropic

Il client asincrono del pacchetto anthropic. Ha la stessa interfaccia del client normale, ma i suoi metodi vanno attesi con await. È necessario ogni volta che si vuole concorrenza reale con l'API grezza.

[[slnc 1000]]

## Riepilogo

async def e await per non bloccare; async for per gli stream; asyncio.run come punto di ingresso; gather per il parallelismo, che con l'API grezza richiede AsyncAnthropic.
for con else distingue il successo dal paracadute.
tool e create_sdk_mcp_server trasformano funzioni in tool MCP in-process.
