"""Gestisce il ciclo agentico del harness

import: harness.client, harness.logger, harness.adapter, harness.configuration, database.manager

Non conosce: MCP, il modello
"""
from assistant.harness.adapter import Message, ModelError
from assistant.harness.client import ToolExecutionError
from datetime import datetime
from zoneinfo import ZoneInfo
import json

SYSTEM_PROMPT = """Sei l'assistente alla programmazione della produzione di una ceramica. Parli con il Supervisore della programmazione, in italiano.
Oggi è il {oggi}.

Regole:
- Per dati e calcoli usa solo i tool disponibili. Non inventare codici, quantità o date e non fare i calcoli da te.
- Se nessun tool disponibile dà il dato richiesto, di' che non puoi verificarlo.
- Se la richiesta non riguarda la programmazione della produzione, dillo senza usare tool.
- Una data senza l'anno è la prima che deve ancora venire, mai una passata: se oggi è dicembre, "per il 5 febbraio" è febbraio dell'anno prossimo.
- Leggi i dati senza chiedere il permesso.
- Non dire mai di aver registrato, inserito o preso in carico qualcosa: puoi dirlo solo se l'ha fatto un tool. Se manca il tool per farlo, dillo subito.
- Quando di una richiesta di materiale conosci articolo, quantità e data limite, portala fino a scrivi_proposta, se è tra i tool disponibili, anche quando la giacenza basta. Non rispondere prima e non chiedere conferma.
- "Metri" o "m" per una quantità di materiale vuol dire metri quadri: 500 metri sono 500 mq. Non convertirli.
"""

def write_proposal_message(tool_result: str) -> str:
    risultato = json.loads(tool_result)
    return f"Proposta {risultato['codice_proposta']} registrata, in attesa della tua decisione. {risultato['azione']}"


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
        self.closed = False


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
        self._logger.write_request(text)
        try:
            # STATO: attesa della risposta del modello
            while True:
                tools_name_list = [tool.name for tool in self._tools]
                self._logger.write_model_request(self._messages, tools_name_list)
                response = self._adapter.generate(self._messages, self._tools)
                self._logger.write_agent_action(response, response.input_tokens, response.output_tokens)
                self._messages.append(response.to_message())
                # SCELTA: risposta
                if not response.tool_calls:
                    self._logger.write_end_request("risposta finale")
                    return response.text
                # SCELTA: controllo, prima di eseguire qualunque tool
                for call in response.tool_calls:
                    self._logger.write_tool_call(call.name, call.raw_arguments)
                    if call.name not in tools_name_list:
                        raise CycleStopped(f"Il tool {call.name} richiesto non è presente nell'elenco dei tool disponibili")
                    if call.arguments is None:
                        raise CycleStopped(f"Parametri errati per {call.name} ")
                if iteration == self._configuration.max_iterations:
                    raise CycleStopped("Il numero massimo di iterazioni è stato raggiunto")
                # STATO: esecuzione dei tool
                for call in response.tool_calls:
                    tool_result = await self._client.call_tool(call.name, call.arguments)
                    self._messages.append(Message("tool", tool_result, tool_call_id=call.id))
                    self._logger.write_tool_result(call.name, tool_result)
                    # se il tool appena eseguito è scrivi_proposta:
                    if call.name == "scrivi_proposta":
                        testo = write_proposal_message(tool_result)
                        self._messages.append(Message("assistant", testo))
                        self._logger.write_end_request("proposta registrata")
                        return testo
                iteration += 1
        except (CycleStopped, ModelError, ToolExecutionError) as error:
            # STATO: arresto del ciclo
            self.closed = True
            self._logger.write_end_request(str(error))
            return str(error)
