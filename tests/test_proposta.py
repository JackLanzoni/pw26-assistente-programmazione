"""Prova la scrittura di una proposta. Serve la base dati accesa; alla fine di ogni test si annulla tutto."""
from contextlib import contextmanager

import psycopg
import pytest
import json
import csv
from mcp.server.mcpserver.exceptions import ToolError
from assistant.database import manager
from datetime import date, datetime, timedelta
from assistant.mcp_server import function, tool
from assistant.application.controller import Controller
from assistant.harness.logger import Logger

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


# 6. La proposta in attesa

def test_6_nessuna_proposta(connessione):
    assert manager.get_proposta_in_attesa() is None


def test_6_proposta_in_attesa(connessione):
    registrata = function.scrivi_proposta("ART-004", 1000, DOMANI)
    proposta = manager.get_proposta_in_attesa()
    assert proposta == registrata | {"visualizzazione": False}
    assert len(proposta["modifica_database"]) == 10


def test_6_una_proposta_decisa_non_e_in_attesa(connessione):
    function.scrivi_proposta("ART-002", 200, DOMANI)
    connessione.execute("UPDATE log_sistema SET visualizzazione = TRUE, data_accettazione = now()")
    assert manager.get_proposta_in_attesa() is None


# 7. La proposta vista dal Supervisore

def test_7_vista_ma_ancora_in_attesa(connessione):
    codice = function.scrivi_proposta("ART-002", 200, DOMANI)["codice_proposta"]
    manager.set_proposta_visualizzata(codice)
    proposta = manager.get_proposta_in_attesa()
    assert (proposta["codice_proposta"], proposta["visualizzazione"]) == (codice, True)


def test_7_cambia_solo_la_proposta_indicata(connessione):
    """Con un altro codice questa proposta non cambia: senza il WHERE cambierebbero tutte le righe."""
    function.scrivi_proposta("ART-002", 200, DOMANI)
    manager.set_proposta_visualizzata("LOG-999")
    assert manager.get_proposta_in_attesa()["visualizzazione"] is False


def test_7_non_vista_non_si_decide(connessione):
    """L8: la base dati non accetta la data della decisione se la proposta non è stata vista."""
    function.scrivi_proposta("ART-002", 200, DOMANI)
    with pytest.raises(psycopg.errors.CheckViolation, match="l8"):
        connessione.execute("UPDATE log_sistema SET data_accettazione = now()")


# 8. Le caselle raggruppate per riga

def test_8_un_gruppo_per_riga():
    """ART-004 da 1000 mq: 10 caselle, 4 righe. L'ordine nuovo viene prima della sua riga di programma."""
    caselle = function.prepara_caselle(function.calcola_produzione_articolo("ART-004", 1000, DOMANI))
    gruppi = manager.raggruppa_caselle(caselle)
    assert [(chiave, len(gruppo)) for chiave, gruppo in gruppi.items()] == [
        (("ordine", "ORD-011"), 4), (("programma_produzione", "PRG-011"), 3),
        (("programma_produzione", "PRG-010"), 2), (("ordine", "ORD-010"), 1)]


def test_8_nel_gruppo_ci_sono_le_caselle_intere():
    assert manager.raggruppa_caselle([GIACENZA, DATA_VUOTA]) == {
        ("magazzino", "ART-002"): [GIACENZA], ("ordine", "ORD-011"): [DATA_VUOTA]}


def test_8_nessuna_casella():
    assert manager.raggruppa_caselle([]) == {}


# 9. La riga com'è adesso nella base dati

@pytest.mark.parametrize("tabella, record, colonna, valore", [
    ("magazzino", "ART-002", "giacenza_mq", 1300),
    ("programma_produzione", "PRG-010", "posizione_programma", 10),
    ("ordine", "ORD-010", "mq_richiesti", 2400)])
def test_9_get_riga(connessione, tabella, record, colonna, valore):
    assert manager.get_riga(connessione, tabella, record)[colonna] == valore


