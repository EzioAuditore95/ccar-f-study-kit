# Quiz: decision_making

<!-- generato da build_quiz.py: non modificare a mano. anchor: task-decision-making -->

Quiz audio sul task decision making. 6 domande.
[[slnc 700]]
Smistamento di ticket di supporto: quattro ticket reali, otto azioni finali possibili. Gli item mettono a confronto chi decide (codice o modello) e come si garantisce la forma dell'output che alimenta il codice a valle.
[[slnc 700]]
Per ogni domanda ascolti le quattro risposte, poi c'è una pausa per scegliere. Se ti serve più tempo, metti in pausa il lettore.
[[slnc 1400]]

## Domanda 1

Domanda 1, task statement 1.1.
[[slnc 700]]
Il regolamento rimborsi è fisso, cambia due volte l'anno e il team compliance chiede che ogni decisione sia riproducibile e ricostruibile a posteriori senza dipendere da una chiamata al modello. Quale architettura scegli?
[[slnc 700]]
Risposta A. Claude decide l'azione e un secondo prompt verifica che la decisione rispetti il regolamento.
[[slnc 350]]
Risposta B. Un unico prompt con l'intero regolamento in contesto, temperatura a 0 e log di ogni risposta.
[[slnc 350]]
Risposta C. Claude riceve il ticket grezzo e sceglie direttamente uno degli otto tool azione disponibili.
[[slnc 350]]
Risposta D. Claude classifica il ticket con output strutturato; un albero if/elif in codice sceglie l'azione.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Aggiunge un secondo passaggio probabilistico per controllarne uno probabilistico: nessuna garanzia in più, costo e latenza doppi.
[[slnc 350]]
La B è sbagliata. La temperatura riduce la varianza, non la elimina, e il regolamento in prosa non è comunque una regola verificabile in test; il log registra la decisione ma non la rende riproducibile.
[[slnc 350]]
La C è sbagliata. Decisione presa dentro il modello: non riproducibile fra run e non testabile senza chiamarlo. Serve dove le eccezioni sono troppe per un albero, non qui.
[[slnc 350]]
La D è corretta. La parte che deve essere auditabile e riproducibile è la decisione: tenerla nel codice la rende testabile offline e identica a ogni esecuzione.
[[slnc 350]]
[[slnc 1400]]

## Domanda 2

Domanda 2, task statement 4.3.
[[slnc 700]]
Un'estrazione riceve 2.000 documenti al giorno di tipo ignoto e dispone di tre tool con schemi diversi (fattura, contratto, scontrino). Oggi il 3% dei documenti riceve una risposta in prosa invece di una chiamata di tool. Quale configurazione dà la garanzia che il modello chiami sempre uno dei tre?
[[slnc 700]]
Risposta A. tool_choice: "any", lasciando al modello la scelta fra i tre schemi.
[[slnc 350]]
Risposta B. tool_choice: "auto", con descrizioni dei tre tool che spiegano quando usarli.
[[slnc 350]]
Risposta C. tool_choice forzato su extract_invoice, il tipo più frequente fra i documenti.
[[slnc 350]]
Risposta D. tool_choice: "auto" più l'istruzione nel prompt di chiamare un tool per ogni documento.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Obbliga a chiamare un tool lasciando al modello quale: è esattamente il caso «deve produrre struttura, ma lo schema giusto dipende dal documento».
[[slnc 350]]
La B è sbagliata. Descrizioni migliori aiutano a scegliere il tool, ma con auto il modello può legittimamente rispondere con testo: nessuna garanzia di output strutturato.
[[slnc 350]]
La C è sbagliata. Forza un solo schema: garantisce la struttura ma applica quella sbagliata a contratti e scontrini.
[[slnc 350]]
La D è sbagliata. Ricade sull'aderenza del modello quando la configurazione offre già un vincolo.
[[slnc 350]]
[[slnc 1400]]

## Domanda 3

