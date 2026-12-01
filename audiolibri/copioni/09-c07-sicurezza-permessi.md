# Concetto 7. Sicurezza e permessi

Dominio 1, task statement 1.4 e 1.5, e dominio 2, task statement 2.3. Ogni task del repository ha posto, in una forma o nell'altra, la stessa domanda: che cosa può davvero fare questo agente, e chi lo garantisce?

[[slnc 800]]

## Due livelli di risposta

Nell'Agent SDK la prima risposta è la configurazione. allowed_tools pre-approva certi tool: girano senza chiedere. Per tutti gli altri decide il permission model del motore, che può chiedere conferma o negare.

Ma la configurazione non basta sempre. Nell'episodio sul coordinator abbiamo visto il caso tipico: un tool MCP registrato a livello di sessione resta visibile a tutti i livelli, coordinator incluso. Se lo metti in allowed_tools per abilitarlo ai subagenti, lo apri anche al coordinator.

E allora serve la seconda risposta: un controllo eseguito a ogni chiamata, nel codice. can_use_tool. Non un'istruzione in linguaggio naturale.

[[slnc 800]]

## Una nota verificata sul campo

disallowed_tools è documentato come "rimuove i tool dal contesto del modello". Nel repository, nella combinazione di tool MCP e agenti definiti, si è dimostrato inefficace: il coordinator ha comunque tentato di chiamare un tool nominalmente vietato. Il tentativo è stato negato solo grazie a can_use_tool.

La lezione generale: quando la posta in gioco è alta, l'ultima linea di difesa deve essere un controllo che gira davvero su ogni chiamata, e che puoi verificare nei log.

[[slnc 800]]

## Con l'API grezza il problema cambia natura

Con l'API grezza la visibilità di un tool è una proprietà di ogni singola chiamata: la lista tools che passi a quella specifica richiesta. Un tool mai incluso non può essere chiamato, per costruzione. Su questo fronte, è più semplice.

Ma c'è il rovescio della medaglia. Con l'API grezza non esiste nessun sistema di sicurezza di default. Nessun permission model, nessuna sandbox, nessuna conferma. Se Claude chiede un tool, il tuo codice lo esegue e basta.

Nell'esempio hello world, versione grezza, l'agente può leggere e modificare file ed eseguire comandi. L'unica protezione contro un percorso fuori dalla cartella del task è una funzione scritta a mano, _resolve_safe_path, che risolve il percorso e rifiuta tutto ciò che esce dalla cartella. E il tool che esegue comandi gira senza altra sandbox oltre alla cartella di lavoro fissa.

Quindi: con l'SDK hai un harness da configurare bene; con l'API grezza l'harness lo scrivi tu, ogni pezzo.

[[slnc 800]]

## Hook: controlli deterministici dentro il ciclo

Il repository approfondisce questo tema nel task dell'agente di supporto, con gli hook. Un hook PreToolUse gira prima che un tool venga eseguito, e può bloccarlo. Un hook PostToolUse gira dopo, e può trasformare o normalizzare il risultato.

Il caso classico d'esame: un rimborso sopra una certa soglia, o un rimborso senza che il cliente sia stato verificato. Scriverlo nel prompt riduce gli errori, ma non li azzera. Un hook PreToolUse che controlla importo e verifica, e blocca la chiamata, lo garantisce. Soldi, identità, ordine obbligato dei passi: sono i segnali che chiedono una garanzia nel codice.

[[slnc 800]]

## Come lo riconosci all'esame

Lo scenario descrive un agente che fa qualcosa che non dovrebbe, magari raramente: l'uno, il due per cento delle volte. Le opzioni sbagliate tipiche sono "rafforza il system prompt", "aggiungi esempi", "ripeti il divieto". Sono la famiglia del prompt al posto di una garanzia.

La risposta giusta sposta la regola in un punto deterministico: un callback di permesso, un hook, oppure togliere del tutto il tool a quell'agente. Ma attenzione ai vincoli: se lo scenario dice "senza togliergli la capacità di verificare", togliere il tool è sbagliato, anche se è una garanzia.

[[slnc 1000]]

## Riepilogo

allowed_tools pre-approva; il permission model decide sugli altri; ma i tool di sessione sono visibili a tutti, e serve can_use_tool.
disallowed_tools non si è rivelato affidabile nel caso MCP più agenti.
Con l'API grezza un tool non incluso non esiste, ma non c'è nessuna sicurezza di default: la scrivi tu.
Hook PreToolUse e PostToolUse per regole su soldi, identità e ordine dei passi.

Riferimenti nel repository: hello-world, coordinator_agent_basic e support_agent_escalation.