def test_9_la_riga_non_esiste(connessione):
    assert manager.get_riga(connessione, "ordine", "ORD-011") is None


# 10. I valori vecchi sono ancora quelli? (UC1 10a)

POSIZIONE = {"record": "PRG-010", "tabella": "programma_produzione", "colonna": "posizione_programma",
             "valore_vecchio": "10", "valore_nuovo": "11"}


def test_10_valore_invariato():
    assert manager.controlla_caselle({"codice_articolo": "ART-002", "giacenza_mq": 1300}, [GIACENZA]) is None


def test_10_valore_cambiato():
    with pytest.raises(ValueError, match="giacenza_mq.*ART-002.*1300.*900"):
        manager.controlla_caselle({"codice_articolo": "ART-002", "giacenza_mq": 900}, [GIACENZA])


def test_10_riga_sparita():
    with pytest.raises(ValueError, match="PRG-010"):
        manager.controlla_caselle(None, [POSIZIONE])


def test_10_codice_gia_preso():
    nuovo = {"record": "ORD-011", "tabella": "ordine", "colonna": "codice_articolo",
             "valore_vecchio": None, "valore_nuovo": "ART-004"}
    assert manager.controlla_caselle(None, [nuovo]) is None
    with pytest.raises(ValueError, match="ORD-011"):
        manager.controlla_caselle({"codice_identificativo": "ORD-011", "codice_articolo": "ART-001"}, [nuovo])


def test_10_le_caselle_di_una_proposta_appena_fatta(connessione):
    caselle = function.scrivi_proposta("ART-004", 1000, DOMANI)["modifica_database"]
    for (tabella, record), gruppo in manager.raggruppa_caselle(caselle).items():
        manager.controlla_caselle(manager.get_riga(connessione, tabella, record), gruppo)
        

# 11. Scrivere una riga che esiste già

def test_11_update_riga(connessione):
    """PRG-010 cambia posizione e quantità; le altre colonne e le altre righe restano come prima."""
    quantita = POSIZIONE | {"colonna": "mq_da_produrre", "valore_vecchio": "2400", "valore_nuovo": "2500"}
    prima = manager.get_riga(connessione, "programma_produzione", "PRG-010")
    altra = manager.get_riga(connessione, "programma_produzione", "PRG-009")
    manager.update_riga(connessione, "programma_produzione", "PRG-010", [POSIZIONE, quantita])
    assert manager.get_riga(connessione, "programma_produzione", "PRG-010") == prima | {
        "posizione_programma": 11, "mq_da_produrre": 2500}
    assert manager.get_riga(connessione, "programma_produzione", "PRG-009") == altra


def test_11_update_riga_in_magazzino(connessione):
    """In magazzino la chiave è codice_articolo."""
    manager.update_riga(connessione, "magazzino", "ART-002", [GIACENZA])
    assert manager.get_articolo("ART-002")["giacenza_mq"] == 800


# 12. Inserire una riga nuova

def test_12_insert_riga_ordine(connessione):
    """Una ROTAZIONE nuova: tutte le colonne insieme, con data_limite vuota."""
    rotazione = {"codice_articolo": "ART-002", "tipo_ordine": "ROTAZIONE", "data_limite": None, "quantita_mq": 1500,
                 "posizione_programma": 11}
    gruppi = manager.raggruppa_caselle(function.caselle_ordine_nuovo(rotazione, "ORD-011", "PRG-011"))
    manager.insert_riga(connessione, "ordine", "ORD-011", gruppi["ordine", "ORD-011"])
    assert manager.get_riga(connessione, "ordine", "ORD-011") == {
        "codice_identificativo": "ORD-011", "codice_articolo": "ART-002", "richiedente": "ROTAZIONE",
        "data_limite": None, "non_prima_di": None, "mq_richiesti": 1500}


