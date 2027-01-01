from datetime import date, datetime, timedelta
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
    data_fine = function.calcola_fine(programma, 0, PARTENZA, tempi, calendario, scenario)
    assert function.calcola_ritardo(data_fine, data_limite) == ritardo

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
    
ARTICOLO = {"codice_articolo": "ART-002", "giacenza_mq": 1300, "giacenza_minima_mq": 1000,
            "larghezza_mm": 200, "lunghezza_mm": 500, "pezzi_min": 20}
SCENARIO = {"produzione_lotto_minimo_minuti": 360}


@pytest.mark.parametrize("quantita, sufficiente, giacenza", [
    (200, True, 1100),
    (1300, True, 0),          # uguale: copre
    (1500, False, 1300),      # non copre: la giacenza non cambia
])
def test_copri_con_giacenza(quantita, sufficiente, giacenza):
    risultato = function.copri_con_giacenza(quantita, ARTICOLO)
    assert (risultato["sufficiente"], risultato["giacenza_mq"]) == (sufficiente, giacenza)
    assert ARTICOLO["giacenza_mq"] == 1300      # l'articolo di partenza non cambia


@pytest.mark.parametrize("quantita, articolo", [(None, ARTICOLO), (200, None)])
def test_copri_con_giacenza_parametri_mancanti(quantita, articolo):
    with pytest.raises(ValueError):
        function.copri_con_giacenza(quantita, articolo)


def test_crea_ordine():
    assert function.crea_ordine("ART-002", "ROTAZIONE", 720) == {
        "codice_articolo": "ART-002", "tipo_ordine": "ROTAZIONE", "quantita_mq": 720,
        "data_limite": None, "codice_ordine": None, "posizione_programma": None}


def test_crea_ordine_tipo_non_valido():
    with pytest.raises(ValueError, match="PIPPO"):
        function.crea_ordine("ART-002", "PIPPO", 720)


@pytest.mark.parametrize("residuo, quantita", [
    (1000, None),      # uguale alla minima: niente da fare
    (800, 720),        # mancano 200: vale il lotto minimo
    (100, 900),        # mancano 900
])
def test_ripristina_minima(residuo, quantita):
    ordine = function.ripristina_minima(residuo, ARTICOLO, SCENARIO)
    if quantita is None:
        assert ordine is None
    else:
        assert ordine == function.crea_ordine("ART-002", "ROTAZIONE", quantita)


def crea_rotazione(quantita, congelato=False):
    return {"codice_articolo": "ART-002", "codice_ordine": "ORD-010", "tipo_ordine": "ROTAZIONE",
            "data_limite": None, "posizione_programma": 10, "quantita_mq": quantita, "congelato": congelato}


def riassumi(ordine):
    """Riduce un ordine a codice, posizione e quantità, per confrontarlo in una riga."""
    if ordine is None:
        return None
    return (ordine["codice_ordine"], ordine["posizione_programma"], ordine["quantita_mq"])


@pytest.mark.parametrize("esistente, attesa", [
    (None, (None, None, 900)),
    (crea_rotazione(800), ("ORD-010", 10, 900)),
    (crea_rotazione(900), None),
    (crea_rotazione(2400), None),
    (crea_rotazione(2400, True), None),
    (crea_rotazione(800, True), None),
])
def test_accorpa_rotazione(monkeypatch, esistente, attesa):
    monkeypatch.setattr(function, "trova_rotazioni", lambda _: esistente)
    nuova = function.crea_ordine("ART-002", "ROTAZIONE", 900)
    assert riassumi(function.accorpa_rotazione(nuova, ARTICOLO)) == attesa


def test_accorpa_rotazione_niente_da_ripristinare(monkeypatch):
    monkeypatch.setattr(function, "trova_rotazioni", lambda _: crea_rotazione(800))
    assert function.accorpa_rotazione(None, ARTICOLO) is None


@pytest.mark.parametrize("quantita_lotto, esistente, attesa", [
    (1000, crea_rotazione(2400), ("ORD-010", 10, 1400)),
    (720, crea_rotazione(2400), ("ORD-010", 10, 1680)),
    (2000, crea_rotazione(2400), ("ORD-010", 10, 720)),
    (2400, crea_rotazione(2400), ("ORD-010", 10, 720)),
    (2500, crea_rotazione(2400), None),
    (720, crea_rotazione(2400, True), None),
    (1000, None, None),
])
def test_riduci_rotazione(monkeypatch, quantita_lotto, esistente, attesa):
    monkeypatch.setattr(function, "trova_rotazioni", lambda _: esistente)
    lotto = function.crea_ordine("ART-002", "LOTTO", quantita_lotto, date(2027, 1, 20))
    assert riassumi(function.riduci_rotazione(lotto, ARTICOLO, SCENARIO)) == attesa