Domanda 3, fondamenti tecnici.
[[slnc 700]]
Nella versione Agent SDK dello stesso classificatore hai dichiarato output_format con uno schema JSON. Il codice attuale fa json.loads sul testo dell'ultimo messaggio e fallisce nel 2% dei run, quando il modello aggiunge una frase prima del JSON. Dove va letto il risultato validato?
[[slnc 700]]
Risposta A. Con json.loads sull'ultimo TextBlock, dopo avere tolto il testo prima della prima graffa.
[[slnc 350]]
Risposta B. Da un tool custom di estrazione aggiunto alla sessione, leggendone l'input dai messaggi.
[[slnc 350]]
Risposta C. In ResultMessage.structured_output, che l'SDK consegna già validato e deserializzato.
[[slnc 350]]
Risposta D. Dall'input del ToolUseBlock che l'SDK usa internamente per produrre l'output strutturato.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la C.
[[slnc 350]]
La A è sbagliata. Torna a trattare l'output come testo da ripulire, cioè proprio ciò che lo schema serve a evitare.
[[slnc 350]]
La B è sbagliata. È il meccanismo dell'API grezza; l'SDK espone la stessa garanzia in forma dichiarativa con output_format.
[[slnc 350]]
La C è corretta. È il canale documentato: il motore valida contro lo schema e consegna un dict pronto, senza json.loads sul testo. (Item sull'SDK: la guida non lo misura direttamente.)
[[slnc 350]]
La D è sbagliata. Dipende da un dettaglio implementativo non documentato: può cambiare fra versioni senza preavviso.
[[slnc 350]]
[[slnc 1400]]

## Domanda 4

Domanda 4, task statement 4.4.
[[slnc 700]]
L'estrazione di fatture usa tool use con schema JSON: zero errori di sintassi in 5.000 documenti. Il 4% delle fatture però ha righe che non sommano al totale estratto. Qual è l'intervento corretto?
[[slnc 700]]
Risposta A. Estrarre calculated_total, confrontarlo in codice con stated_total e ritentare citando l'errore.
[[slnc 350]]
Risposta B. Forzare tool_choice sul tool di estrazione, così ogni fattura passa dallo schema e non da testo libero.
[[slnc 350]]
Risposta C. Alzare max_tokens e abbassare la temperatura, così le fatture lunghe vengono estratte per intero.
[[slnc 350]]
Risposta D. Rendere obbligatori tutti i campi dello schema, così il modello non può saltare righe della fattura.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Lo schema elimina gli errori di sintassi, non quelli di semantica: serve una validazione sul significato e un retry che dica al modello cosa non torna.
[[slnc 350]]
La B è sbagliata. La conformità allo schema è già garantita: il problema non è se il tool viene chiamato.
[[slnc 350]]
La C è sbagliata. Non ci sono risposte troncate: i documenti vengono estratti per intero, con valori sbagliati.
[[slnc 350]]
La D è sbagliata. Costringe il modello a riempire campi assenti dal documento, aumentando le invenzioni invece di ridurle.
[[slnc 350]]
[[slnc 1400]]

## Domanda 5

Domanda 5, task statement 4.2.
[[slnc 700]]
I ticket ambigui («l'app crasha quando provo a pagare») vengono classificati ora billing ora technical: il 12% di questi ticket cambia categoria fra due run sullo stesso testo. Le descrizioni delle categorie nel prompt sono già dettagliate. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Aggiungere un valore enum unclear per i casi al confine, smistandoli a una revisione umana.
[[slnc 350]]
Risposta B. Classificare tre volte lo stesso ticket e tenere la maggioranza, così la scelta resta stabile.
[[slnc 350]]
Risposta C. Aggiungere «sii conservativo, classifica solo con alta confidenza» in coda alle descrizioni.
[[slnc 350]]
Risposta D. Aggiungere 2-4 few-shot sui casi ambigui, che mostrano perché si sceglie una categoria e non l'altra.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la D.
[[slnc 350]]
La A è sbagliata. Utile quando il caso è davvero indeterminabile dal testo; qui una risposta corretta esiste, e questo la rimanda a valle invece di ottenerla.
[[slnc 350]]
La B è sbagliata. Triplica il costo per stabilizzare un confine mal definito, senza definirlo: la varianza cala, l'errore sistematico resta.
[[slnc 350]]
La C è sbagliata. Istruzione vaga: non sposta il confine fra le due categorie, che è il punto in discussione.
[[slnc 350]]
La D è corretta. I casi al confine sono difficili da definire in prosa: gli esempi mostrano il criterio e permettono al modello di generalizzarlo a casi nuovi.
[[slnc 350]]
[[slnc 1400]]

## Domanda 6

Domanda 6, task statement 2.3.
[[slnc 700]]
Il triage è cresciuto: un unico agente espone 18 tool azione, ognuno con descrizione dettagliata e senza sovrapposizioni. Il tool corretto viene scelto nell'80% dei casi. Qual è l'intervento più efficace?
[[slnc 700]]
Risposta A. Partizionare i tool per ruolo, 4-5 per agente specializzato, e far scegliere prima il ruolo.
[[slnc 350]]
Risposta B. Riscrivere le descrizioni dei 18 tool aggiungendo esempi di input e casi limite per ognuno.
[[slnc 350]]
Risposta C. Impostare tool_choice: "any", così l'agente chiama un tool a ogni turno invece di esitare.
[[slnc 350]]
Risposta D. Consolidare i 18 tool in uno solo con un parametro enum action, così la scelta è unica.
[[slnc 350]]
Pensaci.
[[slnc 6000]]
La risposta corretta è la A.
[[slnc 350]]
La A è corretta. Con descrizioni già buone, il fattore che degrada la selezione è il numero di alternative: ridurre lo spazio di scelta di ogni agente è l'intervento sulla causa.
[[slnc 350]]
La B è sbagliata. È l'intervento giusto quando le descrizioni sono povere o sovrapposte: qui sono già dettagliate e differenziate.
[[slnc 350]]
La C è sbagliata. Garantisce che un tool venga chiamato, non che sia quello giusto: il problema è la scelta, non la forma.
[[slnc 350]]
La D è sbagliata. Sposta la scelta dentro un parametro, dove il modello perde le descrizioni per-tool che sono il principale segnale di selezione.
[[slnc 350]]
[[slnc 1400]]

Fine del quiz su decision making.
