"""Letture e calcoli sul programma di produzione.

Importa: database.manager
Non conosce: MCP, il modello, il database
"""
import math
from datetime import date, datetime, timedelta
from assistant.database import manager
CARATTERISTICHE = {
    "PRESSA": ("formato", "tampone", "terra"),
    "SMALTERIA": ("formato", "tipo_engobbio", "tipo_smalto",
                "applicazione_engobbio", "applicazione_smalto",
                "scheda_digitale"),
}
GIORNI = ("Lunedì", "Martedì", "Mercoledì", "Giovedì", "Venerdì", "Sabato", "Domenica")

def calcola_durata_produzione(ordine: dict) -> int:
    """Restituisce i minuti di produzione di un ordine, senza i cambi."""
    mq_minuto: float = (
        ordine['larghezza_mm'] * 
        ordine['lunghezza_mm'] *
        float(ordine['pezzi_min']) 
        ) / 1000000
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
        messaggio = f'Il programma copre {turni} turni di produzione e la soglia di riempimento è di {soglia // durata_turno} turni: il riempimento è insufficiente.'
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