def test_riduci_rotazione_senza_lotto(monkeypatch):
    monkeypatch.setattr(function, "trova_rotazioni", lambda _: crea_rotazione(2400))
    with pytest.raises(ValueError):
        function.riduci_rotazione(None, ARTICOLO, SCENARIO)


@pytest.mark.parametrize("prima, dopo", [
    ([], ["nuovo"]),
    (["L1", "L2", "R1"], ["L1", "L2", "nuovo", "R1"]),
    (["L1", "R1", "L2", "R2"], ["L1", "R1", "L2", "nuovo", "R2"]),
    (["L1", "R1", "R2"], ["L1", "nuovo", "R1", "R2"]),
    (["L1*", "R1*"], ["L1*", "R1*", "nuovo"]),
    (["L1*", "R1*", "R2"], ["L1*", "R1*", "nuovo", "R2"]),
    (["R1"], ["nuovo", "R1"]),
])
def test_inserisci_lotto(prima, dopo):
    programma = [{"codice_ordine": codice, "posizione_programma": posizione,
                  "tipo_ordine": "ROTAZIONE" if codice.startswith("R") else "LOTTO",
                  "congelato": codice.endswith("*")}
                 for posizione, codice in enumerate(prima, start=1)]
    nuovo = function.crea_ordine("ART-002", "LOTTO", 1500, date(2027, 1, 20), codice_ordine="nuovo")
    risultato = function.inserisci_lotto(nuovo, programma)
    assert [ordine["codice_ordine"] for ordine in risultato] == dopo
    assert [ordine["posizione_programma"] for ordine in risultato] == list(range(1, len(dopo) + 1))
    # il programma di partenza non deve cambiare
    assert [ordine["codice_ordine"] for ordine in programma] == prima
    assert [ordine["posizione_programma"] for ordine in programma] == list(range(1, len(prima) + 1))

@pytest.mark.parametrize("giacenza, esistente, attesa", [
    (1000, None, []),
    (800, None, [(None, 11, 720)]),
    (100, crea_rotazione(800), [("ORD-010", 10, 900)]),
    (100, crea_rotazione(2400), []),
    (100, crea_rotazione(800, True), []),
])
def test_ordini_da_giacenza(monkeypatch, giacenza, esistente, attesa):
    monkeypatch.setattr(function, "trova_rotazioni", lambda _: esistente)
    programma = [{}] * 10      # conta solo la lunghezza
    ordini = function.ordini_da_giacenza(giacenza, ARTICOLO, SCENARIO, programma)
    assert [riassumi(ordine) for ordine in ordini] == attesa

@pytest.mark.parametrize("quantita, esistente, attesa", [
    (1500, None, [(None, 10, 1500)]),
    (500, None, [(None, 10, 720)]),
    (1000, crea_rotazione(2400), [(None, 10, 1000), ("ORD-010", 11, 1400)]),
    (1500, crea_rotazione(800), [(None, 10, 1500)]),
    (1000, crea_rotazione(2400, True), [(None, 11, 1000)]),
])
def test_ordini_da_lotto(monkeypatch, quantita, esistente, attesa):
    monkeypatch.setattr(function, "trova_rotazioni", lambda _: esistente)
    programma = [{"codice_ordine": f"ORD-00{posizione}", "tipo_ordine": "LOTTO", "congelato": True,
                  "posizione_programma": posizione} for posizione in range(1, 10)]
    if esistente is not None:
        programma.append(esistente.copy())
    ordini = function.ordini_da_lotto(quantita, date(2027, 1, 20), ARTICOLO, SCENARIO, programma)
    assert [riassumi(ordine) for ordine in ordini] == attesa
    assert (ordini[0]["tipo_ordine"], ordini[0]["data_limite"]) == ("LOTTO", date(2027, 1, 20))


def test_trova_posizione_ordine_assente():
    with pytest.raises(ValueError, match="ORD-999"):
        function.trova_posizione("ORD-999", [])


DOMANI = date.today() + timedelta(days=1)


@pytest.mark.parametrize("codice, quantita, giacenza, attesa", [
    ("ART-002", 200, 1100, []),
    ("ART-002", 500, 800, [(None, 11, 720)]),
    ("ART-004", 1000, 200, [(None, 10, 1000), ("ORD-010", 11, 1400)]),
    ("ART-001", 1500, 1000, [(None, 10, 1500)]),
])
def test_calcola_produzione_articolo(codice, quantita, giacenza, attesa):
    risultato = function.calcola_produzione_articolo(codice, quantita, DOMANI)
    assert (risultato["codice_articolo"], risultato["giacenza_mq"]) == (codice, giacenza)
    assert [riassumi(ordine) for ordine in risultato["ordini"]] == attesa


