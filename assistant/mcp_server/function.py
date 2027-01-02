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
    mq_minuto = calcola_mq_minuto(ordine)
    durata_produzione: float = ordine['quantita_mq'] / mq_minuto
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

def calcola_ritardo(data_fine: datetime, data_limite: date) -> int | None:
    """Restituisce i giorni di ritardo sulla data limite: 0 se è in orario, None se non c'è una data limite."""
    ritardo = 0
    if data_limite is None:
        ritardo = None
    elif data_fine.date() > data_limite:
        ritardo = (data_fine.date() - data_limite).days
    return ritardo

def calcola_congelato(data_inizio, fine_orizzonte) -> bool:
    """Dice se un ordine è nell'orizzonte congelato, cioè se inizia prima che finisca."""
    if data_inizio < fine_orizzonte:
        return True
    return False

def completa_programma(partenza: date = None, programma: list[dict] = None) -> list[dict]:
    """Restituisce il programma di get_programma con data_prevista, ritardo e congelato per ogni ordine."""
    if partenza is None:
        partenza = datetime.now(ZoneInfo("Europe/Rome"))
    if programma is None:
        programma = manager.get_programma()
    tempi = manager.get_tempi_standard()
    calendario = manager.get_calendario()
    scenario = manager.get_scenario()
    if scenario is None:
        raise ValueError("Nessuno scenario produttivo in vigore")
    programma_produzione = []
    fine_orizzonte = aggiungi_minuti_lavoro(partenza, scenario['orizzonte_congelato_minuti'], calendario, scenario)
    inizio = partenza
    for indice, ordine in enumerate(programma):
        ordine['data_prevista'] = calcola_fine(programma, indice, partenza, tempi, calendario, scenario)
        ordine['ritardo'] = calcola_ritardo(ordine['data_prevista'], ordine['data_limite'])
        ordine['congelato'] = calcola_congelato(inizio, fine_orizzonte)
        inizio = ordine['data_prevista']
        programma_produzione.append(ordine)
    return programma_produzione

