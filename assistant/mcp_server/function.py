"""Letture e calcoli sul programma di produzione.

Importa: database.manager
Non conosce: MCP, il modello, il database
"""
import math
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from assistant.database import manager
from decimal import Decimal
CARATTERISTICHE = {
    "PRESSA": ("formato", "tampone", "terra"),
    "SMALTERIA": ("formato", "tipo_engobbio", "tipo_smalto",
                "applicazione_engobbio", "applicazione_smalto",
                "scheda_digitale"),
}
GIORNI = ("Lunedì", "Martedì", "Mercoledì", "Giovedì", "Venerdì", "Sabato", "Domenica")

def calcola_durata_produzione(ordine: dict) -> int:
    """Restituisce i minuti di produzione di un ordine, senza i cambi."""
    mq_minuto = calcola_mq_minuto(ordine['larghezza_mm'], ordine['lunghezza_mm'], ordine['pezzi_min'])
    durata_produzione: float = ordine['mq_da_produrre'] / mq_minuto
    return math.ceil(durata_produzione)

def determina_tipo_cambio(prima: str | None, dopo: str | None) -> str | None:
    """Restituisce il tipo di cambio tra due prodotti, None se non cambia niente"""
    if prima == dopo:
        return None
    elif prima is None and dopo is not None:
        return "attiva"
    elif prima is not None and dopo is None:
        return "disattiva"
    else:
        return "cambio"

def trova_minuti(reparto: str, attributo: str, tipo: str, tempi: list[dict]) -> int:
    """Restituisce i minuti di un cambio tra due prodotti"""
    for riga in tempi:
        if riga['attributo'] == attributo and riga['tipo'] == tipo and riga['tipo_reparto'] == reparto:
            return riga['minuti']
    raise ValueError("tempo standard non trovato")

def calcola_minuti_cambio(precedente: dict, successivo: dict, tempi: list[dict]) -> int:
    """Restituisce il tempo di cambio tra due prodotti"""
    if precedente['codice_articolo'] == '000' or successivo['codice_articolo'] == '000':
        return 0
    totale = 0
    for reparto, caratteristiche in CARATTERISTICHE.items():
        minuti = [0]
        for caratteristica in caratteristiche:
            cambio = determina_tipo_cambio(precedente[caratteristica], successivo[caratteristica] )
            if cambio is None:
                continue
            minuti.append(trova_minuti(reparto, caratteristica, cambio, tempi))
        totale += max(minuti)         
    return totale

def calcola_minuti_produzione(programma: list[dict]) -> int:
    """Restituisce i minuti di produzione netti, senza cambi."""
    tempo = 0
    for ordine in programma:
        tempo += calcola_durata_produzione(ordine)
    return tempo

def calcola_minuti_cambio_programma(programma: list[dict], tempi: list[dict]) -> int:
    """Restituisce i minuti dei cambi."""
    tempo = 0
    for precedente, successivo in zip(programma, programma[1:]):
            tempo += calcola_minuti_cambio(precedente, successivo, tempi)
    return tempo
    
def calcola_minuti_programma(programma: list[dict], tempi: list[dict]) -> int:
    """Restituisce i minuti del programma: produzione più cambi."""
    return calcola_minuti_produzione(programma) + calcola_minuti_cambio_programma(programma, tempi)
    

def calcola_riempimento() -> dict:
    """Restituisce un dizionario con un messaggio e se riempimento_raggiunto"""
    programma = manager.get_programma()
    ordini = [ordine for ordine in programma if ordine['codice_articolo'] != '000']
    scenario = manager.get_scenario()
    if scenario is None:
        raise ValueError("Nessun scenario produttivo in vigore")
    produzione = calcola_minuti_produzione(ordini)
    durata_turno = scenario['durata_turno_minuti']
    turni = produzione // durata_turno
    soglia = scenario['soglia_riempimento_programma_minuti']
    messaggio = ''
    booleano = produzione >= soglia
    if  booleano:
        messaggio = f'Il programma copre {turni} turni di produzione e la soglia di riempimento è di {soglia // durata_turno} turni: il riempimento è sufficiente.'
    else:
        messaggio = f'Il programma copre {turni} turni di produzione e la soglia di riempimento è di {soglia // durata_turno} turni: il riempimento è insufficiente, mancano {(soglia // durata_turno) - turni} turni.'
    return {'riempimento_raggiunto': booleano, 'messaggio': messaggio }

