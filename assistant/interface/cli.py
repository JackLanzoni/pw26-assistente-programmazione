"""Gestisce l'interfaccia tra utente e programma.

import: application.controller
Non conosce: l'harness, MCP, il database, il modello
"""
#   Avvio: python -m assistant.interface.cli

import asyncio

from assistant.application.controller import ConfigurationError, Controller


def mostra_proposta(proposta) -> None:
    # stampa il codice della proposta e l'azione
    print(f"Proposta {proposta['codice_proposta']}: {proposta['azione']}")
    nuovi = []
    for casella in proposta['modifica_database']:
        print(f"{casella['record']}, {casella['colonna']} {casella['valore_vecchio']}->{casella['valore_nuovo']}")
        if casella['colonna'] == 'codice_ordine':
            nuovi.append(casella['valore_nuovo'])
    # per ogni ordine di proposta['programma']:
    for ordine in proposta['programma']:
        if ordine['codice_ordine'] in nuovi:
            print(f"Nuovo ordine: {ordine['codice_ordine']}, posizione_programma: {ordine['posizione_programma']}, fine prevista: {ordine['data_prevista']:%d/%m/%Y %H:%M}, giorni di ritardo {ordine['ritardo']}")


def crea_csv_provvisorio(programma) -> None:
    pass


def crea_csv_programma() -> None:
    pass


def decidi_proposta(controller):
    proposta = controller.visualizza_proposta()
    mostra_proposta(proposta)
    crea_csv_provvisorio(proposta['programma'])
    # per sempre (while True):
    while True:
        risposta = input("Accetti la proposta? (sì/no)").strip().lower()
        if risposta in ["sì", "si"]:
            try:
                controller.accetta_proposta(proposta['codice_proposta'])
            except ValueError as error:
                print(str(error))
                continue
            crea_csv_programma()
            print("Proposta accettata: il programma è aggiornato.")
            return
        elif risposta == "no":
            controller.rifiuta_proposta(proposta['codice_proposta'])
            print("Proposta rifiutata: il programma non cambia.")
            return


async def run_session(controller) -> bool:
    """Porta avanti una sessione. Restituisce True se se ne apre un'altra, False se si esce."""
    async with controller:
        try:
            await controller.start_application()
        except ConfigurationError as error:
            print(error)
            return False
        try:
            if controller.is_proposta_in_attesa():
                decidi_proposta(controller)
                return True
            print("Nuova sessione. Scrivi una richiesta, oppure: nuova, esci")
            while not controller.is_session_closed():
                text = input("> ").strip()
                if text.lower() in ["esci", "exit", "termina"]:
                    return False
                if text.lower() == "nuova":
                    return True
                if text == "":
                    continue
                print( await controller.handle_user_request(text))
                if controller.is_proposta_in_attesa():
                    decidi_proposta(controller)
                    return True
        except ValueError as error:
            print(error)
            return False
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
