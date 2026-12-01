---
name: analyze-deps
description: Mappa le dipendenze interne di un package del monorepo (chi importa chi, quali moduli escono dal package). Da usare prima di un refactoring o di una migrazione, quando serve sapere cosa si rompe toccando un modulo.
context: fork
allowed-tools: Read, Grep, Glob
argument-hint: "<nome-package, es. payments>"
---

# Analisi delle dipendenze di `$ARGUMENTS`

Esplora il package `packages/$ARGUMENTS/`:

1. Con Glob elenca tutti i moduli Python del package.
2. Con Grep trova ogni `import` e `from ... import` in quei moduli.
3. Separa le dipendenze **interne** al package da quelle verso altri
   package del monorepo.
4. Per ogni dipendenza verso un altro package, indica file e riga.

Restituisci **solo** questo riepilogo, non l'output grezzo delle
ricerche:

- moduli analizzati (numero)
- dipendenze verso altri package (elenco `modulo -> package`)
- moduli che nessuno importa (candidati alla rimozione)

L'esplorazione produce molto output intermedio: per questo la skill ha
`context: fork` e gira in un sub-agente isolato. Alla conversazione
principale arriva solo il riepilogo finale.