def trova_turni(giorno: date, calendario: dict[str, list[dict]]) -> int:
    """Trova il numero di turni che si lavora in un giorno"""
    for festivo in calendario['festivi']:
        if giorno == festivo['data_festivo']:
            return festivo['numero_turni']
    for lavorativo in calendario['lavorativi']:
        if giorno.weekday() == GIORNI.index(lavorativo['giorno_settimana']):
            return lavorativo['numero_turni']
    return 0

def aggiungi_minuti_lavoro(inizio: datetime, minuti: int, calendario: dict, scenario: dict) -> datetime:
    """Restituisce data e ora dopo i minuti di lavoro indicati."""
    ora = scenario["ora_inizio_primo_turno"]
    giorno = (inizio - timedelta(hours=ora.hour, minutes=ora.minute)).date()
    if sum(lavorativo['numero_turni'] for lavorativo in calendario['lavorativi']) == 0:
        raise ValueError("Lo scenario non ha turni di lavoro")
    while True:
        turni = trova_turni(giorno, calendario)
        apertura = datetime.combine(giorno, ora, tzinfo=inizio.tzinfo)
        chiusura = apertura + timedelta(minutes=turni * scenario['durata_turno_minuti'])
        partenza = max(inizio, apertura)
        if partenza < chiusura:
            disponibili = int((chiusura - partenza).total_seconds() // 60)
            if minuti <= disponibili:
                return partenza + timedelta(minutes=minuti)
            minuti -= disponibili
        giorno += timedelta(days=1)

def calcola_fine(programma: list[dict], indice: int, partenza: datetime, tempi: list[dict], calendario: dict, scenario: dict) -> datetime:
    """Calcola l'orario di fine di una produzione"""
    tempo_produzione = calcola_durata_produzione(programma[indice])
    tempo_cambio = 0
    if indice > 0:
        tempo_cambio = calcola_minuti_cambio(programma[indice - 1], programma[indice], tempi)
        partenza = calcola_fine(programma, indice - 1, partenza, tempi, calendario, scenario)
    return aggiungi_minuti_lavoro(partenza, tempo_produzione + tempo_cambio, calendario, scenario)

def calcola_data(programma: list[dict], indice: int, partenza: datetime, tempi: list[dict], calendario: dict, scenario: dict) -> dict:
    """Calcola quando finisce l'ordine e se è in ritardo"""
    data_fine = calcola_fine(programma, indice, partenza, tempi, calendario, scenario)
    data_prevista = programma[indice]["data_limite"]
    ritardo = 0
    if data_prevista is None:
        ritardo = None
    elif data_fine.date() > data_prevista:
        ritardo = (data_fine.date() - data_prevista).days
    return {"data_prevista": data_fine, "ritardo": ritardo}

def leggi_programma(partenza: date = None) -> list[dict]:
    """Restituisce il programma con le date calcolate."""
    if partenza is None:
        partenza = datetime.now(ZoneInfo("Europe/Rome"))
    programma = manager.get_programma()
    tempi = manager.get_tempi_standard()
    calendario = manager.get_calendario()
    scenario = manager.get_scenario()
    if scenario is None:
        raise ValueError("Nessuno scenario produttivo in vigore")
    programma_produzione = []
    posizione = 0
    data_raggiunta = partenza
    fine_orizzonte = aggiungi_minuti_lavoro(partenza, scenario['orizzonte_congelato_minuti'], calendario, scenario)
    for ordine in programma:
        risultato = calcola_data(programma, posizione, partenza, tempi, calendario, scenario)
        ordine['data_prevista'] = risultato['data_prevista']
        ordine['ritardo'] = risultato['ritardo']
        ordine['congelato'] = False
        if fine_orizzonte > data_raggiunta:
            ordine['congelato'] = True
        data_raggiunta = ordine['data_prevista']
        posizione += 1
        programma_produzione.append({
            'posizione_programma': ordine['posizione_programma'], 
            'codice_ordine': ordine['codice_ordine'], 
            'tipo_ordine': ordine['richiedente'], 
            'quantita_mq': ordine['mq_da_produrre'], 
            'data_limite': ordine['data_limite'],
            'codice_articolo': ordine['codice_articolo'], 
            'nome_serie': ordine['nome_serie'], 
            'nome_colore': ordine['nome_colore'], 
            'larghezza_mm': ordine['larghezza_mm'], 
            'lunghezza_mm': ordine['lunghezza_mm'],
            'data_prevista': ordine['data_prevista'], 
            'ritardo': ordine['ritardo'], 
            'congelato': ordine['congelato']
        })
    return programma_produzione

def cerca_articoli_per_nome(testo: str) -> list[dict]:
    """Restituisce gli articoli il cui nome corrisponde al testo passato come parametro"""
    parole = testo.split()
    if parole == []:
        raise ValueError(f"Parametri errati: il testo da cercare è vuoto")
    articoli = manager.get_articoli_by_name(parole)
    return articoli

def leggi_articolo(codice_articolo: str) -> dict:
    """Legge la situazione giacenza e ordini di un articolo."""
    articolo = manager.get_articolo(codice_articolo)
    if articolo == None:
        raise ValueError(f"Parametri errati: l'articolo {codice_articolo} non esiste")
    programma = manager.get_programma()
    articolo['ordini'] = []
    for ordine in programma:
        if ordine["codice_articolo"] == codice_articolo:
            the_dict = {}
            the_dict['codice_ordine'] = ordine['codice_ordine']
            the_dict['tipo_ordine'] = ordine['richiedente']
            the_dict['data_limite'] = ordine['data_limite']
            the_dict['posizione_programma'] = ordine['posizione_programma']
            the_dict['quantita_mq'] = ordine['mq_da_produrre']
            articolo['ordini'].append(the_dict)
    return articolo

def calcola_mq_minuto(larghezza: int, lunghezza: int, pezzi_min: Decimal) -> float:
    """Restituisce i mq prodotti al minuto per un dato formato"""
    return (larghezza * lunghezza * float(pezzi_min)) / 1000000

def calcola_lotto_minimo(formato: dict, scenario: dict) -> int:
    """Restituisce il lotto minimo di produzione di un formato per un dato scenario"""
    return math.ceil(
        calcola_mq_minuto(
            formato['larghezza_mm'], 
            formato['lunghezza_mm'], 
            formato['pezzi_min']
        ) * scenario['produzione_lotto_minimo_minuti'])

def trova_ordine(codice_articolo: str, tipo_ordine: str) -> list[dict]:
    """Restituisce la lista degli ordini divisa per tipo di un articolo se è in programma"""
    lista_ordini = leggi_programma()
    ordini = []
    for ordine in lista_ordini:
        if ordine['codice_articolo'] == codice_articolo and ordine['tipo_ordine'] == tipo_ordine:
            the_dict = {}
            the_dict['codice_ordine'] = ordine['codice_ordine']
            the_dict['tipo_ordine'] = ordine['tipo_ordine']
            the_dict['data_limite'] = ordine['data_limite']
            the_dict['posizione_programma'] = ordine['posizione_programma']
            the_dict['quantita_mq'] = ordine['quantita_mq']
            the_dict['congelato'] = ordine['congelato']
            ordini.append(the_dict) 
    return ordini

def trova_rotazioni(codice_articolo:str) -> dict | None:
    """Restituisce la rotazione di un articolo"""
    rotazioni = trova_ordine(codice_articolo, "ROTAZIONE")
    if len(rotazioni) == 0:
        return None
    return rotazioni[0]

def trova_lotti(codice_articolo: str) -> list[dict]:
    """Restituisce la lista degi lotti di un articolo"""
    return trova_ordine(codice_articolo, "LOTTO")