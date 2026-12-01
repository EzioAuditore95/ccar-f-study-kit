import asyncio
import sys
from pathlib import Path

# necessario per trovare shared/ nella root del repo, indipendentemente
# dalla cwd da cui viene lanciato lo script
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from claude_agent_sdk import query, ClaudeAgentOptions
from shared.message_logger import configure_logging, log_message

async def main():
    configure_logging()
    # CONCETTO 1 e 4: query() avvia un agente autonomo su un obiettivo in
    # linguaggio naturale. Nessun ciclo scritto a mano: il motore decide da
    # solo i passi (cerca il file, lo legge, corregge il bug, verifica).
    async for message in query(
        prompt = "Find and fix the bug in hello_world.rb",
        # CONCETTO 2 e 3: strumenti built-in dell'SDK (non tool custom).
        # allowed_tools li PRE-APPROVA (nessuna richiesta di permesso); per
        # limitare quali tool esistono servirebbe tools=[...].
        options = ClaudeAgentOptions(allowed_tools=["Read", "Edit", "Bash"])
    ):
        log_message(message)

# CONCETTO 5: senza questa riga, "async def main()" definisce la funzione
# ma non la esegue mai. asyncio.run(...) è il punto di ingresso che avvia
# davvero il ciclo asincrono.
asyncio.run(main())