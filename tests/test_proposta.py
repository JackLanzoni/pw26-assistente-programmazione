"""Prova la scrittura di una proposta. Serve la base dati accesa; alla fine di ogni test si annulla tutto."""
from contextlib import contextmanager

import psycopg
import pytest
import json
from mcp.server.mcpserver.exceptions import ToolError
from assistant.database import manager
from datetime import date, datetime, timedelta
from assistant.mcp_server import function, tool

@pytest.fixture
def connessione(monkeypatch):
    """Fa usare a manager una connessione sola e alla fine la annulla: nella base dati non resta niente."""
    connection = manager._connect()
    connection.execute("DELETE FROM log_modifica_database")     # ogni test parte da un log vuoto
    connection.execute("DELETE FROM log_sistema")

    @contextmanager
    def finta_connessione():
        with connection.transaction():
            yield connection

    monkeypatch.setattr(manager, "_connect", finta_connessione)
    yield connection
    connection.rollback()
    connection.close()


# 1. La riga in log_sistema

def test_1_riga_della_proposta(connessione):
    proposta = manager.insert_proposta("richiesta_materiale", "Va programmato un LOTTO.", [])
    riga = connessione.execute("SELECT * FROM log_sistema").fetchone()
    assert proposta == {"codice_proposta": "LOG-001", "causa": "richiesta_materiale",
                        "data_modifica": riga["data_modifica"]}
    assert (riga["utente"], riga["descrizione"]) == ("UTE-003", "Va programmato un LOTTO.")
    assert (riga["visualizzazione"], riga["accettazione"], riga["data_accettazione"]) == (False, False, None)


def test_1_causa_fuori_elenco(connessione):
    with pytest.raises(psycopg.errors.CheckViolation):
        manager.insert_proposta("simpatia", "Va programmato un LOTTO.", [])




# 2. Le caselle in log_modifica_database

GIACENZA = {"record": "ART-002", "tabella": "magazzino", "colonna": "giacenza_mq",
            "valore_vecchio": "1300", "valore_nuovo": "800"}
DATA_VUOTA = {"record": "ORD-011", "tabella": "ordine", "colonna": "data_limite",
              "valore_vecchio": None, "valore_nuovo": None}
SBAGLIATA = {"record": "ART-002", "tabella": "magazzino", "colonna": "colonna_inventata",
             "valore_vecchio": "1", "valore_nuovo": "2"}


def test_2_una_riga_per_casella(connessione):
    manager.insert_proposta("richiesta_materiale", "Azione.", [GIACENZA, DATA_VUOTA])
    righe = connessione.execute("SELECT * FROM log_modifica_database ORDER BY codice_identificativo").fetchall()
    assert righe == [
        {"codice_identificativo": "MOD-001", **GIACENZA, "codice_id_log": "LOG-001"},
        {"codice_identificativo": "MOD-002", **DATA_VUOTA, "codice_id_log": "LOG-001"}]


def test_2_o_tutto_o_niente(connessione):
    """R-08: con un errore dopo una casella già scritta, nel log non resta niente."""
    with pytest.raises(psycopg.errors.RaiseException, match="l6"):
        manager.insert_proposta("richiesta_materiale", "Azione.", [GIACENZA, SBAGLIATA])
    numeri = manager.get_ultimi_numeri()
    assert (numeri["log_sistema"], numeri["log_modifica_database"]) == (0, 0)


def test_2_i_dati_di_produzione_non_cambiano(connessione):
    manager.insert_proposta("richiesta_materiale", "Azione.", [GIACENZA])
    assert manager.get_articolo("ART-002")["giacenza_mq"] == 1300


# 3. Una proposta è già in attesa (L4)

def test_3_una_sola_proposta_in_attesa(connessione):
    manager.insert_proposta("richiesta_materiale", "Prima.", [GIACENZA])
    with pytest.raises(ValueError, match="in attesa"):
        manager.insert_proposta("richiesta_materiale", "Seconda.", [GIACENZA])
    righe = connessione.execute("SELECT descrizione FROM log_sistema").fetchall()
    assert righe == [{"descrizione": "Prima."}]


# 4. function.scrivi_proposta: dalla richiesta al log

DOMANI = date.today() + timedelta(days=1)


@pytest.mark.parametrize("codice, quantita, totale", [
    ("ART-002", 200, 1), ("ART-002", 500, 8), ("ART-004", 1000, 10), ("ART-001", 1500, 8)])
def test_4_scrivi_proposta(connessione, codice, quantita, totale):
    proposta = function.scrivi_proposta(codice, quantita, DOMANI)
    assert set(proposta) == {"codice_proposta", "causa", "data_modifica", "azione", "modifica_database"}
    assert (proposta["codice_proposta"], proposta["causa"]) == ("LOG-001", "richiesta_materiale")
    riga = connessione.execute("SELECT descrizione FROM log_sistema").fetchone()
    assert riga["descrizione"] == proposta["azione"]
    assert len(proposta["modifica_database"]) == totale
    assert manager.get_ultimi_numeri()["log_modifica_database"] == totale


@pytest.mark.parametrize("codice, quantita, messaggio", [
    ("ART-999", 500, "ART-999"), ("ART-002", 0, "quantità")])
def test_4_parametri_errati(connessione, codice, quantita, messaggio):
    with pytest.raises(ValueError, match=messaggio):
        function.scrivi_proposta(codice, quantita, DOMANI)
    assert manager.get_ultimi_numeri()["log_sistema"] == 0


# 5. Il tool, chiamato senza passare dal server

def test_5_tool_scrivi_proposta(connessione):
    proposta = tool.scrivi_proposta("ART-004", 1000, DOMANI)
    datetime.strptime(proposta["data_modifica"], "%Y-%m-%d %H:%M")
    json.dumps(proposta)
    with pytest.raises(ToolError, match="in attesa"):
        tool.scrivi_proposta("ART-002", 200, DOMANI)