"""Controller principale del programma di gestione del programma

import: harness.processor,  harness.configuration,  mcp_server.function, database.manager

Non conosce il modello.
"""
from assistant.harness.adapter_ollama import AdapterOllama
from assistant.harness.client import McpClient
from assistant.harness.configuration import ConfigurationError, load_configuration
from assistant.harness.logger import Logger
from assistant.harness.processor import Processor
from assistant.database import manager
from assistant.mcp_server import function

class Controller:
    def __init__(self):
        self._configuration = load_configuration()
        self._logger = Logger(self._configuration.backend, self._configuration.model)
        self._adapter = AdapterOllama(self._configuration)


    async def __aenter__(self):
        """Apertura della sessione"""
        self._client = McpClient(self._configuration.timeout_seconds)
        await self._client.__aenter__()
        self._processor = Processor(self._configuration, self._adapter, self._client, self._logger)
        return self


    async def __aexit__(self, *error):
        """Chiusura della sessione"""
        await self._client.__aexit__(*error)


    async def start_application(self):
        """Avvia l'harness (start_harness)"""
        await self._processor.start_harness()


    async def handle_user_request(self, text):
        """Restituisci la risposta del ciclo"""
        return await self._processor.handle_request(text)

    def is_session_closed(self):
        """Restituisci closed del ciclo"""
        return self._processor.closed

    def is_proposta_in_attesa(self) -> bool:
        """True se manager.get_proposta_in_attesa() non è None"""
        if manager.get_proposta_in_attesa() is not None:
            return True
        return False

    def visualizza_proposta(self) -> None:	
        """Restituisce function.visualizza_proposta()"""
        return function.visualizza_proposta()

    def accetta_proposta(self, codice_proposta) -> None:
        """Chiama accetta_proposta di manager"""
        manager.accetta_proposta(codice_proposta)

    def rifiuta_proposta(self, codice_proposta)	-> None:
        """Chiama accetta_proposta di manager"""
        manager.rifiuta_proposta(codice_proposta)