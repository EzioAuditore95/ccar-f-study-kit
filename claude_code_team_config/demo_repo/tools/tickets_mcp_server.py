"""Server MCP del team, dichiarato in `.mcp.json` come server "tickets".

Guida ai concetti: CONCETTI.md del task (claude_code_team_config/),
sezioni 7-8. È un server **custom** perché espone un sistema interno del
team: per integrazioni standard (GitHub, Jira) si usa invece un server
della community, come il server "github" dello stesso `.mcp.json`.

Espone due cose diverse:
- una **risorsa** (`tickets://open`): il catalogo dei ticket aperti. Il
  modello la legge per sapere cosa esiste, senza dover fare chiamate
  esplorative una alla volta;
- un **tool** (`get_ticket`): l'azione puntuale, con una descrizione
  dettagliata perché il modello lo preferisca a un Grep sui file.

Il token arriva da `TICKETS_API_TOKEN`, che `.mcp.json` compone con
l'espansione `${TICKETS_API_TOKEN}`: il segreto resta nell'ambiente di chi
lancia Claude Code e non finisce mai nel repository.
"""

import json
import os

from mcp.server.mcpserver import MCPServer
from mcp.types import CallToolResult, TextContent

# Dati finti (hardcoded), per non dipendere da un vero sistema di ticketing.
TICKETS = {
    "PAY-101": {"title": "Rimborso duplicato su ordine 4471", "status": "open", "package": "payments"},
    "PAY-117": {"title": "Importi arrotondati male in valuta JPY", "status": "open", "package": "payments"},
    "CAT-042": {"title": "SKU con minuscole accettati dall'API", "status": "open", "package": "catalog"},
}

server = MCPServer(name="tickets")


# CONCETTO 8 (CONCETTI.md): una risorsa MCP espone un CATALOGO di contenuti.
# Il modello vede subito quali ticket esistono, invece di scoprirli con una
# serie di chiamate esplorative al tool.
@server.resource("tickets://open", name="open-tickets", description="Catalogo dei ticket aperti: id, titolo e package di ciascuno.")
def open_tickets() -> str:
    summary = [{"id": tid, "title": t["title"], "package": t["package"]} for tid, t in TICKETS.items() if t["status"] == "open"]
    return json.dumps(summary, ensure_ascii=False)


# CONCETTO 8 (CONCETTI.md): descrizione ricca — cosa restituisce, formato
# dell'input, quando usarlo invece di cercare nel codice. Con una
# descrizione minima il modello tende a preferire i tool built-in (Grep).
@server.tool(
    name="get_ticket",
    description=(
        "Returns the full record of one ticket from the team's ticketing system: title, status, "
        "affected package, and the reproduction notes written by the reporter. "
        "Input: a ticket id in the form PAY-123 or CAT-042 (see the tickets://open resource for the list). "
        "Use this instead of searching the repository: ticket details are NOT stored in the code."
    ),
)
def get_ticket(ticket_id: str) -> CallToolResult:
    # CONCETTO 7 (CONCETTI.md): se il token non è stato passato, errore
    # strutturato e non ritentabile — è un problema di configurazione, e
    # ritentare non lo risolverebbe.
    if not os.environ.get("TICKETS_API_TOKEN"):
        error = {
            "errorCategory": "permission",
            "isRetryable": False,
            "message": "TICKETS_API_TOKEN is not set in the environment of the user running Claude Code.",
        }
        return CallToolResult(isError=True, content=[TextContent(type="text", text=json.dumps(error))])
    ticket = TICKETS.get(ticket_id.strip().upper())
    if ticket is None:
        error = {"errorCategory": "validation", "isRetryable": False, "message": f"No ticket with id {ticket_id!r}."}
        return CallToolResult(isError=True, content=[TextContent(type="text", text=json.dumps(error))])
    record = json.dumps({"id": ticket_id.upper(), **ticket}, ensure_ascii=False)
    return CallToolResult(content=[TextContent(type="text", text=record)])


if __name__ == "__main__":
    server.run("stdio")
