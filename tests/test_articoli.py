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
