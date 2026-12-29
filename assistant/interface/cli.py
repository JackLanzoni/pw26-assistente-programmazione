"""Gestisce l'interfaccia tra utente e programma.

import: application.controller
Non conosce: l'harness, MCP, il database, il modello
"""
#   Avvio: python -m assistant.interface.cli

import asyncio

from assistant.application.controller import ConfigurationError, Controller


async def run_session(controller) -> bool:
    """Porta avanti una sessione. Restituisce True se se ne apre un'altra, False se si esce."""
    async with controller:
        try:
            await controller.start_application()
        except ConfigurationError as error:
            print(error)
            return False
        print("Nuova sessione. Scrivi una richiesta, oppure: nuova, esci")
        while not controller.is_session_closed():
            text = input("> ").strip()
            if text == "esci":
                return False
            if text == "nuova":
                return True
            if text == "":
                continue
            print( await controller.handle_user_request(text))
    return True


async def main() -> None:
    """Tiene aperto il programma: finita una sessione, ne apre un'altra."""
    try:
        controller = Controller()
        while await run_session(controller):
            pass
    except ConfigurationError as error:
        print(error)
        return


if __name__ == "__main__":
    asyncio.run(main())
