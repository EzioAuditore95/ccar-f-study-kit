# Shop monorepo — standard di progetto

Marker di verifica: STD-PROJECT

Questo è il CLAUDE.md **di progetto** (root del repository). È versionato,
quindi chiunque cloni il repo lo riceve: è il posto per gli standard che
valgono per tutto il team. Le preferenze personali vanno invece in
`~/.claude/CLAUDE.md`, che non viaggia con il repository.

## Standard universali

- Python 3.12, type hints obbligatori sulle funzioni pubbliche.
- Nessun segreto nel codice: token e chiavi si leggono da variabili
  d'ambiente.
- Ogni modifica di comportamento arriva con almeno un test.
- Gli importi monetari non sono mai `float`.

## Dove stanno le altre regole

Questo file resta corto di proposito. Il resto è caricato solo quando
serve:

- **Regole per area** in `.claude/rules/`: ciascun file dichiara nel
  frontmatter `paths:` i glob a cui si applica, e viene caricato solo
  quando si lavora su file che corrispondono.
- **Standard dei singoli package** in `packages/<nome>/CLAUDE.md`, che
  importano con `@` solo i documenti di `docs/standards/` che servono a
  quel package.
- **Workflow su richiesta** in `.claude/commands/` e `.claude/skills/`.
