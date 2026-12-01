## Scope
Esempio minimo di agente autonomo con il Claude Agent SDK, senza tool custom.

## Requirements
- Must use the claude-agent-sdk
- Python
- Solo strumenti built-in (Read, Edit, Bash), ristretti via allowed_tools
- Must use shared/message_logger (condiviso con gli altri task) to format messages
- Just use the local python environment

## Goal

Dato un obiettivo in linguaggio naturale ("Find and fix the bug in
hello_world.rb"), l'agente deve trovare e correggere da solo il bug,
usando solo Read/Edit/Bash, senza ciclo scritto a mano e senza tool
custom.
