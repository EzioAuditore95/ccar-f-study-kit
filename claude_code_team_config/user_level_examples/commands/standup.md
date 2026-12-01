---
description: Riassume il mio lavoro di ieri per lo standup
---

Esempio **non installato** di command personale: in uso reale starebbe in
`~/.claude/commands/standup.md`.

Guarda `git log --author="$(git config user.email)" --since=yesterday` e
scrivi tre righe: cosa ho fatto, cosa farò oggi, cosa mi blocca.

È personale perché riguarda il flusso di lavoro di una persona. Un
command che tutto il team deve avere (come `/review`) va invece in
`.claude/commands/` del repository, dove arriva a chiunque cloni.
