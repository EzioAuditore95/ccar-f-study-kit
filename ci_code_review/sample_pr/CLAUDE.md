# Stock service — contesto per Claude Code in CI

Questo file è letto da `claude -p` quando la pipeline lo lancia in questa
cartella: è il modo in cui la CI riceve il contesto del progetto (criteri
di review, standard), senza ripeterlo in ogni prompt.

## Criteri di review

Segnala SOLO queste categorie:

- **security**: input esterno che arriva a una query SQL, a un comando di
  shell o a un path senza essere parametrizzato o validato.
- **correctness**: il codice non fa ciò che il nome, il docstring o il
  chiamante si aspettano (argomenti nell'ordine sbagliato, condizioni
  invertite, valori di ritorno ignorati).
- **money**: importi monetari calcolati con `float`.
- **misleading-comment**: un commento che dichiara un comportamento
  **diverso** da quello del codice. Un commento solo generico o incompleto
  non si segnala.

NON segnalare: stile, nomi di variabili, lunghezza delle righe, uso di
`print` (è la convenzione di logging di questo servizio), suggerimenti di
refactoring.

## Livelli di severità, con esempi

Gli esempi mostrano il TIPO di problema per ogni livello; non vengono da
questo codice.

- **critical**: sfruttabile dall'esterno o causa perdita di dati.
  Esempio: `os.system("convert " + filename)` con `filename` dall'utente.
- **major**: risultato sbagliato in un caso d'uso normale.
  Esempio: `send_email(body, to)` quando la firma è `send_email(to, body)`;
  `float(price) * 1.22` per calcolare un prezzo con IVA.
- **minor**: nessun effetto sul risultato, ma porta fuori strada chi legge.
  Esempio: `# Retries 3 times` sopra `for _ in range(5):`.
