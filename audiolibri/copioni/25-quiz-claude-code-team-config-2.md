# Quiz: claude_code_team_config (2 di 3)

<!-- generato da build_quiz.py: non modificare a mano. anchor: task-team-config -->

Quiz audio sul task claude code team config, parte 2 di 3: domande da 11 a 20.
[[slnc 700]]

[[slnc 700]]

[[slnc 1400]]

## Domanda 11

Domanda 11, task statement 2.4.
[[slnc 700]]
Il server MCP del team è in .mcp.json con "TICKETS_API_TOKEN": "${TICKETS_API_TOKEN}". Un collega riferisce che la risorsa tickets://open si legge, ma 8 chiamate su 8 a get_ticket rispondono con errorCategory: "permission", isRetryable: false. Gli altri 6 colleghi non hanno il problema. Cosa gli consigli?
[[slnc 700]]
Risposta A. Ritentare get_ticket con backoff esponenziale, perché gli errori dei server MCP sono spesso transitori.
[[slnc 350]]
Risposta B. Spostare il server in ~/.claude.json, dove i token degli scope personali vengono gestiti in modo automatico.
[[slnc 350]]
Risposta C. Impostare TICKETS_API_TOKEN nell'ambiente da cui lancia Claude Code: il file contiene solo il riferimento.
[[slnc 350]]
Risposta D. Scrivere il token direttamente in .mcp.json al posto del riferimento, così il server funziona per tutto il team.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. L'errore dichiara isRetryable false: ritentare spreca chiamate senza cambiare nulla.
[[slnc 350]]
La B è sbagliata. Lo scope utente non gestisce segreti da solo, e toglierebbe il server condiviso al team.
[[slnc 350]]
La C è corretta. Verificato in verify_mcp: con la variabile vuota la risorsa funziona (non richiede il token) e il tool restituisce l'errore di permesso.
[[slnc 350]]
La D è sbagliata. Committa un segreto nel repository: è esattamente ciò che l'espansione ${VAR} serve a evitare.
[[slnc 350]]
[[slnc 1400]]

## Domanda 12

Domanda 12, task statement 5.4.
[[slnc 700]]
Una migrazione si fa in due fasi: prima l'esplorazione di 300 file per mappare le dipendenze, poi subagenti che modificano i moduli. I subagenti della seconda fase rifanno ciascuno la propria esplorazione: il 45% delle loro chiamate sono Glob e Grep su file già analizzati. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Dare ai subagenti della seconda fase una finestra di contesto più grande, così tengono insieme analisi e modifiche.
[[slnc 350]]
Risposta B. Riassumere moduli, dipendenze e punti critici trovati nella fase 1 e iniettarli nel prompt di ogni subagente.
[[slnc 350]]
Risposta C. Istruire i subagenti a esplorare il meno possibile, fidandosi dei nomi dei file per individuare le dipendenze.
[[slnc 350]]
Risposta D. Lasciare a un unico agente entrambe le fasi, così l'esplorazione dei 300 file resta nel contesto di chi modifica.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la B.
[[slnc 350]]
La A è sbagliata. Non è un problema di spazio: i subagenti non hanno mai visto i risultati della fase 1.
[[slnc 350]]
La B è corretta. I subagenti non ereditano il contesto: senza il riassunto ripartono da zero (5.4-S3).
[[slnc 350]]
La C è sbagliata. Senza i risultati della fase 1 devono comunque scoprire ciò che serve: l'istruzione riduce l'esplorazione a scapito della correttezza.
[[slnc 350]]
La D è sbagliata. Riporta tutto l'output verboso nella stessa sessione, con il degrado del contesto che i subagenti servivano a evitare.
[[slnc 350]]
[[slnc 1400]]

## Domanda 13

Domanda 13, task statement 5.4.
[[slnc 700]]
Dopo tre ore di esplorazione interattiva di un monorepo, /context mostra il 92% della finestra occupato, per due terzi da output di Grep e Read. Le risposte cominciano a citare «pattern tipici» invece dei file trovati. I risultati chiave sono già in uno scratchpad su disco. Qual è il primo passo?
[[slnc 700]]
Risposta A. Eseguire /compact, eventualmente indicando cosa conservare, e far rileggere lo scratchpad per le domande successive.
[[slnc 350]]
Risposta B. Passare a un modello con una finestra di contesto più ampia, così i risultati trovati restano tutti disponibili.
[[slnc 350]]
Risposta C. Eseguire /clear e ripartire con una sessione pulita, ricostruendo l'esplorazione in modo più mirato.
[[slnc 350]]
Risposta D. Aggiungere al CLAUDE.md di progetto la regola «cita i file trovati, non pattern generici» e riprendere il lavoro.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. /compact riassume la storia piena di output di scoperta (5.4-S5); lo scratchpad conserva per esteso i dettagli che il riassunto può perdere.
[[slnc 350]]
La B è sbagliata. Rimanda il problema: il degrado dipende dalla massa di output verboso, che continua a crescere.
[[slnc 350]]
La C è sbagliata. Butta via tutto il contesto senza riassumerlo e costringe a rifare l'esplorazione.
[[slnc 350]]
La D è sbagliata. Un'istruzione sempre caricata non ripristina i dettagli già sommersi nel contesto.
[[slnc 350]]
[[slnc 1400]]