def test_calcola_produzione_articolo_campi():
    risultato = function.calcola_produzione_articolo("ART-002", 200, DOMANI)
    assert set(risultato) == {"azione", "codice_articolo", "nome_serie", "nome_colore",
                              "larghezza_mm", "lunghezza_mm", "giacenza_mq", "ordini"}


@pytest.mark.parametrize("codice, quantita, data_limite, messaggio", [
    ("ART-999", 500, DOMANI, "ART-999"),
    ("ART-002", 0, DOMANI, "quantità"),
    ("ART-002", -5, DOMANI, "quantità"),
    ("ART-002", 500, date.today() - timedelta(days=1), "data limite"),
])
def test_calcola_produzione_articolo_parametri_errati(codice, quantita, data_limite, messaggio):
    with pytest.raises(ValueError, match=messaggio):
        function.calcola_produzione_articolo(codice, quantita, data_limite)


def test_calcola_produzione_articolo_scade_oggi():
    function.calcola_produzione_articolo("ART-002", 200, date.today())
    
@pytest.mark.parametrize("quantita, esistente, giacenza, rotazione", [
    (300, None, "passa da 1300 a 1000 mq", "Non serve una ROTAZIONE."),                       
    (500, crea_rotazione(2400), "passa da 1300 a 800 mq", "basta a ripristinare la minima."),  
    (500, crea_rotazione(2400, True), "copre", "basta a ripristinare la minima."),            
    (1200, crea_rotazione(800), "copre", "va aumentata a 900 mq la ROTAZIONE a programma."),  
    (500, None, "copre", "va programmata una ROTAZIONE di 720 mq."),                          
    (1200, crea_rotazione(800, True), "copre", "ma è nell'orizzonte congelato."),             
    (1500, crea_rotazione(2400), "un LOTTO di 1500 mq", "va ridotta a 900 mq."),              
    (1500, None, "un LOTTO di 1500 mq", "Non ci sono ROTAZIONI a programma."),                
    (1500, crea_rotazione(800), "non copre", "non basta e resta invariata."),                 
    (1500, crea_rotazione(2400, True), "non copre", "è nell'orizzonte congelato e resta invariata."),  
])
def test_descrivi_azione(monkeypatch, quantita, esistente, giacenza, rotazione):
    monkeypatch.setattr(function, "trova_rotazioni", lambda _: esistente and esistente.copy())
    programma = [] if esistente is None else [esistente]
    copertura = function.copri_con_giacenza(quantita, ARTICOLO)
    if copertura["sufficiente"]:
        ordini = function.ordini_da_giacenza(copertura["giacenza_mq"], ARTICOLO, SCENARIO, programma)
    else:
        ordini = function.ordini_da_lotto(quantita, DOMANI, ARTICOLO, SCENARIO, programma)
    azione = function.descrivi_azione(quantita, copertura, ARTICOLO, ordini)
    assert giacenza in azione
    assert azione.endswith(rotazione)

def test_calcola_produzione_articolo_azione():
    risultato = function.calcola_produzione_articolo("ART-004", 1000, DOMANI)
    assert risultato["azione"] == (
        "La giacenza di 200 mq non copre la richiesta di 1000 mq: va programmato un LOTTO di 1000 mq. "
        "La ROTAZIONE a programma va ridotta a 1400 mq.")

FINE = datetime(2026, 12, 28, 23, 0, tzinfo=ROMA)


@pytest.mark.parametrize("data_limite, ritardo", [
    (date(2026, 12, 26), 2),
    (date(2026, 12, 28), 0),
    (date(2026, 12, 30), 0),
    (None, None),
])
def test_calcola_ritardo(data_limite, ritardo):
    assert function.calcola_ritardo(FINE, data_limite) == ritardo


@pytest.mark.parametrize("minuti, congelato", [
    (-1, True),
    (0, False),
    (1, False),
])
def test_calcola_congelato(minuti, congelato):
    fine_orizzonte = datetime(2026, 12, 30, 6, 0, tzinfo=ROMA)
    data_inizio = fine_orizzonte + timedelta(minutes=minuti)
    assert function.calcola_congelato(data_inizio, fine_orizzonte) is congelato

