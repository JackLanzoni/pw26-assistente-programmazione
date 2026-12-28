"""Gestisce i tool da utilizzare con il server MCP.

Import: mcp_server.function
Non conosce: l'applicazione, l'harness, il database, il modello
"""
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from assistant.mcp_server import function

server = MCPServer("pw26")
SOLA_LETTURA = ToolAnnotations(read_only_hint=True)


@server.tool(annotations=SOLA_LETTURA)
def calcola_riempimento() -> dict:
    """Calcola per quanti turni il programma dà lavoro alla linea e dice se raggiunge la soglia di riempimento dello scenario in vigore."""
    try:
        return function.calcola_riempimento()
    except ValueError as errore:
        raise ToolError(str(errore)) from errore

@server.tool(annotations=SOLA_LETTURA)
def  leggi_programma() -> dict:
    """Elenca gli ordini in programma, in sequenza, esponendo i dettagli di produzione come dizionario. Non calcola il riempimento e non basta per dire se il programma è pieno."""
    try:
        return {"programma": function.leggi_programma()}
    except ValueError as errore:
        raise ToolError(str(errore)) from errore

if __name__ == "__main__":
    server.run()