## Domanda 14

Domanda 14, task statement 3.2.
[[slnc 700]]
Il tech lead ha creato il comando /release-notes in ~/.claude/commands/release-notes.md. Dopo il merge, 9 sviluppatori su 10 riferiscono che il comando non esiste; per lui funziona. Il team vuole che chiunque cloni il repository lo abbia. Qual è l'intervento?
[[slnc 700]]
Risposta A. Registrare il comando in .claude/config.json con il percorso del file, così Claude Code lo carica per tutti.
[[slnc 350]]
Risposta B. Descrivere i passi del rilascio nel CLAUDE.md di progetto, così Claude li conosce in ogni sessione del team.
[[slnc 350]]
Risposta C. Chiedere a ogni sviluppatore di copiare il file nella propria ~/.claude/commands/ e annotarlo nel README.
[[slnc 350]]
Risposta D. Spostare il file in .claude/commands/release-notes.md nel repository e versionarlo con il codice.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Feature inesistente: non c'è un file di configurazione che registra i command; basta la posizione del file.
[[slnc 350]]
La B è sbagliata. Lo rende un'istruzione sempre caricata invece di un workflow su richiesta: occupa contesto in ogni sessione e non crea /release-notes.
[[slnc 350]]
La C è sbagliata. Funziona oggi, ma ogni modifica va ricopiata a mano su dieci macchine, e chi arriva domani non lo avrà.
[[slnc 350]]
La D è corretta. I command di progetto viaggiano con il repository; quelli in ~/.claude/commands/ sono personali (3.2-K1, 3.2-S1).
[[slnc 350]]
[[slnc 1400]]

## Domanda 15

Domanda 15, task statement 3.2.
[[slnc 700]]
La skill di progetto /review usa criteri di severità condivisi dal team. Uno sviluppatore vuole una versione più severa solo per sé, da usare sulle 3-4 PR critiche al mese, continuando a usare /review del team su tutte le altre. Propone di creare ~/.claude/skills/review/SKILL.md; due colleghi temono che cambi /review per tutti. Qual è la scelta corretta?
[[slnc 700]]
Risposta A. Aggiungere alla skill di progetto /review un argomento «strict» che attiva i criteri più severi a richiesta.
[[slnc 350]]
Risposta B. Aggiungere i criteri più severi al proprio ~/.claude/CLAUDE.md, così valgono solo nelle sue sessioni.
[[slnc 350]]
Risposta C. Creare la variante con un altro nome, ad esempio ~/.claude/skills/review-strict/SKILL.md.
[[slnc 350]]
Risposta D. Creare ~/.claude/skills/review/SKILL.md: i file personali non sono versionati, quindi i colleghi non ne risentono.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Cambia un artefatto condiviso per un'esigenza personale, e richiede l'accordo del team su una modifica che serve a uno solo.
[[slnc 350]]
La B è sbagliata. Restano fuori dal repository, ma si applicherebbero a ogni sessione e a ogni progetto, non solo alle review delle PR critiche.
[[slnc 350]]
La C è corretta. Con un nome diverso le due skill convivono: i colleghi non ne risentono, e lui sceglie PR per PR fra /review del team e /review-strict (3.2-K4).
[[slnc 350]]
La D è sbagliata. Per i colleghi è vero, ma a parità di nome la skill personale prevale su quella di progetto: per lui /review del team non sarebbe più raggiungibile, e non potrebbe usarlo sulle PR non critiche come vuole.
[[slnc 350]]
[[slnc 1400]]

## Domanda 16

