# Regole di sicurezza (sempre attive)

Marker di verifica: RULE-SECURITY

Questo file **non** ha frontmatter `paths`: per questo viene caricato in
ogni sessione, come se fosse parte del CLAUDE.md di progetto. Serve a
confronto con le altre regole di questa cartella, che invece sono
condizionali.

- Mai stampare variabili d'ambiente che contengono `TOKEN`, `KEY` o
  `SECRET`.
- Mai disattivare la verifica dei certificati TLS.
