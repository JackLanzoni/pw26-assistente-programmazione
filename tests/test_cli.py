"""Prova la riga di comando con un controller finto e una tastiera finta."""
import asyncio
from datetime import datetime

import pytest

from assistant.application.controller import ConfigurationError
from assistant.interface import cli


PROPOSTA = {
    "codice_proposta": "LOG-001", "causa": "richiesta_materiale", "azione": "Va programmato un LOTTO di 1000 mq.",
    "visualizzazione": True,
    "modifica_database": [
        {"record": "PRG-011", "tabella": "programma_produzione", "colonna": "codice_ordine",
         "valore_vecchio": None, "valore_nuovo": "ORD-011"},
        {"record": "PRG-010", "tabella": "programma_produzione", "colonna": "posizione_programma",
         "valore_vecchio": "10", "valore_nuovo": "11"}],
    "programma": [
        {"codice_ordine": "ORD-011", "posizione_programma": 10, "data_prevista": datetime(2027, 1, 9, 18, 30), "ritardo": 6},
        {"codice_ordine": "ORD-010", "posizione_programma": 11, "data_prevista": datetime(2027, 1, 11, 14, 10), "ritardo": None}]}


class FakeController:
    """Risponde sempre "risposta". Al testo "guasto" si comporta come dopo un arresto del ciclo."""

    def __init__(self, error=None):
        self._error = error
        self._closed = False
        self.received = []          # i testi arrivati al controller
        self.sessions = 0           # quante sessioni sono state aperte
        self.proposta = None        # la proposta in attesa
        self.decisioni = []         # che cosa ha deciso il Supervisore
        self.errori = []            # gli errori che darà accetta_proposta, uno per volta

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
        if text == "richiesta":
            self.proposta = PROPOSTA
        return "risposta"

    def is_session_closed(self):
        return self._closed

    def is_proposta_in_attesa(self):
        return self.proposta is not None

    def visualizza_proposta(self):
        return self.proposta

    def accetta_proposta(self, codice_proposta):
        if self.errori:
            raise ValueError(self.errori.pop(0))
        self.decisioni.append(("accettata", codice_proposta))
        self.proposta = None

    def rifiuta_proposta(self, codice_proposta):
        self.decisioni.append(("rifiutata", codice_proposta))
        self.proposta = None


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


# 5. La decisione del Supervisore

def decidi(controller):
    controller.proposta = PROPOSTA
    cli.decidi_proposta(controller)
    return controller.decisioni


@pytest.mark.parametrize("risposta, decisione", [
    ("sì", "accettata"), ("si", "accettata"), (" Sì ", "accettata"), ("no", "rifiutata"), ("NO", "rifiutata")])
def test_5_decisione(tastiera, risposta, decisione):
    tastiera(risposta)
    assert decidi(FakeController()) == [(decisione, "LOG-001")]


def test_5_ripete_la_domanda(tastiera):
    tastiera("boh", "", "no")
    assert decidi(FakeController()) == [("rifiutata", "LOG-001")]


def test_5_applicazione_non_riuscita(tastiera, capsys):
    """10a: mostra il motivo e torna alla domanda."""
    controller = FakeController()
    controller.errori = ["giacenza cambiata"]
    tastiera("sì", "no")
    assert decidi(controller) == [("rifiutata", "LOG-001")]
    assert "giacenza cambiata" in capsys.readouterr().out


# 6. La proposta nel giro del terminale

def test_6_mostra_proposta(capsys):
    cli.mostra_proposta(PROPOSTA)
    testo = capsys.readouterr().out
    for atteso in ("LOG-001", "Va programmato un LOTTO", "posizione_programma", "ORD-011", "09/01/2027 18:30", "6"):
        assert atteso in testo
    assert "11/01/2027" not in testo            # ORD-010 non è un ordine nuovo


@pytest.mark.parametrize("risposta", ["sì", "no"])
def test_6_dopo_la_decisione_si_chiude(tastiera, risposta):
    controller = FakeController()
    tastiera("richiesta", risposta)
    assert asyncio.run(cli.run_session(controller)) is True
    assert len(controller.decisioni) == 1


def test_6_proposta_rimasta_dal_riavvio(tastiera):
    """La decisione viene prima di qualunque richiesta."""
    controller = FakeController()
    controller.proposta = PROPOSTA
    tastiera("no")
    assert asyncio.run(cli.run_session(controller)) is True
    assert (controller.decisioni, controller.received) == ([("rifiutata", "LOG-001")], [])


def test_6_il_testo_arriva_come_e_scritto(tastiera):
    """I comandi valgono anche in maiuscolo, ma la richiesta non si tocca: ART-004 non è art-004."""
    controller = FakeController()
    tastiera("Servono 1000 mq di ART-004", "ESCI")
    assert asyncio.run(cli.run_session(controller)) is False
    assert controller.received == ["Servono 1000 mq di ART-004"]


# 7. La base dati non risponde

@pytest.mark.parametrize("testi", [(), ("Quali ordini ci sono?",)])
def test_7_base_dati_spenta(tastiera, capsys, testi):
    """Spenta all'avvio o dopo una richiesta: il terminale mostra il motivo e si chiude in ordine."""
    controller = FakeController()

    def is_proposta_in_attesa():
        if len(controller.received) == len(testi):
            raise ValueError("La base dati non risponde")
        return False
    controller.is_proposta_in_attesa = is_proposta_in_attesa
    tastiera(*testi)
    assert asyncio.run(cli.run_session(controller)) is False
    assert "La base dati non risponde" in capsys.readouterr().out