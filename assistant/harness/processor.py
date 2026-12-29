"""Gestisce il ciclo agentico del harness

import: harness.client, harness.logger, harness.adapter, harness.configuration, database.manager

Non conosce: MCP, il modello
"""
from assistant.harness.adapter import Message, ModelError
from assistant.harness.client import ToolExecutionError


class CycleStopped(Exception):
    """Il ciclo si ferma prima di arrivare a una risposta. Il testo dice perché."""


class Processor:
    """Porta avanti il dialogo tra l'utente, il modello e i tool."""

    def __init__(self, configuration, adapter, client, logger):
        self._configuration = configuration
        self._adapter = adapter
        self._client = client
        self._logger = logger
        self._tools = []            # il catalogo: lo riempirà start_harness
        self._messages = []         # la conversazione

    async def handle_request(self, text: str) -> str:
        """Porta una richiesta fino alla risposta del modello, oppure al messaggio di arresto."""
        iteration = 1
        self._messages.append(Message("user", text))
        try:
            # STATO: attesa della risposta del modello
            while True:
                response = self._adapter.generate(self._messages, self._tools)
                self._messages.append(response.to_message())
                nomi = [tool.name for tool in self._tools]
                # SCELTA: risposta
                if not response.tool_calls:
                    return response.text
                # SCELTA: controllo, prima di eseguire qualunque tool
                if iteration == self._configuration.max_iterations:
                    raise CycleStopped("Il numero massimo di iterazioni è stato raggiunto")
                for call in response.tool_calls:
                    if call.name not in nomi:
                        raise CycleStopped(f"Il tool {call.name} richiesto non è presente nell'elenco dei tool disponibili")
                    if call.arguments is None:
                        raise CycleStopped(f"Parametri errati per {call.name} ")
                # STATO: esecuzione dei tool
                for call in response.tool_calls:
                    tool_result = await self._client.call_tool(call.name, call.arguments)
                    self._messages.append(Message("tool", tool_result, tool_call_id=call.id))
                iteration += 1


        except (CycleStopped, ModelError, ToolExecutionError) as error:
            # STATO: arresto del ciclo
            return str(error)