def test_completa_programma():
    programma = function.completa_programma(PARTENZA)
    assert [ordine["congelato"] for ordine in programma] == [True] * 4 + [False] * 6
    assert programma[0]["data_prevista"] == datetime(2026, 12, 28, 18, 0, tzinfo=ROMA)
    assert programma[9]["data_prevista"] == datetime(2027, 1, 5, 3, 5, tzinfo=ROMA)
    assert programma[9]["ritardo"] is None          # una ROTAZIONE non ha data limite
    assert programma[0]["tampone"] == "TAM-001"     # restano i dati per i cambi
    
@pytest.mark.parametrize("codice, quantita, data_limite, data_prevista, ritardo", [
    ("ART-004", 1000, date(2027, 1, 2), datetime(2027, 1, 4, 15, 25, tzinfo=ROMA), 2),
    ("ART-004", 1000, date(2027, 1, 4), datetime(2027, 1, 4, 15, 25, tzinfo=ROMA), 0),
    ("ART-004", 500, date(2027, 1, 20), datetime(2027, 1, 4, 13, 5, tzinfo=ROMA), 0),
    ("ART-004", 720, date(2027, 1, 20), datetime(2027, 1, 4, 13, 5, tzinfo=ROMA), 0),
    ("ART-001", 1500, date(2027, 1, 20), datetime(2027, 1, 4, 19, 35, tzinfo=ROMA), 0),
])
def test_calcola_data(codice, quantita, data_limite, data_prevista, ritardo):
    assert function.calcola_data(codice, quantita, data_limite, PARTENZA) == {
        "data_prevista": data_prevista, "ritardo": ritardo}


def test_calcola_data_da_adesso():
    risultato = function.calcola_data("ART-004", 1000, DOMANI)
    assert risultato["data_prevista"] > datetime.now(ROMA)


def test_calcola_data_articolo_inesistente():
    with pytest.raises(ValueError, match="ART-999"):
        function.calcola_data("ART-999", 1000, DOMANI, PARTENZA)


@pytest.mark.parametrize("quantita, data_limite, messaggio", [
    (None, date(2027, 1, 20), "quantità"),
    (0, date(2027, 1, 20), "quantità"),
    (-5, date(2027, 1, 20), "quantità"),
    (1000, date(2026, 12, 27), "2026-12-27"),
])
def test_calcola_data_parametri_errati(quantita, data_limite, messaggio):
    with pytest.raises(ValueError, match=messaggio):
        function.calcola_data("ART-004", quantita, data_limite, PARTENZA)


def test_calcola_data_scade_oggi():
    assert function.calcola_data("ART-004", 1000, PARTENZA.date(), PARTENZA)["ritardo"] == 7


def test_calcola_data_senza_scenario(monkeypatch):
    monkeypatch.setattr(manager, "get_scenario", lambda: None)
    with pytest.raises(ValueError, match="scenario"):
        function.calcola_data("ART-004", 1000, date(2027, 1, 20), PARTENZA)




# Le caselle di una proposta

@pytest.mark.parametrize("vecchio, nuovo, attesi", [
    (1300, 1100, ("1300", "1100")),
    (None, date(2027, 1, 20), (None, "2027-01-20")),
    (None, None, (None, None)),
])
def test_crea_casella(vecchio, nuovo, attesi):
    assert function.crea_casella("ORD-011", "ordine", "data_limite", vecchio, nuovo) == {
        "record": "ORD-011", "tabella": "ordine", "colonna": "data_limite",
        "valore_vecchio": attesi[0], "valore_nuovo": attesi[1]}


def test_caselle_giacenza():
    assert function.caselle_giacenza("ART-002", 1100) == [
        {"record": "ART-002", "tabella": "magazzino", "colonna": "giacenza_mq",
         "valore_vecchio": "1300", "valore_nuovo": "1100"}]


def test_caselle_giacenza_invariata():
    assert function.caselle_giacenza("ART-004", 200) == []


@pytest.mark.parametrize("prefisso, numero, codice", [
    ("ORD", 11, "ORD-011"),
    ("PRG", 7, "PRG-007"),
    ("ORD", 1000, "ORD-1000"),
])
def test_crea_codice(prefisso, numero, codice):
    assert function.crea_codice(prefisso, numero) == codice


