# Concetto 11. Configurare Claude Code: chi riceve cosa, e quando

Dominio 3, task statement da 3.1 a 3.6, più il 2.4. È un dominio che vale il venti per cento dell'esame, e si studia con una sola chiave di lettura. Ogni pezzo di configurazione risponde a due domande: chi lo riceve, e quando entra nel contesto.

[[slnc 800]]

## I file CLAUDE.md: chi li riceve

Il CLAUDE.md di progetto, alla radice del repository, arriva a chiunque cloni il repository. È il posto per le regole di squadra.

Il CLAUDE.md nella cartella utente, dentro punto claude nella home, arriva solo a chi lo ha scritto. Le preferenze personali vanno lì. Ed è anche una trappola d'esame classica: un collega dice che Claude non segue una regola che per te funziona. Probabilmente la regola sta nel tuo file utente, e lui non l'ha mai ricevuta.

Il CLAUDE.md di una sottocartella arriva a chi lavora in quella sottocartella.

Un CLAUDE.md può anche importare altri file con la chiocciola, per esempio uno standard condiviso, così lo standard si scrive una volta sola.

E quando non sai cosa è davvero caricato, il primo passo è il comando memory, che mostra i file di istruzioni attivi. Prima si diagnostica, poi si cambia.

[[slnc 800]]

## Le regole con paths: quando entrano

Le regole nella cartella punto claude, rules, possono avere nel frontmatter un campo paths, con un glob. Una regola così si carica solo quando si lavora su file che corrispondono al glob, ovunque si trovino nel repository.

È la soluzione per i casi trasversali: per esempio i test sparsi in tutto un monorepo. Un CLAUDE.md per cartella non li coprirebbe; una regola con paths che punta a tutti i file di test sì.

Attenzione ai campi inventati: applies_to o alwaysApply non esistono. Il campo è paths.

[[slnc 800]]

## Command e skill: entrano quando servono

Command e skill non occupano contesto finché non servono.

Un command si invoca a mano, con la barra e il suo nome. I command di progetto vivono in punto claude, commands, e arrivano a tutta la squadra.

Una skill si può invocare a mano, oppure la carica Claude quando la sua descrizione corrisponde al compito. Quindi una skill non dà garanzia di applicazione: dipende dal giudizio del modello. Per un'applicazione automatica e certa, per esempio su certi tipi di file, servono le regole con paths. È esattamente la domanda d'esempio numero sei della guida.

Una skill con context fork gira in un sub-agente separato e restituisce solo il risultato. Nel repository è stato misurato: la skill che analizza le dipendenze in fork lascia zero risultati di tool nel contesto principale, e costa circa un centesimo e mezzo. La stessa esplorazione chiesta come prompt normale lascia sei risultati di tool nel contesto, e costa più del doppio. Il fork tiene pulito il contesto della conversazione principale.

[[slnc 800]]

## Come è stato verificato

Nel task claude_code_team_config ogni file di istruzioni contiene un marcatore. Si chiede a Claude quali marcatori ha nel contesto, e si confronta la risposta con una previsione calcolata offline da uno script.

Qualche risultato. Modificando un file di rimborsi nel pacchetto payments, si caricano: il CLAUDE.md di progetto, quello di payments, i due standard che importa, PCI e importi, la regola delle API e quella di sicurezza. Modificando un test nel pacchetto catalog, si carica la regola dei test, ma non lo standard PCI. E con le sorgenti di configurazione vuote non si carica nulla: è ciò che vede chi non riceve la configurazione.

[[slnc 800]]

## Plan mode ed esecuzione diretta

Il plan mode serve per cambiamenti grandi, su più file, con decisioni architetturali: Claude esplora, anche con subagenti, e scrive un piano, senza modificare niente. Verificato: l'hash del repository è identico prima e dopo. Per un fix di una riga invece si esegue direttamente: leggi, modifica, fatto.

E dopo un piano approvato si esegue direttamente, senza ripianificare.

Ricorda però cosa il plan mode non fa: impedisce le modifiche, ma non isola l'output verboso dell'esplorazione. Per quello serve un subagente o una skill in fork.

[[slnc 800]]

## Server MCP di squadra

Un server MCP condiviso si dichiara in punto mcp punto json, nel repository. I segreti non si scrivono nel file: si usano le variabili d'ambiente, con la sintassi dollaro e graffe. Verificato: con il token presente si ottiene il ticket; con il token assente si ottiene un errore di permesso, non ritentabile. I server personali vanno invece nella configurazione utente.

[[slnc 800]]

## Claude Code in CI

In una pipeline di integrazione continua, Claude Code si usa con il flag meno p, o print: modalità non interattiva. Senza quel flag, il job resta appeso in attesa di input.

Per un output leggibile dal codice si usa output-format json insieme a json-schema: il risultato arriva validato e già parsato nel campo structured_output. I criteri di review stanno nel CLAUDE.md del repository, così la CI e gli sviluppatori usano gli stessi.

Misurato su una pull request con quattro problemi piantati. Una passata unica con un prompt vago ha trovato tre, tre e quattro problemi in tre esecuzioni, con un falso positivo. Passate per singolo file più una passata di integrazione, con criteri espliciti: quattro su quattro in entrambe le esecuzioni, zero falsi positivi, a un costo da tre a cinque volte maggiore. E al rerun dopo un nuovo commit, passando i commenti precedenti nel contesto, è stato pubblicato un solo commento: quello sul problema nuovo. Niente duplicati.

Un'avvertenza: la review fatta nella stessa sessione che ha scritto il codice ha un bias, anche con l'extended thinking. Una sessione indipendente vede meglio.

[[slnc 800]]

## Raffinare per iterazioni: dal sintomo alla tecnica

L'ultimo pezzo collega ogni sintomo alla tecnica giusta.

Se Claude interpreta la tua descrizione in modi diversi, dai due o tre esempi di input e output.
Se a ogni giro saltano fuori casi limite nuovi, scrivi prima i test, poi passa i fallimenti a Claude.
Se il dominio è nuovo per tutta la squadra, usa l'interview pattern: lascia che sia Claude a farti domande prima di scrivere codice.
Se le correzioni si rompono a vicenda, mettile tutte in un solo messaggio. Se invece i problemi sono indipendenti, correggili uno alla volta.

[[slnc 1000]]

## Riepilogo

Chi riceve: CLAUDE.md di progetto a tutti, utente solo a te, di sottocartella a chi lavora lì. Il comando memory per vedere cosa è caricato.
Quando: regole con paths sui file che corrispondono, command a mano, skill quando servono e senza garanzia, skill in fork in un sub-agente.
Plan mode per i cambiamenti grandi, esecuzione diretta per quelli piccoli.
Segreti MCP con variabili d'ambiente. In CI, meno p e output-format json con schema.

Riferimenti nel repository: claude_code_team_config e ci_code_review.