def leggi_programma(partenza: date = None) -> list[dict]:
    """Restituisce il programma con le date calcolate, solo con i campi da mostrare."""
    if partenza is None:
        partenza = datetime.now(ZoneInfo("Europe/Rome"))
    programma_produzione = []
    programma = completa_programma(partenza)
    for ordine in programma:
        programma_produzione.append({
            'posizione_programma': ordine['posizione_programma'], 
            'codice_ordine': ordine['codice_ordine'], 
            'tipo_ordine': ordine['tipo_ordine'], 
            'quantita_mq': ordine['quantita_mq'], 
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
            the_dict['tipo_ordine'] = ordine['tipo_ordine']
            the_dict['data_limite'] = ordine['data_limite']
            the_dict['posizione_programma'] = ordine['posizione_programma']
            the_dict['quantita_mq'] = ordine['quantita_mq']
            articolo['ordini'].append(the_dict)
    return articolo

def calcola_formato(larghezza: int, lunghezza: int, pezzi_min: Decimal) -> dict:
    """Restituisce un dizionario col formato"""
    return {'larghezza_mm': larghezza, 
            'lunghezza_mm': lunghezza, 
            'pezzi_min': pezzi_min}
    
def calcola_mq_minuto(formato: dict) -> float:
    """Restituisce i mq prodotti al minuto per un dato formato"""
    return (formato['larghezza_mm'] * formato['lunghezza_mm'] * float(formato['pezzi_min'])) / 1000000

def calcola_lotto_minimo(formato: dict, scenario: dict) -> int:
    """Restituisce il lotto minimo di produzione di un formato per un dato scenario"""
    return math.ceil(
        calcola_mq_minuto(formato) * scenario['produzione_lotto_minimo_minuti'])

def trova_ordine(codice_articolo: str, tipo_ordine: str) -> list[dict]:
    """Restituisce la lista degli ordini divisa per tipo di un articolo se è in programma"""
    lista_ordini = leggi_programma()
    ordini = []
    for ordine in lista_ordini:
        if ordine['codice_articolo'] == codice_articolo and ordine['tipo_ordine'] == tipo_ordine:
            the_dict = {}
            the_dict['codice_articolo'] = codice_articolo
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

def copri_con_giacenza(quantita_mq: int, articolo: dict) -> dict:
    """Restituisce un dizionario che dice se è possibile coprire l'ordine con la giacenza"""
    if quantita_mq == None:
        raise ValueError("Quantità ordine non specificata")
    if articolo == None:
        raise ValueError("Articolo non specificato")
    the_dict = {'sufficiente': False, 'giacenza_mq': articolo['giacenza_mq']}
    if articolo['giacenza_mq'] >= quantita_mq:
        the_dict['sufficiente'] = True
        the_dict['giacenza_mq'] -= quantita_mq
    return the_dict

def crea_ordine(codice_articolo: str, tipo_ordine: str, quantita_mq: int, data_limite: date | None = None,
                codice_ordine: str | None = None, posizione_programma: int | None = None) -> dict:
    """Costruisce il dizionario di un ordine da inserire a programma"""
    if codice_articolo == None:
        raise ValueError("Codice articolo non specificato")
    if tipo_ordine == None:
        raise ValueError("Tipo ordine non specificato")
    if tipo_ordine not in ['LOTTO', 'ROTAZIONE', 'FERMO']:
        raise ValueError(f"Tipo ordine {tipo_ordine} non valido")
    if quantita_mq == None:
        raise ValueError("Quantità mq non specificata")
    return ({
        "codice_articolo": codice_articolo,
        "tipo_ordine": tipo_ordine,
        "quantita_mq": quantita_mq,
        "data_limite": data_limite,
        "codice_ordine": codice_ordine,
        "posizione_programma": posizione_programma
    })

def ripristina_minima(giacenza_attuale: int, articolo: dict, scenario: dict) -> dict | None:
    """
    Restituisce la ROTAZIONE da inserire nel programma per ripristinare la giacenza.
    Eventuali duplicazioni saranno accorpate successivamente.
    """
    quantita = max((articolo['giacenza_minima_mq']-giacenza_attuale), calcola_lotto_minimo(articolo, scenario))
    if articolo['giacenza_minima_mq'] > giacenza_attuale:
        return crea_ordine(articolo['codice_articolo'], 'ROTAZIONE', quantita)

def accorpa_rotazione(nuova: dict | None, articolo: dict) -> dict | None:
    """Unisce la ROTAZIONE nuova a quella a programma. None se non c'è niente da cambiare."""
    if nuova is None:
        return None
    esistente = trova_rotazioni(articolo['codice_articolo'])
    if esistente is None:
        return nuova
    if esistente['congelato'] or esistente['quantita_mq'] >= nuova['quantita_mq']:
        return None
    return crea_ordine(articolo['codice_articolo'], 
                       'ROTAZIONE', 
                       nuova['quantita_mq'],
                       codice_ordine=esistente['codice_ordine'],
                       posizione_programma=esistente['posizione_programma'])

def riduci_rotazione(nuovo: dict, articolo: dict, scenario: dict) -> dict | None:
    """Riduce la rotazione già a programma dell'importo del nuovo lotto"""
    esistente = trova_rotazioni(articolo['codice_articolo'])
    if esistente == None:
        return None
    if nuovo is None:
        raise ValueError("Non c'è un ordine")
    if esistente['congelato']:
        return None
    if  esistente['quantita_mq'] < nuovo['quantita_mq']:
        return None
    esistente['quantita_mq'] = max(calcola_lotto_minimo(articolo, scenario),
                                   esistente['quantita_mq'] - nuovo['quantita_mq'])
    return crea_ordine(esistente['codice_articolo'], 
                       esistente['tipo_ordine'],
                       esistente['quantita_mq'],
                       codice_ordine=esistente['codice_ordine'],
                       posizione_programma=esistente['posizione_programma'])

def inserisci_lotto(nuovo: dict, programma: list[dict]) -> list[dict]:
    """Inserisce il nuovo lotto in fondo al programma"""
    programma_aggiornato = [ordine.copy() for ordine in programma]
    indice = len(programma_aggiornato)
    while (indice > 0 and programma_aggiornato[indice - 1]['tipo_ordine'] == 'ROTAZIONE'
           and not programma_aggiornato[indice - 1]['congelato']):
        indice = indice - 1
    programma_aggiornato.insert(indice, nuovo.copy())
    for posizione, ordine in enumerate(programma_aggiornato, start=1):
        ordine['posizione_programma'] = posizione
    return programma_aggiornato

def ordini_da_giacenza(giacenza_mq: int, articolo: dict, scenario: dict, programma: list[dict]) -> list[dict]:
    """Restituisce gli ordini da inserire o modificare quando la giacenza copre la richiesta."""
    rotazione = accorpa_rotazione(ripristina_minima(giacenza_mq, articolo, scenario), articolo)
    if rotazione is None:
        return []
    if rotazione['posizione_programma'] is None:
        rotazione['posizione_programma'] = len(programma) + 1
    return [rotazione]

def trova_posizione(codice_ordine: str | None, programma: list[dict]) -> int:
    """Restituisce la posizione a programma di un ordine. codice_ordine è None per un ordine nuovo."""
    for ordine in programma:
        if ordine['codice_ordine'] == codice_ordine:
            return ordine['posizione_programma']
    raise ValueError(f"L'ordine {codice_ordine} non è a programma")
 
def ordini_da_lotto(quantita_mq, data_limite, articolo, scenario, programma) -> list[dict]:
    """Restituisce gli ordini da inserire o modificare quando la giacenza non copre la richiesta."""
    lotto = crea_ordine(articolo['codice_articolo'], 'LOTTO', 
                        max(quantita_mq, calcola_lotto_minimo(articolo, scenario)),
                        data_limite)
    rotazione = riduci_rotazione(lotto, articolo, scenario)
    sequenza = inserisci_lotto(lotto, programma)
    lotto['posizione_programma'] = trova_posizione(None, sequenza)
    if rotazione is None:
        return [lotto]
    rotazione['posizione_programma'] = trova_posizione(rotazione['codice_ordine'], sequenza)
    return [lotto, rotazione]

def descrivi_azione(quantita_mq: int, copertura: dict, articolo: dict, ordini: list[dict]) -> str:
    """
    Spiega in due frasi come si copre la richiesta: la prima sulla giacenza, la seconda sulla ROTAZIONE. 
    Dice che cosa va fatto, non che è stato fatto: la proposta non è ancora registrata.
    """
    prima = articolo['giacenza_mq']
    residua = copertura['giacenza_mq']
    minima = articolo['giacenza_minima_mq']
    esistente = trova_rotazioni(articolo['codice_articolo'])
    if copertura['sufficiente']:
        giacenza = (f"La giacenza copre la richiesta di {quantita_mq} mq: "
                    f"passa da {prima} a {residua} mq, con una minima di {minima} mq.")
        manca = minima - residua
        if manca <= 0:
            return f"{giacenza} Non serve una ROTAZIONE."
        if ordini:
            quantita = ordini[0]['quantita_mq']
            if ordini[0]['codice_ordine'] is None:
                return f"{giacenza} Per ripristinare la minima va programmata una ROTAZIONE di {quantita} mq."
            return f"{giacenza} Per ripristinare la minima va aumentata a {quantita} mq la ROTAZIONE a programma."
        if esistente['quantita_mq'] >= manca:
            return f"{giacenza} La ROTAZIONE a programma basta a ripristinare la minima."
        return (f"{giacenza} Per ripristinare la minima servirebbe aumentare la ROTAZIONE a programma, "
                "ma è nell'orizzonte congelato.")
    giacenza = (f"La giacenza di {prima} mq non copre la richiesta di {quantita_mq} mq: "
                f"va programmato un LOTTO di {ordini[0]['quantita_mq']} mq.")
    if len(ordini) == 2:
        return f"{giacenza} La ROTAZIONE a programma va ridotta a {ordini[1]['quantita_mq']} mq."
    if esistente is None:
        return f"{giacenza} Non ci sono ROTAZIONI a programma."
    if esistente['congelato']:
        return f"{giacenza} La ROTAZIONE a programma è nell'orizzonte congelato e resta invariata."
    return f"{giacenza} La ROTAZIONE a programma non basta e resta invariata."

def controlla_richiesta(quantita_mq, data_limite, oggi):
    """Controlla quantità e data limite di una richiesta: se non sono valide solleva ValueError."""
    if quantita_mq is None or quantita_mq <= 0:
        raise ValueError("Non si può passare una quantità nulla o uguale o inferiore a 0")
    if data_limite < oggi:
        raise ValueError(f"La data limite è passata: {data_limite}")

def calcola_produzione_articolo(codice_articolo: str, quantita_mq: int, data_limite: date) -> dict:
    """Calcola l'inserimento in produzione di un nuovo ordine"""
    ordini = []
    articolo = leggi_articolo(codice_articolo)
    controlla_richiesta(quantita_mq, data_limite, datetime.now(ZoneInfo("Europe/Rome")).date())
    scenario = manager.get_scenario()
    programma = leggi_programma()
    articolo |= manager.get_formato(codice_articolo)
    copertura = copri_con_giacenza(quantita_mq, articolo)
    if copertura['sufficiente']:
        ordini = ordini_da_giacenza(copertura['giacenza_mq'],
                                         articolo,
                                         scenario,
                                         programma)
    else:
        ordini = ordini_da_lotto(quantita_mq, data_limite, articolo, scenario, programma)
    return {
        'azione': descrivi_azione(quantita_mq, copertura, articolo, ordini),
        'codice_articolo': articolo['codice_articolo'], 
        'nome_serie': articolo['nome_serie'], 
        'nome_colore': articolo['nome_colore'], 
        'larghezza_mm': articolo['larghezza_mm'], 
        'lunghezza_mm': articolo['lunghezza_mm'],
        'giacenza_mq': copertura['giacenza_mq'],
        'ordini': ordini
    }

def calcola_data(codice_articolo: str, quantita_mq, data_limite, partenza=None) -> dict:
    """
    Calcola quando finirebbe un LOTTO nuovo e di quanti giorni sarebbe in ritardo.
    Il LOTTO va in fondo al programma e non è mai più piccolo del lotto minimo. Non scrive niente.
    """
    if partenza is None:
        partenza = datetime.now(ZoneInfo("Europe/Rome"))
    scheda = manager.get_schede(codice_articolo)
    scenario = manager.get_scenario()
    tempi = manager.get_tempi_standard()
    calendario = manager.get_calendario()
    if scheda is None:
        raise ValueError(f"L'articolo {codice_articolo} non esiste")
    controlla_richiesta(quantita_mq, data_limite, partenza.date())
    programma = completa_programma(partenza)
    quantita = max(quantita_mq, calcola_lotto_minimo(scheda, scenario))
    scheda |= crea_ordine(codice_articolo, 'LOTTO', quantita, data_limite)
    lotto = scheda
    sequenza = inserisci_lotto(lotto, programma)
    indice = trova_posizione(None, sequenza) - 1
    data_prevista = calcola_fine(sequenza, indice, partenza, tempi, calendario, scenario)
    return {'data_prevista': data_prevista, 'ritardo': calcola_ritardo(data_prevista, data_limite)}

def crea_casella(record: str | None, tabella: str | None, colonna: str | None, valore_vecchio: str | None, valore_nuovo: str | None) -> dict:
    """Riceve record, tabella, colonna, valore vecchio e valore nuovo, e restituisce un dizionario con le chiavi della scheda."""
    return {
        'record': record,
        'tabella': tabella,
        'colonna': colonna,
        'valore_vecchio': None if valore_vecchio == None else str(valore_vecchio),
        'valore_nuovo': None if valore_nuovo == None else str(valore_nuovo)
    }

def caselle_giacenza(codice_articolo: str, giacenza_nuova: int) -> list:
    """Riceve un articolo e la nuova giacenza e restituisce una casella"""
    articolo = manager.get_articolo(codice_articolo)
    # se la giacenza nuova è uguale a quella attuale:
    if articolo['giacenza_mq'] == giacenza_nuova:
        return []
    return [crea_casella(codice_articolo, 
                        'magazzino', 
                        'giacenza_mq',
                        articolo['giacenza_mq'],
                        giacenza_nuova)]

def crea_codice(prefisso: str, numero: int) -> str:
    """Restituisce un codice come quelli della base dati: 'ORD' e 11 danno 'ORD-011'."""
    return f"{prefisso}-{numero:03d}"

def caselle_ordine_nuovo(ordine: dict, codice_ordine: str, codice_programma: str) -> list[dict]:
    """Restituisce le caselle delle due righe che nascono con un ordine nuovo: ordine e programma_produzione."""
    return [
        crea_casella(codice_ordine, 
                    'ordine', 
                    'codice_articolo', 
                    None, 
                    ordine['codice_articolo']),
        crea_casella(codice_ordine, 
                    'ordine', 
                    'richiedente', 
                    None, 
                    ordine['tipo_ordine']),
        crea_casella(codice_ordine, 
                    'ordine', 
                    'data_limite', 
                    None, 
                    ordine['data_limite']),
        crea_casella(codice_ordine, 
                    'ordine', 
                    'mq_richiesti', 
                    None, 
                    ordine['quantita_mq']),
        crea_casella(codice_programma, 
                    'programma_produzione', 
                    'codice_ordine', 
                    None, 
                    codice_ordine),
        crea_casella(codice_programma, 
                    'programma_produzione', 
                    'mq_da_produrre',  
                    None, 
                    ordine['quantita_mq']),
        crea_casella(codice_programma, 
                    'programma_produzione', 
                    'posizione_programma', 
                    None, 
                    ordine['posizione_programma'])
    ]

def caselle_ordine_modificato(ordine:dict, programma:list[dict]) -> list[dict]:
    """Restituisce le caselle delle quantità che cambiano in un ordine già a programma. La posizione non è compresa: se ne occupa il confronto tra le due sequenze."""
    caselle = []
    for riga in programma:
       if riga['codice_ordine'] == ordine['codice_ordine']:
            if riga['mq_richiesti'] != ordine['quantita_mq']:
                caselle.append(crea_casella(riga['codice_ordine'], 
                                            'ordine', 
                                            'mq_richiesti', 
                                            riga['mq_richiesti'], 
                                            ordine['quantita_mq']))
            if riga['quantita_mq'] != ordine['quantita_mq']:
                caselle.append(crea_casella(riga['codice_programma'], 
                                            'programma_produzione', 
                                            'mq_da_produrre', 
                                            riga['quantita_mq'], 
                                            ordine['quantita_mq']))
    return caselle

def caselle_posizioni(programma: list[dict], sequenza: list[dict])-> list[dict]:
    """Restituisce una casella per ogni ordine già a programma che nella sequenza nuova cambia posizione."""
    caselle = []
    for riga in programma:
        nuova = trova_posizione(riga['codice_ordine'], sequenza)
        if riga['posizione_programma'] != nuova:
            caselle.append(crea_casella(riga['codice_programma'], 
                                        'programma_produzione', 
                                        'posizione_programma', 
                                        riga['posizione_programma'], 
                                        nuova))
    return caselle

def prepara_caselle(calcolo: dict) -> list[dict]:
    """Restituisce tutte le caselle di una proposta, a partire dal risultato di calcola_produzione_articolo. Gestisce un solo ordine nuovo per volta. Non scrive niente."""
    numeri = manager.get_ultimi_numeri()
    programma = completa_programma()
    caselle = caselle_giacenza(calcolo['codice_articolo'], calcolo['giacenza_mq'])
    for ordine in calcolo['ordini']:
        if ordine['codice_ordine'] is None:
            caselle += caselle_ordine_nuovo(ordine, 
                                            crea_codice('ORD', 
                                                        numeri['ordine'] + 1),
                                            crea_codice('PRG', 
                                                        numeri['programma_produzione'] + 1)
                                            )
            if ordine['tipo_ordine'] == 'LOTTO':
                sequenza = inserisci_lotto(ordine, programma)
                caselle += caselle_posizioni(programma, sequenza)
        else:
            caselle += caselle_ordine_modificato(ordine, programma)
    return caselle

def scrivi_proposta(codice_articolo: str, quantita_mq: int, data_limite: date):
    """Calcola come coprire una richiesta di materiale e la registra come proposta in attesa. Ritorna un dizionario con le chiavi "codice_proposta", "causa", "data_modifica", "azione", "modifica_database". Non cambia i dati di produzione."""
    calcolo = calcola_produzione_articolo(codice_articolo, quantita_mq, data_limite)
    caselle = prepara_caselle(calcolo)
    proposta = manager.insert_proposta('richiesta_materiale', 
                                       calcolo['azione'], 
                                       caselle)
    proposta['azione'] = calcolo['azione']
    proposta['modifica_database'] = caselle
    return proposta

def visualizza_proposta(partenza = None) -> dict:
    proposta = manager.get_proposta_in_attesa()
    if proposta is None:
        raise ValueError("Nessuna proposta in attesa")
    manager.set_proposta_visualizzata(proposta['codice_proposta'])
    programma = manager.get_programma_proposto(proposta['modifica_database'])
    proposta['visualizzazione'] = True
    proposta['programma'] = completa_programma(partenza, programma)
    return proposta