@pytest.mark.parametrize("tipo, data_limite, data_attesa", [
    ("LOTTO", date(2027, 1, 20), "2027-01-20"),
    ("ROTAZIONE", None, None),
])
def test_caselle_ordine_nuovo(tipo, data_limite, data_attesa):
    ordine = function.crea_ordine("ART-001", tipo, 1500, data_limite, posizione_programma=10)
    caselle = function.caselle_ordine_nuovo(ordine, "ORD-011", "PRG-011")
    assert [(casella["record"], casella["tabella"], casella["colonna"], casella["valore_nuovo"])
            for casella in caselle] == [
        ("ORD-011", "ordine", "codice_articolo", "ART-001"),
        ("ORD-011", "ordine", "richiedente", tipo),
        ("ORD-011", "ordine", "data_limite", data_attesa),
        ("ORD-011", "ordine", "mq_richiesti", "1500"),
        ("PRG-011", "programma_produzione", "codice_ordine", "ORD-011"),
        ("PRG-011", "programma_produzione", "mq_da_produrre", "1500"),
        ("PRG-011", "programma_produzione", "posizione_programma", "10"),
    ]
    assert all(casella["valore_vecchio"] is None for casella in caselle)


@pytest.mark.parametrize("codice_ordine, quantita, attese", [
    ("ORD-010", 1400, [("ORD-010", "ordine", "mq_richiesti", "2400", "1400"),
                       ("PRG-010", "programma_produzione", "mq_da_produrre", "2400", "1400")]),
    ("ORD-010", 2400, []),                                                  # non cambia niente
    ("ORD-008", 720, [("ORD-008", "ordine", "mq_richiesti", "500", "720")]),   # 500 richiesti, già 720 da produrre
])
def test_caselle_ordine_modificato(codice_ordine, quantita, attese):
    ordine = function.crea_ordine("ART-004", "ROTAZIONE", quantita, codice_ordine=codice_ordine)
    caselle = function.caselle_ordine_modificato(ordine, manager.get_programma())
    assert [tuple(casella.values()) for casella in caselle] == attese


def test_caselle_posizioni():
    programma = function.completa_programma(PARTENZA)
    lotto = function.crea_ordine("ART-004", "LOTTO", 1000, date(2027, 1, 20))
    sequenza = function.inserisci_lotto(lotto, programma)
    caselle = function.caselle_posizioni(programma, sequenza)
    assert [tuple(casella.values()) for casella in caselle] == [      # solo la ROTAZIONE, non il LOTTO nuovo
        ("PRG-010", "programma_produzione", "posizione_programma", "10", "11")]


def test_caselle_posizioni_due_rotazioni():
    programma = [{"codice_ordine": f"ORD-00{posizione}", "codice_programma": f"PRG-00{posizione}",
                  "tipo_ordine": tipo, "congelato": False, "posizione_programma": posizione}
                 for posizione, tipo in enumerate(["LOTTO", "ROTAZIONE", "ROTAZIONE"], start=1)]
    lotto = function.crea_ordine("ART-004", "LOTTO", 1000, date(2027, 1, 20))
    caselle = function.caselle_posizioni(programma, function.inserisci_lotto(lotto, programma))
    assert [(casella["record"], casella["valore_vecchio"], casella["valore_nuovo"]) for casella in caselle] == [
        ("PRG-002", "2", "3"), ("PRG-003", "3", "4")]


def test_caselle_posizioni_invariate():
    programma = manager.get_programma()
    assert function.caselle_posizioni(programma, programma) == []




@pytest.mark.parametrize("codice, quantita, totale", [
    ("ART-002", 200, 1),        # solo la giacenza
    ("ART-002", 500, 8),        # giacenza e ROTAZIONE nuova
    ("ART-004", 1000, 10),      # LOTTO nuovo, ROTAZIONE ridotta e spostata
    ("ART-001", 1500, 8),       # LOTTO nuovo, ROTAZIONE di un altro articolo spostata
])
def test_prepara_caselle(codice, quantita, totale):
    calcolo = function.calcola_produzione_articolo(codice, quantita, DOMANI)
    assert len(function.prepara_caselle(calcolo)) == totale


def test_prepara_caselle_lotto_e_rotazione():
    calcolo = function.calcola_produzione_articolo("ART-004", 1000, DOMANI)
    caselle = function.prepara_caselle(calcolo)
    nuove = {casella["record"] for casella in caselle if casella["colonna"] in ("codice_articolo", "codice_ordine")}
    assert nuove == {"ORD-011", "PRG-011"}      # codici mai usati
    assert {(casella["record"], casella["colonna"], casella["valore_vecchio"], casella["valore_nuovo"])
            for casella in caselle if casella["record"] in ("ORD-010", "PRG-010")} == {
        ("ORD-010", "mq_richiesti", "2400", "1400"),
        ("PRG-010", "mq_da_produrre", "2400", "1400"),
        ("PRG-010", "posizione_programma", "10", "11")}