def test_12_insert_riga_programma(connessione):
    """Il LOTTO entra con le sue due righe: prima l'ordine, poi il programma che lo richiama."""
    caselle = function.scrivi_proposta("ART-004", 1000, DOMANI)["modifica_database"]
    gruppi = manager.raggruppa_caselle(caselle)
    for tabella, record in [("ordine", "ORD-011"), ("programma_produzione", "PRG-011")]:
        manager.insert_riga(connessione, tabella, record, gruppi[tabella, record])
    riga = manager.get_riga(connessione, "programma_produzione", "PRG-011")
    assert (riga["codice_ordine"], riga["posizione_programma"]) == ("ORD-011", 10)


# 13. Applicare tutte le caselle di una proposta

@pytest.mark.parametrize("codice, quantita", [("ART-002", 200), ("ART-002", 500), ("ART-004", 1000), ("ART-001", 1500)])
def test_13_applica_caselle(connessione, codice, quantita):
    """Dopo averle applicate, ogni casella ha nella base dati il suo valore nuovo."""
    caselle = function.scrivi_proposta(codice, quantita, DOMANI)["modifica_database"]
    manager.applica_caselle(connessione, caselle)
    for casella in caselle:
        riga = manager.get_riga(connessione, casella["tabella"], casella["record"])
        attuale = riga[casella["colonna"]]
        assert (None if attuale is None else str(attuale)) == casella["valore_nuovo"]


def test_13_il_programma_slitta(connessione):
    """Il LOTTO di ART-004 entra in posizione 10 e PRG-010 passa in 11."""
    caselle = function.scrivi_proposta("ART-004", 1000, DOMANI)["modifica_database"]
    manager.applica_caselle(connessione, caselle)
    programma = manager.get_programma()
    assert [ordine["posizione_programma"] for ordine in programma] == list(range(1, 12))
    assert [ordine["codice_ordine"] for ordine in programma[-2:]] == ["ORD-011", "ORD-010"]


def test_13_giacenza_cambiata_nel_frattempo(connessione):
    """10a: se un valore vecchio non è più quello, la proposta non si applica."""
    caselle = function.scrivi_proposta("ART-002", 200, DOMANI)["modifica_database"]
    connessione.execute("UPDATE magazzino SET giacenza_mq = 900 WHERE codice_articolo = 'ART-002'")
    with pytest.raises(ValueError, match="non si può più applicare"):
        manager.applica_caselle(connessione, caselle)


def test_13_i_vincoli_si_controllano_subito(connessione):
    """Due ordini nella stessa posizione (O7): l'errore esce dalla funzione, non al COMMIT."""
    doppia = POSIZIONE | {"valore_nuovo": "9"}
    with pytest.raises(psycopg.errors.UniqueViolation):
        manager.applica_caselle(connessione, [doppia])


# 14. Accettare una proposta

def test_14_accetta_proposta(connessione):
    """Il programma cambia e la proposta non è più in attesa."""
    codice = function.scrivi_proposta("ART-004", 1000, DOMANI)["codice_proposta"]
    manager.set_proposta_visualizzata(codice)
    manager.accetta_proposta(codice)
    assert [ordine["codice_ordine"] for ordine in manager.get_programma()[-2:]] == ["ORD-011", "ORD-010"]
    assert manager.get_proposta_in_attesa() is None
    riga = manager.get_riga(connessione, "log_sistema", codice)
    assert riga["accettazione"] is True and riga["data_accettazione"] is not None


def test_14_non_vista_non_cambia_niente(connessione):
    """R-09: se la decisione viene respinta, anche le caselle si annullano."""
    codice = function.scrivi_proposta("ART-002", 200, DOMANI)["codice_proposta"]
    with pytest.raises(psycopg.errors.CheckViolation):
        manager.accetta_proposta(codice)
    assert manager.get_articolo("ART-002")["giacenza_mq"] == 1300
    assert manager.get_proposta_in_attesa()["codice_proposta"] == codice


