"""Prova la ricerca e la lettura degli articoli. Serve la base dati accesa, con i dati dimostrativi."""
import pytest

from assistant.database import manager
from assistant.mcp_server import function


# 1. manager.get_articoli_by_name

def test_1_campi_di_un_articolo():
    assert manager.get_articoli_by_name(["travertino", "giallo"]) == [
        {"codice_articolo": "ART-001", "nome_serie": "Travertino", "nome_colore": "Giallo", "larghezza_mm": 200, "lunghezza_mm": 500},
    ]


def test_1_il_fermo_non_e_un_articolo():
    assert manager.get_articoli_by_name(["fermo"]) == []


# 2. function.cerca_articoli_per_nome

@pytest.mark.parametrize("testo, codici", [
    ("Travertino Giallo", ["ART-001"]),
    ("rosso TRAVERTINO", ["ART-002"]),              # maiuscole e ordine delle parole non contano
    ("marmo", ["ART-003", "ART-004"]),              # più d'uno: il modello chiederà quale
    ("  ardesia  ", ["ART-005"]),
    ("travertino blu", []),                         # le parole devono esserci tutte
])
def test_2_ricerca(testo, codici):
    assert [articolo["codice_articolo"] for articolo in function.cerca_articoli_per_nome(testo)] == codici


@pytest.mark.parametrize("testo", ["", "   "])
def test_2_testo_vuoto(testo):
    with pytest.raises(ValueError, match="Parametri errati"):
        function.cerca_articoli_per_nome(testo)


# 3. manager.get_articolo

def test_3_articolo_con_la_giacenza():
    articolo = manager.get_articolo("ART-004")
    assert (articolo["nome_serie"], articolo["nome_colore"], articolo["larghezza_mm"], articolo["lunghezza_mm"]) == ("Marmo", "Blu", 200, 500)
    assert (articolo["giacenza_mq"], articolo["giacenza_minima_mq"]) == (200, 1000)


def test_3_articolo_inesistente():
    assert manager.get_articolo("ART-999") is None


# 4. function.leggi_articolo

def test_4_articolo_con_i_suoi_ordini():
    articolo = function.leggi_articolo("ART-004")
    assert articolo["giacenza_mq"] == 200
    assert [(ordine["codice_ordine"], ordine["tipo_ordine"], ordine["quantita_mq"], ordine["posizione_programma"])
            for ordine in articolo["ordini"]] == [("ORD-004", "LOTTO", 1500, 4), ("ORD-010", "ROTAZIONE", 2400, 10)]
    assert articolo["ordini"][1]["data_limite"] is None


def test_4_codice_inesistente():
    with pytest.raises(ValueError, match="ART-999"):
        function.leggi_articolo("ART-999")

# 5. manager.get_formato
@pytest.mark.parametrize("codice, expected", [
    ("ART-001", {"larghezza_mm": 200, "lunghezza_mm": 500, "pezzi_min": 20}),
    ("ART-005", {"larghezza_mm": 500, "lunghezza_mm": 500, "pezzi_min": 20}),
])
def test_5_get_formato(codice, expected):
    assert manager.get_formato(codice) == expected

# 6. function.calcola_mq_minuto
@pytest.mark.parametrize("formato, expected", [
    ({"larghezza_mm": 200, "lunghezza_mm": 500, "pezzi_min": 20}, 2),
    ({"larghezza_mm": 500, "lunghezza_mm": 500, "pezzi_min": 20}, 5),
])
def test_6_calcola_mq_minuto(formato, expected):
    assert function.calcola_mq_minuto(function.calcola_formato(
        formato['larghezza_mm'], 
        formato['lunghezza_mm'], 
        formato['pezzi_min'])) == expected

# 7. function.calcola_lotto_minimo
@pytest.mark.parametrize("formato, scenario, expected", [
    ({"larghezza_mm": 200, "lunghezza_mm": 500, "pezzi_min": 20}, {"produzione_lotto_minimo_minuti":360}, 720),
    ({"larghezza_mm": 500, "lunghezza_mm": 500, "pezzi_min": 20}, {"produzione_lotto_minimo_minuti":360}, 1800),
])
def test_7_calcola_lotto_minimo(formato, scenario, expected):
    assert function.calcola_lotto_minimo(formato, scenario) == expected

# 8. manager.get_schede
def test_8_get_schede_come_nel_programma():
    del_solo_ordine = {"codice_programma", "mq_richiesti", "posizione_programma", "quantita_mq",
                       "codice_ordine", "tipo_ordine", "data_limite"}
    for ordine in manager.get_programma():
        attese = {chiave: valore for chiave, valore in ordine.items() if chiave not in del_solo_ordine}
        assert manager.get_schede(ordine["codice_articolo"]) == attese

def test_8_get_schede_articolo_inesistente():
    assert manager.get_schede("ART-999") is None



# 9. manager: i dati per preparare una proposta

def test_9_get_programma_con_codici_e_richiesti():
    ordine = manager.get_programma()[7]
    assert (ordine["codice_programma"], ordine["codice_ordine"]) == ("PRG-008", "ORD-008")
    assert (ordine["mq_richiesti"], ordine["quantita_mq"]) == (500, 720)


def test_9_il_modello_non_vede_i_campi_nuovi():
    ordine = function.leggi_programma()[0]
    assert "codice_programma" not in ordine and "mq_richiesti" not in ordine


def test_9_get_ultimi_numeri():
    numeri = manager.get_ultimi_numeri()
    assert set(numeri) == {"ordine", "programma_produzione", "log_sistema", "log_modifica_database"}
    assert (numeri["ordine"], numeri["programma_produzione"]) == (10, 10)
    assert numeri["log_sistema"] >= 0 


# 10. manager: la base dati non risponde

def test_10_base_dati_spenta(monkeypatch):
    monkeypatch.setenv("POSTGRES_PORT", "1")            # su questa porta non risponde nessuno
    with pytest.raises(ValueError, match="La base dati non risponde"):
        manager.get_scenario()