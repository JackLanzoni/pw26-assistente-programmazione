"""Prova la riga di comando con un controller finto e una tastiera finta."""
import asyncio

import pytest

from assistant.application.controller import ConfigurationError
from assistant.interface import cli


class FakeController:
    """Risponde sempre "risposta". Al testo "guasto" si comporta come dopo un arresto del ciclo."""

    def __init__(self, error=None):
        self._error = error
        self._closed = False
        self.received = []          # i testi arrivati al controller
        self.sessions = 0           # quante sessioni sono state aperte

    async def __aenter__(self):
        self._closed = False
        self.sessions += 1
        return self

    async def __aexit__(self, *error):
        pass

    async def start_application(self):
        if self._error:
            raise self._error

    async def handle_user_request(self, text):
        self.received.append(text)
        self._closed = text == "guasto"
        return "risposta"

    def is_session_closed(self):
        return self._closed


@pytest.fixture
def tastiera(monkeypatch):
    """Prepara i testi che l'utente scriverà, uno dopo l'altro."""
    def scrivi(*testi):
        coda = list(testi)
        monkeypatch.setattr("builtins.input", lambda _="": "".join(list(coda.pop(0))))
    return scrivi


def test_1_configurazione_non_valida(tastiera, capsys):
    tastiera()
    assert asyncio.run(cli.run_session(FakeController(ConfigurationError("manca un tool")))) is False
    assert "manca un tool" in capsys.readouterr().out


def test_2_esci(tastiera):
    tastiera("esci")
    assert asyncio.run(cli.run_session(FakeController())) is False


def test_2_nuova(tastiera):
    tastiera("nuova")
    assert asyncio.run(cli.run_session(FakeController())) is True


def test_3_richieste_nella_stessa_sessione(tastiera, capsys):
    controller = FakeController()
    tastiera("prima", "", "seconda", "esci")
    assert asyncio.run(cli.run_session(controller)) is False
    assert controller.received == ["prima", "seconda"]          # il testo vuoto non arriva
    assert capsys.readouterr().out.count("risposta") == 2


def test_3_arresto_chiude_la_sessione(tastiera):
    tastiera("guasto")
    assert asyncio.run(cli.run_session(FakeController())) is True


def test_4_piu_sessioni(tastiera, monkeypatch):
    controller = FakeController()
    monkeypatch.setattr(cli, "Controller", lambda: controller)
    tastiera("prima", "nuova", "guasto", "esci")
    asyncio.run(cli.main())
    assert controller.sessions == 3


def test_4_configurazione_mancante(monkeypatch, capsys):
    def fallisce():
        raise ConfigurationError("file non trovato")
    monkeypatch.setattr(cli, "Controller", fallisce)
    asyncio.run(cli.main())
    assert "file non trovato" in capsys.readouterr().out