def test_14_valore_cambiato_nel_frattempo(connessione):
    """10a: la proposta non si applica e resta in attesa."""
    codice = function.scrivi_proposta("ART-002", 200, DOMANI)["codice_proposta"]
    manager.set_proposta_visualizzata(codice)
    connessione.execute("UPDATE magazzino SET giacenza_mq = 900 WHERE codice_articolo = 'ART-002'")
    with pytest.raises(ValueError, match="non si può più applicare"):
        manager.accetta_proposta(codice)
    assert manager.get_proposta_in_attesa()["codice_proposta"] == codice


def test_14_proposta_non_in_attesa(connessione):
    with pytest.raises(ValueError, match="LOG-999"):
        manager.accetta_proposta("LOG-999")
    function.scrivi_proposta("ART-002", 200, DOMANI)
    with pytest.raises(ValueError, match="LOG-999"):
        manager.accetta_proposta("LOG-999")


# 15. Il programma come diventerebbe

def test_15_programma_proposto(connessione):
    """Il programma proposto ha il LOTTO in posizione 10; quello vero resta com'era."""
    prima = manager.get_programma()
    caselle = function.scrivi_proposta("ART-004", 1000, DOMANI)["modifica_database"]
    proposto = manager.get_programma_proposto(caselle)
    assert [ordine["codice_ordine"] for ordine in proposto[-2:]] == ["ORD-011", "ORD-010"]
    assert (len(proposto), proposto[-1]["quantita_mq"]) == (11, 1400)
    assert manager.get_programma() == prima


def test_15_resta_in_attesa(connessione):
    """Guardare l'anteprima non decide niente: la proposta resta in attesa."""
    proposta = function.scrivi_proposta("ART-002", 200, DOMANI)
    manager.get_programma_proposto(proposta["modifica_database"])
    assert manager.get_articolo("ART-002")["giacenza_mq"] == 1300
    assert manager.get_proposta_in_attesa()["codice_proposta"] == proposta["codice_proposta"]


def test_15_su_connessioni_vere():
    """Senza la fixture: la modifica si vede nell'anteprima e non resta nella base dati."""
    prima = manager.get_programma()
    quantita = {"record": "PRG-010", "tabella": "programma_produzione", "colonna": "mq_da_produrre",
                "valore_vecchio": "2400", "valore_nuovo": "2500"}
    assert manager.get_programma_proposto([quantita])[-1]["quantita_mq"] == 2500
    assert manager.get_programma() == prima


# 16. Il Supervisore guarda la proposta

def test_16_visualizza_proposta(connessione):
    """Il LOTTO ha la data prevista e il ritardo che dà calcola_data, ma è già al suo posto nel programma."""
    partenza = datetime.now(function.ZoneInfo("Europe/Rome"))
    attesa = function.calcola_data("ART-004", 1000, DOMANI, partenza)
    registrata = function.scrivi_proposta("ART-004", 1000, DOMANI)
    proposta = function.visualizza_proposta(partenza)
    assert proposta["codice_proposta"] == registrata["codice_proposta"]
    lotto = proposta["programma"][9]
    assert (lotto["codice_ordine"], lotto["posizione_programma"]) == ("ORD-011", 10)
    assert (lotto["data_prevista"], lotto["ritardo"]) == (attesa["data_prevista"], attesa["ritardo"])


def test_16_resta_vista_e_in_attesa(connessione):
    """Dopo averla guardata la proposta è vista, non decisa, e il programma vero non cambia."""
    function.scrivi_proposta("ART-004", 1000, DOMANI)
    assert function.visualizza_proposta()["visualizzazione"] is True
    assert manager.get_proposta_in_attesa()["visualizzazione"] is True
    assert len(manager.get_programma()) == 10


def test_16_nessuna_proposta(connessione):
    with pytest.raises(ValueError, match="Nessuna proposta"):
        function.visualizza_proposta()


# 17. Rifiutare una proposta

