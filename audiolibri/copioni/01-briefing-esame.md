# Briefing d'esame

Prima dei concetti, la prova. Com'è fatta, quanto tempo c'è, e che forma hanno le domande. Conoscere il formato non sostituisce lo studio, ma evita di sprecare quello che sai.

[[slnc 800]]

## I numeri della prova

L'esame si chiama Claude Certified Architect, Foundations, sigla CCAR-F, versione uno punto zero.

Gli item sono sessanta. Sono a scelta multipla, e alcuni a risposta multipla: ogni item dichiara quante risposte selezionare, quindi non devi indovinarlo.

Il tempo è di centoventi minuti. Vuol dire due minuti per item, in media. Non c'è spazio per rileggere l'intero scenario ogni volta: conviene leggerlo bene la prima.

La struttura è a scenari. Ci sono sei scenari nel banco, e all'esame ne escono quattro a caso. Ogni scenario porta con sé più item.

La soglia è settecentoventi, su una scala che va da cento a mille. Il report finale mostra anche la percentuale per dominio.

[[slnc 800]]

## I cinque domini

La guida divide l'esame in cinque domini, con pesi diversi.

Uno: architettura agentica e orchestrazione. Ventisette per cento. È il dominio più pesante.
Due: progettazione dei tool e integrazione MCP. Diciotto per cento.
Tre: configurazione e workflow di Claude Code. Venti per cento.
Quattro: prompt engineering e output strutturato. Venti per cento.
Cinque: gestione del contesto e affidabilità. Quindici per cento.

Ogni dominio è diviso in task statement numerati, trenta in tutto. Negli episodi sentirai citare i task statement così: "task statement uno punto uno", "quattro punto tre". Sono gli obiettivi reali che l'esame misura.

[[slnc 800]]

## Che forma hanno le domande

Le domande non chiedono definizioni. Non troverai "che cos'è un subagente".

Troverai un contesto di produzione con dei numeri dentro: una percentuale di errore, una latenza, un estratto di log. E una domanda che chiede una di tre cose: l'intervento più efficace, la causa più probabile, oppure il primo passo.

Le opzioni sono quasi tutte plausibili. Questa è la parte difficile. La risposta corretta non è la più completa in assoluto. È quella proporzionata, che agisce sulla causa indicata nello scenario.

[[slnc 800]]

## La regola dei log

Una regola di lettura vale da sola parecchi punti.

Quando lo scenario cita dei log, la causa è quasi sempre dentro i log, non nel comportamento descritto a parole.

Nell'item d'esempio ufficiale sul sistema di ricerca, il report finale copre male l'argomento. Viene spontaneo incolpare i subagenti che hanno cercato le fonti. Ma i log mostrano la decomposizione fatta dal coordinator: è lì che un pezzo dell'argomento è sparito. I subagenti hanno lavorato bene su quello che gli è stato dato. Le tre opzioni che incolpano loro sono tutte sbagliate.

Quindi: quando ci sono dei log, leggili come un investigatore, prima di guardare le risposte.

[[slnc 800]]

## Le parole della domanda finale

La frase con cui si chiude lo scenario dice che tipo di risposta cercare, prima ancora di leggere le opzioni.

"Il primo passo" chiede di diagnosticare o misurare prima di cambiare qualcosa. Per esempio controllare quali istruzioni sono davvero caricate, o misurare l'accuratezza per segmento prima di intervenire.

"L'intervento più efficace" chiede di agire sulla causa, con la leva più piccola che basta.

"La causa più probabile" ti rimanda ai log citati.

Se nello scenario compaiono soldi, identità, oppure parole come "garantire" e "deterministico", la risposta è una garanzia scritta nel codice, non un'istruzione al modello.

I vincoli, come "senza togliere la verifica" o "mantenendo la latenza", servono a eliminare opzioni che altrimenti sarebbero giuste.

E quando la domanda dice "scegline due", cerca due leve complementari, non due varianti della stessa idea.

[[slnc 800]]

## La lunghezza non è un indizio

Un'ultima avvertenza. Negli item di studio del dossier, la risposta corretta è l'opzione più lunga solo nel ventiquattro per cento dei casi. Circa quanto il caso. Non scegliere una risposta perché sembra più completa: giudica il meccanismo.

[[slnc 1000]]

## Riepilogo

Sessanta item, centoventi minuti, quattro scenari su sei, soglia settecentoventi.
Le domande sono scenari di produzione con numeri, e chiedono l'intervento più efficace, la causa più probabile o il primo passo.
Se ci sono log, la causa è nei log.
Soldi, identità e "garantire" chiedono codice, non prompt.

Il prossimo episodio è dedicato alle risposte sbagliate: le cinque famiglie di distrattori.