Domanda 16, task statement 3.2.
Attenzione: le risposte corrette sono due.
[[slnc 700]]
Il CLAUDE.md di progetto è cresciuto a 1.400 righe: 200 di standard di codice validi ovunque e 1.200 con tre procedure (rilascio, migrazione del database, analisi di un incidente) che servono un paio di volte al mese. Il 40% del contesto iniziale di ogni sessione è occupato da queste procedure. Quali DUE interventi applicano il criterio corretto?
[[slnc 700]]
Risposta A. Lasciare nel CLAUDE.md di progetto le 200 righe di standard di codice validi in ogni sessione.
[[slnc 350]]
Risposta B. Spostare ciascuna delle tre procedure in una skill di progetto, invocata solo quando serve.
[[slnc 350]]
Risposta C. Spostare anche gli standard in una skill /standards, da invocare a inizio sessione per alleggerire l'avvio.
[[slnc 350]]
Risposta D. Spostare le tre procedure in file separati e includerle con @import, per rendere il CLAUDE.md modulare.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
Le risposte corrette sono la B e la A.
[[slnc 350]]
La A è corretta. Gli standard universali restano dove sono sempre caricati: se finissero in una skill, una sessione che non la invoca non li riceverebbe.
[[slnc 350]]
La B è corretta. Le skill sono workflow su richiesta: della skill la sessione conosce solo nome e descrizione finché non viene invocata (3.2-S5).
[[slnc 350]]
La C è sbagliata. L'errore opposto: uno standard universale affidato a una skill arriva solo se qualcuno la invoca o se Claude sceglie di caricarla, quindi non in ogni sessione.
[[slnc 350]]
La D è sbagliata. Rende il file modulare ma non condizionale: i file importati si caricano insieme al CLAUDE.md, e il 40% resta.
[[slnc 350]]
[[slnc 1400]]

## Domanda 17

Domanda 17, task statement 3.1.
[[slnc 700]]
In packages/billing/CLAUDE.md c'è la regola «importi solo in centesimi interi». Su 20 sessioni della settimana la regola è stata rispettata in 12 e ignorata in 8, e nessuno sa dire cosa distingua le une dalle altre. Uno sviluppatore propone di copiarla subito nel CLAUDE.md di root. Qual è il primo passo?
[[slnc 700]]
Risposta A. Lanciare /memory in una sessione che rispetta la regola e in una che la ignora, e confrontare i file caricati.
[[slnc 350]]
Risposta B. Spostare la regola nel ~/.claude/CLAUDE.md di ciascuno, così non dipende dalla cartella di lavoro.
[[slnc 350]]
Risposta C. Copiare la regola nel CLAUDE.md di root, così viene caricata all'avvio in ogni sessione del monorepo.
[[slnc 350]]
Risposta D. Riscrivere la regola in maiuscolo con un esempio di importo corretto, perché il modello la applichi con costanza.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Prima di intervenire serve la diagnosi: /memory mostra quali file di memoria sono caricati nella sessione (3.1-S4), e il confronto dice se la differenza sta lì. Per esempio, un CLAUDE.md di sottocartella arriva quando Claude lavora su file di quella cartella, non necessariamente all'avvio.
[[slnc 350]]
La B è sbagliata. Il livello utente non viaggia con il repository: ogni sviluppatore va configurato a mano, e la causa dell'incoerenza resta sconosciuta.
[[slnc 350]]
La C è sbagliata. Interviene prima di conoscere la causa, e carica in ogni sessione una regola che serve a un solo package.
[[slnc 350]]
La D è sbagliata. Prompt al posto di una diagnosi: se nelle 8 sessioni il file non era caricato, nessuna enfasi nel testo lo fa arrivare.
[[slnc 350]]
[[slnc 1400]]

## Domanda 18

Domanda 18, task statement 3.5.
[[slnc 700]]
Un team usa Claude Code per scrivere la normalizzazione degli indirizzi di una migrazione da 2,1 milioni di record. Dopo tre iterazioni con feedback del tipo "ancora non va sui casi strani", il 4% dei record di prova esce sbagliato, ogni volta su casi diversi, e nessuno sa dire quando il lavoro sarà finito. Qual è il passo successivo più efficace?
[[slnc 700]]
Risposta A. Passare in plan mode e far progettare a Claude un'architettura di normalizzazione prima di riscrivere la funzione.
[[slnc 350]]
Risposta B. Eseguire la normalizzazione sui 2,1 milioni di record e correggere a mano gli errori che emergono dai log.
[[slnc 350]]
Risposta C. Aggiungere al CLAUDE.md di progetto la regola «presta particolare attenzione ai casi limite degli indirizzi esteri e incompleti».
[[slnc 350]]
Risposta D. Scrivere una suite di test sui casi limite (CAP mancante, civico con lettera, null) e passare a Claude ogni fallimento.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Risolve un altro problema: l'incertezza non è architetturale (è una funzione sola), ma sul comportamento atteso nei casi limite.
[[slnc 350]]
La B è sbagliata. Sposta il problema in produzione: senza un criterio d'uscita, gli errori si scoprono dopo e costano di più.
[[slnc 350]]
La C è sbagliata. Prompt al posto di un criterio verificabile: non dice quali casi né quale output è atteso, quindi non cambia nulla di misurabile.
[[slnc 350]]
La D è corretta. L'iterazione guidata dai test trasforma un feedback vago in uno preciso (expected None, got '1970-01-01'), con l'output di ogni test fallito, e dà un criterio di "fatto" verificabile: quando la suite passa.
[[slnc 350]]
[[slnc 1400]]

