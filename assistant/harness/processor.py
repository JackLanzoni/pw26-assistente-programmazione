"""Gestisce il ciclo agentico del harness

import: harness.client, harness.logger, harness.adapter, harness.configuration, database.manager

Non conosce: MCP, il modello
"""
from assistant.harness.adapter import Message, ModelError
from assistant.harness.client import ToolExecutionError
from datetime import datetime
from zoneinfo import ZoneInfo

SYSTEM_PROMPT = """Sei l'assistente alla programmazione della produzione di una ceramica. Parli con il Supervisore della programmazione, in italiano.
Oggi è il {oggi}.

Regole:
- Per dati e calcoli usa solo i tool disponibili. Non inventare codici, quantità o date e non fare i calcoli da te.
- Se nessun tool disponibile dà il dato richiesto, di' che non puoi verificarlo.
- Se la richiesta non riguarda la programmazione della produzione, dillo senza usare tool.
"""

class CycleStopped(Exception):
    """Il ciclo si ferma prima di arrivare a una risposta. Il testo dice perché."""


class Processor:
    """Porta avanti il dialogo tra l'utente, il modello e i tool."""

    def __init__(self, configuration, adapter, client, logger):
        self._configuration = configuration
        self._adapter = adapter
        self._client = client
        self._logger = logger
        self._tools = []
        self._messages = []


    async def start_harness(self) -> None:
        tools_list = await self._client.get_tools_list()
        self._configuration.check_tools([tool.name for tool in tools_list])
        self._tools = [tool for tool in tools_list if self._configuration.is_tool_enabled(tool.name)]
        message = SYSTEM_PROMPT.format(oggi=datetime.now(ZoneInfo("Europe/Rome")).date())
        self._messages = [Message("system", message)]


    async def handle_request(self, text: str) -> str:
        """Porta una richiesta fino alla risposta del modello, oppure al messaggio di arresto."""
        iteration = 1
        self._messages.append(Message("user", text))
        try:
            # STATO: attesa della risposta del modello
            while True:
                response = self._adapter.generate(self._messages, self._tools)
                self._messages.append(response.to_message())
                tools_name_list = [tool.name for tool in self._tools]
                # SCELTA: risposta
                if not response.tool_calls:
                    return response.text
                # SCELTA: controllo, prima di eseguire qualunque tool
                if iteration == self._configuration.max_iterations:
                    raise CycleStopped("Il numero massimo di iterazioni è stato raggiunto")
                for call in response.tool_calls:
                    if call.name not in tools_name_list:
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
