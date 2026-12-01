# Contribuire

Grazie per voler migliorare il kit. Il contributo più utile è anche il più
semplice: **una issue** quando un item è ambiguo, una risposta è
discutibile o la teoria dice qualcosa di sbagliato o superato (l'SDK e
Claude Code cambiano in fretta). Indica l'`id` dell'item (es. `se12`) o il
file e la sezione (es. `ci_code_review/CONCETTI.md` §9), e se puoi la
fonte: la guida d'esame o la documentazione ufficiale.

Per le pull request valgono le convenzioni di [`CLAUDE.md`](CLAUDE.md),
che sono le stesse seguite per costruire il repository. In breve:

## Un task

- Una cartella per task, con un `CONCETTI.md` in italiano: concetti
  numerati, una sezione "Elementi tecnici del codice", una mappa
  concetti → codice e un "concetto centrale da portarsi a casa". In cima,
  il Task Statement della guida a cui si collega.
- Commenti nel codice che rimandano alle sezioni (`# CONCETTO 2: ...`).
- Quando ha senso, doppia implementazione: script SDK e gemello
  `*_raw_api.py` con lo stesso risultato osservabile.
- Test offline (nessuna chiamata a Claude) per la logica deterministica.
- Aggiornare l'indice `CONCETTI.md` alla root e il blueprint.

## Un item di verifica

Gli item vivono nel blocco `<script type="application/json"
id="quiz-bank">` in fondo a `blueprint-agentico.html`:

```json
{"id":"xx1","domain":"1.1","type":"single",
 "stem":"...","opts":[["A","testo","perché è giusta/sbagliata"], ...],
 "answer":["A"]}
```

- **Scenario di produzione, non definizione**: lo stem porta numeri (un
  tasso d'errore, una latenza, un estratto di log) e chiede l'intervento
  più efficace, la causa più probabile o il primo passo.
- **Quattro opzioni plausibili**, di lunghezza simile, ognuna con il suo
  razionale. I distrattori seguono le cinque famiglie del briefing
  d'esame (prompt al posto di una garanzia, sovra-ingegnerizzazione,
  risolve un altro problema, feature inesistente, sopprime il segnale).
- La corretta può restare `"A"`: il renderer mescola le opzioni.
- `domain` è il Task Statement misurato (`"4.3"`).
- **Mai copiare domande reali d'esame.** Gli item sono originali.

## Lingua

Il materiale didattico è in italiano, con linguaggio semplice e diretto.
Issue e PR vanno bene anche in inglese.
