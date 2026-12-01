# I sei scenari ufficiali

All'esame vengono estratti quattro di questi sei contesti, e tutti gli item nascono da lì. In questo episodio li raccontiamo uno per uno, come casi di studio: di che cosa parla lo scenario, quali domini tocca, che cosa il repository ha già costruito, e su che cosa conviene ripassare.

[[slnc 800]]

## Scenario uno: l'agente di risoluzione per il supporto clienti

Un agente che risolve richieste dei clienti usando tool MCP collegati ai sistemi del backend. L'obiettivo dichiarato è l'ottanta per cento di risoluzione al primo contatto. Domini principali: uno, due e cinque.

Cosa portarsi dietro dal repository. Il prerequisito di verifica del cliente e la soglia dei cinquecento euro, scritti in un hook PreToolUse. Le date normalizzate in un hook PostToolUse. Errori strutturati, con categoria e possibilità di ritentare. Criteri di escalation insegnati con esempi few-shot, e un handoff completo verso l'umano. La gestione di un cliente frustrato che insiste. E i fatti del caso scritti dal codice, non ricostruiti dal modello.

Da ripassare: il system prompt che scavalca le descrizioni dei tool, i tool vincolati, e il primo passo forzato con tool_choice. E come si indagano in parallelo più richieste nello stesso messaggio, che nel repository è solo teoria.

Domanda da farsi in ogni item di questo scenario: la regola riguarda soldi o identità? Se sì, va nel codice.

[[slnc 800]]

## Scenario due: generazione di codice con Claude Code

Claude Code nel flusso di sviluppo di una squadra. Domini principali: tre e cinque.

Cosa portarsi dietro. La gerarchia dei file CLAUDE.md con gli import. Le regole nella cartella rules con i glob nel campo paths. Command e skill, con il fork, gli strumenti consentiti e il suggerimento degli argomenti. Plan mode contro esecuzione diretta. Tutto verificato dal vivo.

Da ripassare: il raffinamento iterativo. Esempi di input e output quando la prosa viene interpretata in modi diversi; test scritti prima quando saltano fuori casi limite; l'interview pattern per un dominio nuovo; un solo messaggio per correzioni che interagiscono, una alla volta per problemi indipendenti.

Domanda da farsi: chi riceve questa configurazione, e quando entra nel contesto?

[[slnc 800]]

## Scenario tre: il sistema di ricerca multi-agente

Un coordinator con subagenti per ricerca, analisi, sintesi e report. Domini principali: uno, due e cinque.

Cosa portarsi dietro. Ricercatori in parallelo. Contesto passato esplicitamente al sintetizzatore. Timeout restituiti con i risultati parziali. Conflitti annotati dai ricercatori e riconciliati dal coordinator prima della sintesi. Dati che cambiano nel tempo, distinti dai conflitti. Sessioni riprese e biforcate. Più la decomposizione, l'aggregazione e i confini dei pezzi dai task precedenti, e la selezione dinamica della pipeline.

Da ripassare: il ciclo di raffinamento e la copertura incompleta. È la domanda d'esempio numero sette della guida: un report su un tema ampio con tre sottotemi tutti sulle arti visive. La colpa non è dei subagenti, che hanno lavorato bene. È della decomposizione del coordinator, visibile nei log.

Domanda da farsi: in quale passaggio si è persa l'informazione?

[[slnc 800]]

## Scenario quattro: produttività degli sviluppatori

Esplorare codebase sconosciute con i tool built-in e con MCP. Domini principali: due, tre e uno.

Cosa portarsi dietro. La sequenza Glob, poi Grep, poi Read, osservata dal vivo. Modifiche mirate con Edit. Un server MCP con risorse. Il subagente di esplorazione e le skill in fork per tenere pulito il contesto. Uno scratchpad per gli appunti. Il comando compact e i riassunti tra una fase e l'altra, misurati. E il recupero dopo un crash grazie a un manifest.

Da ripassare: il piano adattivo su un sistema legacy, riscritto a ogni scoperta, e il tracciamento di una funzione attraverso i suoi wrapper, con Grep in due passi. Per i compiti ripetitivi e il codice di contorno, attenzione a una trappola dell'SDK: con setting_sources vuoto, nessuna configurazione di progetto viene caricata.

Domanda da farsi: questo output serve nel contesto principale, o solo il suo risultato?

[[slnc 800]]

## Scenario cinque: Claude Code in integrazione continua

Review automatica e generazione di test dentro una pipeline. Domini principali: tre e quattro.

Cosa portarsi dietro. Il flag meno p per l'esecuzione non interattiva. output-format json con json-schema. Il CLAUDE.md del repository come fonte dei criteri di review. Criteri espliciti. Passate multiple, per file e di integrazione, misurate. E il rerun con i commenti precedenti nel contesto, per non duplicarli.

Da ripassare: la generazione di test in CI, e la differenza tra una self-review nella stessa sessione e una review fatta da un'istanza indipendente, che vede meglio. Più i few-shot per il formato e per i falsi positivi, e il campo detected_pattern.

Domanda da farsi: qualcuno sta aspettando questo risultato? Se no, si può usare il batch.

[[slnc 800]]

## Scenario sei: estrazione di dati strutturati

Estrarre dati da documenti non strutturati, con validazione JSON. Domini principali: quattro e cinque.

Cosa portarsi dietro. L'enum con other, i campi nullable, Pydantic con retry, i few-shot misurati, la revisione umana, l'accuratezza per segmento, il campione stratificato, e il ciclo dei batch, simulato.

Da ripassare: la calibrazione della confidenza su un insieme etichettato di dimensione realistica. Una soglia di confidenza non calibrata è un distrattore frequente.

Domanda da farsi: questo errore è sicuro di sé? Se sì, nessuna soglia lo vede: serve la misura per segmento.

[[slnc 800]]

## Un'ultima nota sui nomi

La guida chiama Task il tool con cui il coordinator lancia i subagenti, e dice che la lista degli strumenti consentiti del coordinator deve includerlo. Nel motore usato nel repository lo stesso tool si chiama Agent. All'esame vale il nome della guida. La sostanza è la stessa: la delega è una chiamata di tool, e va abilitata esplicitamente.

[[slnc 1000]]

## Riepilogo

Sei scenari: supporto clienti, generazione di codice, ricerca multi-agente, produttività degli sviluppatori, integrazione continua, estrazione di dati. All'esame ne escono quattro.
Per ognuno, una domanda guida. Soldi o identità? Chi riceve la configurazione? Dove si è persa l'informazione? Serve l'output o solo il risultato? Qualcuno aspetta? L'errore è sicuro di sé?

Da qui in poi la serie prosegue con i quiz audio.
