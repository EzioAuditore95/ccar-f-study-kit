# Ripasso flash: dai un nome al distrattore

<!-- generato da build_quiz.py dall'esercizio di #esame: non modificare a mano. -->

Dodici risposte sbagliate prese dagli item di studio, ciascuna con il suo scenario in una riga. Per ognuna, prova a dire a quale famiglia appartiene prima di sentire la soluzione.
[[slnc 700]]
Le cinque famiglie sono: 1, prompt al posto di una garanzia; 2, sovra-ingegnerizzazione; 3, risolve un altro problema; 4, feature inesistente, o fraintesa; 5, sopprime il segnale.
[[slnc 1400]]

## Caso 1

Caso 1. Agente di debug: il system prompt vieta i comandi git, ma in 2 run su 20 ha eseguito git commit.
[[slnc 700]]
La risposta proposta: Ripetere il divieto nel system prompt, in maiuscolo e in due punti, spiegando che i commit li fa la CI.
Quale famiglia?
[[slnc 5000]]
È la famiglia: prompt al posto di una garanzia. Più enfasi resta un'istruzione: abbassa la frequenza, non porta le violazioni a zero.
[[slnc 1400]]

## Caso 2

Caso 2. L'agente escala il 18% dei resi fuori finestra come «policy gap», ma la policy è chiara: fuori finestra il reso non si fa.
[[slnc 700]]
La risposta proposta: Addestrare un classificatore sui ticket storici che decide l'escalation al posto del modello, con criteri appresi dai dati.
Quale famiglia?
[[slnc 5000]]
È la famiglia: sovra-ingegnerizzazione. Un confine mal descritto nel prompt si corregge con un esempio, non con un modello addestrato da mantenere.
[[slnc 1400]]

## Caso 3

Caso 3. Nella seconda fase di una migrazione i subagenti rifanno l'esplorazione: il 45% delle loro chiamate sono Glob e Grep.
[[slnc 700]]
La risposta proposta: Dare ai subagenti della seconda fase una finestra di contesto più grande, così tengono insieme analisi e modifiche.
Quale famiglia?
[[slnc 5000]]
È la famiglia: risolve un altro problema. Lo spazio non c'entra: i subagenti non hanno mai ricevuto i risultati della fase 1.
[[slnc 1400]]

## Caso 4

Caso 4. La regola .claude/rules/terraform.md, con applies_to nel frontmatter, si carica nel 100% delle sessioni.
[[slnc 700]]
La risposta proposta: Aggiungere al frontmatter alwaysApply: false, che disattiva il caricamento automatico della regola fuori dai file indicati da applies_to.
Quale famiglia?
[[slnc 5000]]
È la famiglia: feature inesistente, o fraintesa. alwaysApply viene da altri strumenti: in Claude Code il campo che attiva una regola per file è paths.
[[slnc 1400]]

## Caso 5

Caso 5. lookup_order restituisce «Operation failed» sia per i timeout sia per gli ordini inesistenti.
[[slnc 700]]
La risposta proposta: Far restituire al tool una lista vuota per ogni errore, così l'agente smette di ritentare e risponde subito.
Quale famiglia?
[[slnc 5000]]
È la famiglia: sopprime il segnale. Il timeout diventa «nessun ordine»: il cliente riceve una risposta falsa e l'errore sparisce dai log.
[[slnc 1400]]

## Caso 6

Caso 6. Il ciclo esce quando il testo contiene «completato»: il 6% delle conversazioni si chiude prima del rimborso.
[[slnc 700]]
La risposta proposta: Alzare il limite da 10 a 30 turni, così il modello ha margine per completare il rimborso prima di uscire.
Quale famiglia?
[[slnc 5000]]
È la famiglia: risolve un altro problema. Le conversazioni non si chiudono per mancanza di turni, ma perché il parsing del testo dà la fine troppo presto.
[[slnc 1400]]

## Caso 7

Caso 7. Il worker «recensioni» va in timeout nel 6% dei run, mentre gli altri tre completano.
[[slnc 700]]
La risposta proposta: Propagando l'eccezione a un handler di primo livello che ferma il workflow e avvisa l'operatore.
Quale famiglia?
[[slnc 5000]]
È la famiglia: sopprime il segnale. Un guasto solo ferma tutto: si buttano tre risultati validi su quattro invece di gestire il fallimento.
[[slnc 1400]]

## Caso 8

Caso 8. Controllo di sicurezza pre-merge, con gli sviluppatori in attesa, e audit notturno: il manager vuole spostare tutto in batch.
[[slnc 700]]
La risposta proposta: Entrambi in batch, con ripiego sulla chiamata sincrona se il batch supera i 10 minuti.
Quale famiglia?
[[slnc 5000]]
È la famiglia: sovra-ingegnerizzazione. Un meccanismo di ripiego per far sembrare veloce il batch: spesso si pagano due chiamate, quando bastava lasciare sincrono il pre-merge.
[[slnc 1400]]

## Caso 9

Caso 9. La stessa regola Terraform si carica in tutte le sessioni, anche quando si toccano solo file Python.
[[slnc 700]]
La risposta proposta: Rinominare il file in terraform.tf.md, così Claude Code associa la regola ai file con la stessa estensione e la carica solo su quelli.
Quale famiglia?
[[slnc 5000]]
È la famiglia: feature inesistente, o fraintesa. Il nome del file non decide quando una regola si attiva: conta solo il campo paths.
[[slnc 1400]]

## Caso 10

Caso 10. La soglia dei 500 € è nel prompt e in un hook; in 200 conversazioni di test l'hook non è mai scattato.
[[slnc 700]]
La risposta proposta: Sostituire l'hook con tre esempi few-shot di rimborsi oltre soglia rifiutati, più leggeri da mantenere di un hook.
Quale famiglia?
[[slnc 5000]]
È la famiglia: prompt al posto di una garanzia. Gli esempi migliorano il giudizio, ma non rendono impossibile la chiamata: con dei soldi in gioco serve la garanzia.
[[slnc 1400]]

## Caso 11

Caso 11. Escalation sotto una confidenza di 0,7: il 30% dei casi semplici va agli operatori, e passano 12 eccezioni di policy.
[[slnc 700]]
La risposta proposta: Aggiungere l'analisi del sentiment alla confidenza, ed escalare se uno dei due segnali scatta, per coprire più casi.
Quale famiglia?
[[slnc 5000]]
È la famiglia: risolve un altro problema. Né il sentiment né la confidenza misurano se la policy copre il caso: si sommano due segnali che non c'entrano.
[[slnc 1400]]

## Caso 12

Caso 12. Dopo la scoperta su 220 file, /context mostra l'84% della finestra occupato da output di ricerca.
[[slnc 700]]
La risposta proposta: Aggiungere al CLAUDE.md di progetto l'istruzione di leggere solo le prime 50 righe di ogni file, così l'output della scoperta resta contenuto.
Quale famiglia?
[[slnc 5000]]
È la famiglia: sopprime il segnale. Taglia informazione alla fonte: gli usi del client possono essere ovunque nel file, e la mappa ne uscirebbe incompleta senza che nessuno lo sappia.
[[slnc 1400]]

Fine del ripasso. Le famiglie che hai confuso sono quelle da cercare nei razionali dei quiz.
