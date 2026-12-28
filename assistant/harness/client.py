"""Client MCP che gestisce i messaggi con il server MCP

Non conosce: l'applicazione, il modello, il database
"""
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters
from mcp.shared.exceptions import RequestTimeoutError

from assistant.harness.adapter import ToolDefinition

ROOT = Path(__file__).parents[2]


class ToolExecutionError(Exception):
    """Il tool ha risposto con un errore (F-09)."""
    


class ToolTimeoutError(ToolExecutionError):
    """Il tool non ha risposto entro il tempo massimo (R-06)."""


class McpClient:
    """Avvia il server MCP e ci parla. Si usa con async with, che alla fine lo chiude."""

    def __init__(self, timeout_seconds: int):
        server = StdioServerParameters(command=sys.executable, args=["-m", "assistant.mcp_server.tool"], cwd=ROOT)
        self._client = Client(server, read_timeout_seconds=timeout_seconds)

    async def __aenter__(self):
        await self._client.__aenter__()
        return self

    async def __aexit__(self, *error):
        await self._client.__aexit__(*error)

    async def get_tools_list(self) -> list[ToolDefinition]:
        """Restituisce il catalogo dei tool offerti dal server."""
        risposta = await self._client.list_tools()
        tools = []
        for tool in risposta.tools:
            tools.append(ToolDefinition(tool.name, tool.description, tool.input_schema))
        return tools

    async def call_tool(self, name, arguments):
        """Esegue un tool e ne restituisce il risultato come testo."""
        try:
            risposta = await self._client.call_tool(name, arguments)
        except RequestTimeoutError as errore:
            raise ToolTimeoutError(str(errore)) from errore
        testo = risposta.content[0].text
        if risposta.is_error:
            raise ToolExecutionError(testo)
        return testo