## Domanda 19

Domanda 19, task statement 3.5.
[[slnc 700]]
Uno sviluppatore che non ha mai lavorato con cache distribuite chiede a Claude Code di "aggiungere una cache Redis all'API dei prezzi". Il codice passa la review, ma in produzione, per circa 40 minuti dopo ogni aggiornamento del listino, i clienti vedono prezzi vecchi. Nella retrospettiva emerge che nessuno aveva deciso una politica di invalidazione. Per il prossimo componente in un dominio poco noto, quale pratica avrebbe intercettato il problema prima del codice?
[[slnc 700]]
Risposta A. Impostare per regola di team un TTL di 60 secondi su tutte le chiavi di cache dei componenti nuovi.
[[slnc 350]]
Risposta B. Far rivedere a Claude il codice nella stessa sessione prima del merge, con una checklist sui rischi di produzione.
[[slnc 350]]
Risposta C. L'interview pattern: chiedere a Claude di fare lui le domande prima di implementare (invalidazione, guasti di Redis).
[[slnc 350]]
Risposta D. Fornire 2-3 esempi di input e output della cache, così il comportamento atteso dopo un aggiornamento è esplicito.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Corregge il sintomo di questo caso, non la pratica: nel prossimo dominio il requisito dimenticato sarà un altro.
[[slnc 350]]
La B è sbagliata. La self-review nella stessa sessione condivide i presupposti di chi ha scritto il codice: un requisito che non c'era non emerge.
[[slnc 350]]
La C è corretta. Il requisito mancava a entrambi: domande come «invalidazione su evento o TTL?», «cosa succede se Redis non risponde?», «scritture concorrenti?» fanno emergere le scelte che il prompt non conteneva, prima di scrivere codice.
[[slnc 350]]
La D è sbagliata. Gli esempi chiariscono una trasformazione già definita. Qui nessuno sapeva che serviva una politica di invalidazione, quindi nessun esempio l'avrebbe contenuta.
[[slnc 350]]
[[slnc 1400]]

## Domanda 20

Domanda 20, task statement 3.5.
Attenzione: le risposte corrette sono due.
[[slnc 700]]
Durante un refactoring restano aperti quattro problemi: (1) la validazione di vat_number rifiuta valori che il database accetta; (2) la colonna vat_number va portata da VARCHAR(11) a VARCHAR(16) per le partite IVA estere; (3) un refuso in un messaggio di log del modulo di export; (4) un test intermittente nel modulo delle notifiche. Quali DUE modi di procedere sono corretti? (Scegline due.)
[[slnc 700]]
Risposta A. Mettere tutti e quattro i problemi in un unico messaggio, così Claude vede il quadro e servono meno iterazioni.
[[slnc 350]]
Risposta B. Correggere prima (1) e poi (2), in due messaggi distinti, così ogni modifica si verifica in modo isolato.
[[slnc 350]]
Risposta C. Descrivere (1) e (2) in un unico messaggio dettagliato, perché la correzione di uno cambia l'altra.
[[slnc 350]]
Risposta D. Correggere (3) e (4) uno alla volta, in messaggi separati, verificando ciascuna correzione da sola.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
Le risposte corrette sono la C e la D.
[[slnc 350]]
La A è sbagliata. Mescola problemi indipendenti con problemi che interagiscono: la verifica diventa confusa e un fallimento non dice quale correzione l'ha causato.
[[slnc 350]]
La B è sbagliata. La sequenza è il trattamento giusto per problemi indipendenti, non per questi: la validazione scritta pensando a 11 caratteri va rivista dopo il cambio di schema.
[[slnc 350]]
La C è corretta. Validazione e schema dello stesso campo interagiscono: corretti in sequenza, la prima correzione andrebbe rifatta dopo la seconda.
[[slnc 350]]
La D è corretta. Sono indipendenti fra loro e dagli altri due: una correzione per volta si verifica isolata e non sporca il contesto.
[[slnc 350]]
[[slnc 1400]]

Fine della parte 2 del quiz su claude code team config.