def test_17_rifiuta_proposta(connessione):
    """La proposta è decisa ma non accettata, e il programma non cambia."""
    prima = manager.get_programma()
    codice = function.scrivi_proposta("ART-004", 1000, DOMANI)["codice_proposta"]
    function.visualizza_proposta()
    manager.rifiuta_proposta(codice)
    riga = manager.get_riga(connessione, "log_sistema", codice)
    assert riga["accettazione"] is False and riga["data_accettazione"] is not None
    assert manager.get_proposta_in_attesa() is None
    assert manager.get_programma() == prima


def test_17_dopo_un_rifiuto_si_puo_proporre_di_nuovo(connessione):
    """9a1: rifiutata la prima, la base dati ne accetta un'altra."""
    codice = function.scrivi_proposta("ART-004", 1000, DOMANI)["codice_proposta"]
    function.visualizza_proposta()
    manager.rifiuta_proposta(codice)
    assert function.scrivi_proposta("ART-004", 800, DOMANI)["codice_proposta"] != codice


def test_17_non_vista_non_si_rifiuta(connessione):
    codice = function.scrivi_proposta("ART-002", 200, DOMANI)["codice_proposta"]
    with pytest.raises(psycopg.errors.CheckViolation):
        manager.rifiuta_proposta(codice)
    assert manager.get_proposta_in_attesa()["codice_proposta"] == codice


def test_17_proposta_non_in_attesa(connessione):
    with pytest.raises(ValueError, match="LOG-999"):
        manager.rifiuta_proposta("LOG-999")


# 18. Il controller passa la chiamata a chi sa farla e traccia la decisione

@pytest.fixture
def controller(connessione, tmp_path):
    """Un controller senza configurazione né modello, con il log in una cartella temporanea."""
    controller = Controller.__new__(Controller)
    controller._logger = Logger("finto", "finto", tmp_path)
    return controller


def eventi(controller):
    """Le righe del log dopo session_start: evento e contenuto."""
    with controller._logger.path.open(newline="", encoding="utf-8-sig") as file:
        righe = list(csv.DictReader(file, delimiter=";"))
    return [(riga["event"], json.loads(riga["content"])) for riga in righe[1:]]


def test_18_rifiuto(controller):
    assert controller.is_proposta_in_attesa() is False
    codice = function.scrivi_proposta("ART-004", 1000, DOMANI)["codice_proposta"]
    assert controller.is_proposta_in_attesa() is True
    assert controller.visualizza_proposta()["codice_proposta"] == codice
    controller.rifiuta_proposta(codice)
    assert controller.is_proposta_in_attesa() is False
    assert len(manager.get_programma()) == 10
    assert eventi(controller) == [("waiting_proposal", {"proposal": codice}), ("proposal_rejected", {"proposal": codice})]


def test_18_accettazione(controller):
    codice = function.scrivi_proposta("ART-004", 1000, DOMANI)["codice_proposta"]
    controller.visualizza_proposta()
    controller.accetta_proposta(codice)
    assert len(manager.get_programma()) == 11
    assert [evento for evento, _ in eventi(controller)] == ["waiting_proposal", "proposal_accepted", "database_adjusted"]


def test_18_accettazione_non_riuscita(controller, connessione):
    """10a: il log dice che il Supervisore ha detto sì e perché non è riuscito; l'errore arriva al terminale."""
    codice = function.scrivi_proposta("ART-002", 200, DOMANI)["codice_proposta"]
    controller.visualizza_proposta()
    connessione.execute("UPDATE magazzino SET giacenza_mq = 900 WHERE codice_articolo = 'ART-002'")
    with pytest.raises(ValueError, match="non si può più applicare"):
        controller.accetta_proposta(codice)
    nomi, contenuti = zip(*eventi(controller))
    assert nomi == ("waiting_proposal", "proposal_accepted", "database_adjusted_error")
    assert contenuti[-1]["proposal"] == codice and "giacenza_mq" in contenuti[-1]["motivation"]