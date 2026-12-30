from datetime import date, datetime
from zoneinfo import ZoneInfo

import pytest

from assistant.database import manager
from assistant.mcp_server import function

ROMA = ZoneInfo("Europe/Rome")
PARTENZA = datetime(2026, 12, 28, 6, tzinfo=ROMA)


def test_minuti_produzione():
    programma = manager.get_programma()
    assert function.calcola_minuti_produzione(programma) == 6380


def test_riempimento_insufficiente(monkeypatch):
    scenario = manager.get_scenario()
    scenario["soglia_riempimento_programma_minuti"] = 10080
    monkeypatch.setattr(manager, "get_scenario", lambda: scenario)
    risultato = function.calcola_riempimento()
    assert risultato["riempimento_raggiunto"] is False
    assert "mancano 8 turni" in risultato["messaggio"]


def test_cambi():
    programma = manager.get_programma()
    tempi = manager.get_tempi_standard()
    tempo_cambi = [30, 90, 45, 315, 315, 90, 90, 315, 315]
    cambi_totale = 0
    for order in range(0, len(programma)-1):
        tempo = function.calcola_minuti_cambio(programma[order], programma[order + 1], tempi)
        cambi_totale += tempo
        assert tempo == tempo_cambi[order]
    assert cambi_totale == 1605


def test_cambio_da_fermo():
    fermo = {"codice_articolo": "000"}
    programma = manager.get_programma()
    tempi = manager.get_tempi_standard()
    tempo = function.calcola_minuti_cambio(fermo, programma[0], tempi)
    assert tempo == 0
    tempo2 = function.calcola_minuti_cambio(programma[0], fermo, tempi)
    assert tempo2 == 0



def test_turni_sufficienti():
    risposta = function.calcola_riempimento()
    assert risposta['riempimento_raggiunto'] == True
    assert 'il riempimento è sufficiente' in risposta['messaggio']


def test_niente_scenario(monkeypatch):
    monkeypatch.setattr(manager, "get_scenario", lambda: None)
    with pytest.raises(ValueError):
        function.calcola_riempimento()
    with pytest.raises(ValueError):
        function.leggi_programma()


@pytest.mark.parametrize(
    ('start', 'delta', 'stop'),
    [
        (datetime(2026, 12, 28, 6, 0), 720, datetime(2026, 12, 28, 18, 0)),
        (datetime(2026, 12, 29, 3, 0), 60, datetime(2026, 12, 29, 4, 0)),
        (datetime(2027, 1, 2, 20, 0), 240, datetime(2027, 1, 4, 8, 0)),
        (datetime(2027, 1, 1, 5, 0), 120, datetime(2027, 1, 2, 7, 0))
    ]
)

def test_aggiungi_minuti_lavoro(start, delta, stop):
    calendario = manager.get_calendario()
    scenario = manager.get_scenario()
    assert function.aggiungi_minuti_lavoro(start, delta, calendario, scenario) == stop


@pytest.mark.parametrize(
    ('data_limite', 'ritardo'),
    [
        (date(2026, 12, 26), 2),
        (date(2026, 12, 28), 0),
        (None, None)
    ]    
)

def test_ritardo_da_partenza(data_limite, ritardo):
    programma = manager.get_programma()
    programma[0]["data_limite"] = data_limite
    tempi = manager.get_tempi_standard()
    calendario = manager.get_calendario()
    scenario = manager.get_scenario()
    assert function.calcola_data(programma, 0, PARTENZA, tempi, calendario, scenario)['ritardo'] == ritardo


def test_leggi_programma():
    lista = function.leggi_programma(PARTENZA)
    assert len(lista) == 10
    assert [ordine["congelato"] for ordine in lista] == [True] * 4 + [False] * 6
    assert lista[9]['data_prevista'] == datetime(2027, 1, 5, 3, 5, tzinfo=ROMA)

@pytest.mark.parametrize("congelato", [True, False])
def test_trova_rotazioni(monkeypatch, congelato):
    programma = [
        {"codice_ordine": "ORD-004", "codice_articolo": "ART-004", "tipo_ordine": "LOTTO",
         "data_limite": date(2027, 1, 17), "posizione_programma": 1, "quantita_mq": 1500, "congelato": True},
        {"codice_ordine": "ORD-010", "codice_articolo": "ART-004", "tipo_ordine": "ROTAZIONE",
         "data_limite": None, "posizione_programma": 2, "quantita_mq": 800, "congelato": congelato},
    ]
    monkeypatch.setattr(function, "leggi_programma", lambda: programma)
    rotazione = function.trova_rotazioni("ART-004")
    assert (rotazione["codice_ordine"], rotazione["quantita_mq"], rotazione["congelato"]) == ("ORD-010", 800, congelato)
    assert function.trova_rotazioni("ART-001") is None