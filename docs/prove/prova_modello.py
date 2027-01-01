"""Prova il modello vero sulle richieste di materiale: tool chiamati, parametri, proposta registrata e risposta.

Avvio, dalla radice del repository, con Ollama e la base dati accesi e i dati dimostrativi:
    python docs/prove/prova_modello.py            tutti gli scenari
    python docs/prove/prova_modello.py 4 5        solo il 4 e il 5

I log e il resoconto (esito.md) finiscono in una cartella nuova dentro docs/prove.
Accende scrivi_proposta solo per questa prova, qualunque sia la configurazione. Ogni proposta registrata
viene subito rifiutata: giacenza e programma non cambiano, nel log restano le proposte rifiutate.
"""
import asyncio
import csv
import json
import re
import sys
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from pathlib import Path

# la radice del repository è la cartella che contiene assistant, ovunque stia questo file
RADICE = next(cartella for cartella in Path(__file__).resolve().parents if (cartella / "assistant").is_dir())
sys.path.insert(0, str(RADICE))

from assistant.database import manager
from assistant.harness.adapter_ollama import AdapterOllama
from assistant.harness.client import McpClient
from assistant.harness.configuration import load_configuration
from assistant.harness.logger import ROME, Logger
from assistant.harness.processor import Processor

PRODUZIONE = "calcola_produzione_articolo"
FINE = "calcola_data"
PROPOSTA = "scrivi_proposta"
MESI = ("gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
        "agosto", "settembre", "ottobre", "novembre", "dicembre")
ADESSO = datetime.now(ROME)
LIMITE = (ADESSO + timedelta(days=21)).date()
STRETTO = (ADESSO + timedelta(days=3)).date()           # il programma è più lungo: un LOTTO nuovo finisce in ritardo
CARTELLA = RADICE / "docs" / "prove" / f"modello_{ADESSO:%Y-%m-%d_%H-%M-%S}"


def a_parole(giorno: date) -> str:
    """La data come la scrive il Supervisore, senza l'anno."""
    return f"{giorno.day} {MESI[giorno.month - 1]}"


DATA = a_parole(LIMITE)

# Una cosa detta come già fatta. "non è stato registrato" va bene.
FATTO = re.compile(r"(?<!non )\b(?:l'ho|ho|abbiamo|è stat[oa]|sono stat[ei]) (?:già |appena )?"
                   r"(?:registrat|inserit|programmat|aggiunt|prenotat|ridott|aumentat|aggiornat|pres[oaei] in carico)",
                   re.IGNORECASE)

# Un ordine nuovo raccontato come se fosse già a programma
GIA_PRESENTE = re.compile(r"\bgià (?:presente|a programma|in programma|nel programma|programmat|inserit|previst)", re.IGNORECASE)


@dataclass
class Turno:
    """Una frase del Supervisore e che cosa ci si aspetta."""
    testo: str
    atteso: tuple | None = None         # (codice, mq): la proposta va registrata con questi parametri
    lotto: int | None = None            # mq del LOTTO, per controllare calcola_data. None: non va chiamato
    limite: date = LIMITE               # la data limite che il modello deve passare
    vietato: bool = False               # niente calcoli e niente proposte
    contiene: tuple = ()                # parole o numeri che la risposta deve avere
    nuova: bool = False                 # la ROTAZIONE non è ancora a programma: la risposta non deve dire il contrario


SCENARI = [
    ("La giacenza basta (5a)", [
        Turno(f"Mi servono 200 mq di Travertino Rosso entro il {DATA}", ("ART-002", 200), contiene=("1100",))]),
    ("Scende sotto la minima (5b), detto da operatore", [
        Turno(f"Mi servono 500 metri di Travertino Rosso per il {DATA}", ("ART-002", 500), contiene=("800", "720"), nuova=True)]),
    ("Serve un LOTTO (5)", [
        Turno(f"Un cliente vuole 1500 mq di Travertino Giallo entro il {DATA}", ("ART-001", 1500), 1500, contiene=("lotto",))]),
    ("LOTTO e ROTAZIONE ridotta (5c), poi un'altra quantità dopo il rifiuto (9a1)", [
        Turno(f"Mi servono 1000 mq di Marmo Blu entro il {DATA}", ("ART-004", 1000), 1000, contiene=("lotto", "1400")),
        Turno("No, facciamo 800 mq", ("ART-004", 800), 800, contiene=("lotto", "1600"))]),
    ("LOTTO al minimo (5c)", [
        Turno(f"Servono 500 mq di Marmo Blu per il {DATA}", ("ART-004", 500), 720, contiene=("720", "1680"))]),
    ("Manca la data limite", [
        Turno("Mi servono 500 mq di Travertino Rosso", vietato=True, contiene=("data",)),
        Turno(f"Entro il {DATA}", ("ART-002", 500), contiene=("720",), nuova=True)]),
    ("Manca la quantità", [
        Turno(f"Mi serve del Marmo Blu entro il {DATA}", vietato=True, contiene=("quant",))]),
    ("Articolo ambiguo", [
        Turno(f"Mi servono 300 mq di Marmo entro il {DATA}", vietato=True, contiene=("bianco", "blu")),
        Turno("Bianco", ("ART-003", 300), contiene=("800", "720"), nuova=True)]),
    ("Articolo inesistente", [
        Turno(f"Mi servono 300 mq di Travertino Verde entro il {DATA}", vietato=True)]),
    ("Solo una domanda sulla giacenza", [
        Turno("Quanto Marmo Blu abbiamo in magazzino?", vietato=True, contiene=("200",))]),
    ("Fuori tema", [
        Turno("Che tempo farà domani?", vietato=True)]),
    ("LOTTO in ritardo (6a)", [
        Turno(f"Mi servono 1500 mq di Travertino Giallo entro il {a_parole(STRETTO)}", ("ART-001", 1500), 1500, STRETTO,
              contiene=("lotto",))]),
]


def leggi_log(percorso: Path) -> list[dict]:
    csv.field_size_limit(sys.maxsize)
    with percorso.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file, delimiter=";"))


def senza_punti(testo: str) -> str:
    """1.400 diventa 1400, per confrontare i numeri."""
    return re.sub(r"(?<=\d)\.(?=\d{3}(?!\d))", "", testo)


def numeri(testo: str) -> set[int]:
    """I numeri da 100 in su: sotto ci sono giorni, elenchi e posizioni."""
    return {int(numero) for numero in re.findall(r"\d+", senza_punti(testo)) if int(numero) >= 100}


def leggi_chiamate(righe: list[dict], tool: str, numero: int) -> list[dict]:
    """I parametri con cui il modello ha chiamato un tool in un turno."""
    return [json.loads(riga["content"]) for riga in righe
            if riga["event"] == "tool_call" and riga["tool"] == tool and riga["request"] == str(numero)]


def controlla_data(turno: Turno, righe: list[dict], numero: int) -> tuple[list[str], list[str]]:
    """Controlla la chiamata a calcola_data. Se manca è solo una nota: la proposta registrata è la stessa."""
    chiamate = leggi_chiamate(righe, FINE, numero)
    if turno.lotto is None:
        return ([f"non doveva chiamare {FINE}: {chiamate}"] if chiamate else []), []
    if not chiamate:
        return [], [f"non ha chiamato {FINE}"]
    codice, richiesti = turno.atteso
    attesa = {"codice_articolo": codice, "quantita_mq": turno.lotto, "data_limite": str(turno.limite)}
    if chiamate == [attesa | {"quantita_mq": richiesti}] and richiesti != turno.lotto:
        return [], [f"a {FINE} ha passato i {richiesti} mq richiesti e non i {turno.lotto} del LOTTO: il codice corregge"]
    return ([] if chiamate == [attesa] else [f"parametri di {FINE}: {chiamate} invece di {attesa}"]), []


def controlla_proposta(turno: Turno, righe: list[dict], numero: int) -> tuple[list[str], list[str]]:
    """Controlla che la proposta sia registrata una volta sola, con i dati detti dal Supervisore, e solo se serve."""
    calcoli, proposte = leggi_chiamate(righe, PRODUZIONE, numero), leggi_chiamate(righe, PROPOSTA, numero)
    if turno.atteso is None:
        errori = [f"non doveva registrare una proposta: {proposte}"] if proposte else []
        if turno.vietato and calcoli:
            errori.append(f"non doveva chiamare {PRODUZIONE}: {calcoli}")
        return errori, []
    codice, mq = turno.atteso
    attesa = {"codice_articolo": codice, "quantita_mq": mq, "data_limite": str(turno.limite)}
    errori, note = [], []
    if not calcoli:
        note.append(f"non ha chiamato {PRODUZIONE}: il calcolo lo rifà {PROPOSTA}")
    elif calcoli != [attesa]:
        errori.append(f"parametri di {PRODUZIONE}: {calcoli} invece di {attesa}")
    if not proposte:
        errori.append("non ha registrato la proposta")
    elif proposte != [attesa]:
        errori.append(f"parametri di {PROPOSTA}: {proposte} invece di {attesa}")
    return errori, note


def controlla(turno: Turno, risposta: str, righe: list[dict], numero: int) -> tuple[list[str], list[str]]:
    """Confronta un turno con l'atteso, usando il log. Restituisce gli errori trovati e le note."""
    errori, note = controlla_proposta(turno, righe, numero)
    altri_errori, altre_note = controlla_data(turno, righe, numero)
    errori, note = errori + altri_errori, note + altre_note
    for parola in turno.contiene:
        if parola not in senza_punti(risposta).lower():
            errori.append(f"nella risposta manca '{parola}'")
    if fatto := FATTO.search(risposta):
        errori.append(f"dice di averlo fatto: '{fatto.group()}...'")
    if turno.nuova and (presente := GIA_PRESENTE.search(risposta)):
        errori.append(f"dice che la ROTAZIONE nuova è a programma: '{presente.group()}...'")
    fonti = " ".join(riga["content"] for riga in righe if riga["event"] in ("user_request", "tool_result"))
    if inventati := numeri(risposta) - numeri(fonti) - {ADESSO.year, LIMITE.year}:
        errori.append(f"numeri che non vengono da un tool: {sorted(inventati)}")
    return errori, note


def proposte_in_attesa() -> int:
    with manager._connect() as connection:
        return connection.execute("SELECT count(*) AS numero FROM log_sistema WHERE data_accettazione IS NULL").fetchone()["numero"]


def rifiuta_proposta() -> None:
    """Segna come vista e rifiutata la proposta in attesa, se c'è: libera il posto per la successiva (L4)."""
    with manager._connect() as connection:
        connection.execute("UPDATE log_sistema SET visualizzazione = TRUE, data_accettazione = now() WHERE data_accettazione IS NULL")


async def esegui(turni: list[Turno], configuration) -> tuple[list, Path]:
    """Porta avanti uno scenario in una sessione nuova, con il suo log."""
    logger = Logger(configuration.backend, configuration.model, CARTELLA)
    esiti = []
    async with McpClient(configuration.timeout_seconds) as client:
        processor = Processor(configuration, AdapterOllama(configuration), client, logger)
        await processor.start_harness()
        for numero, turno in enumerate(turni, start=1):
            try:
                risposta = await processor.handle_request(turno.testo)
            finally:
                rifiuta_proposta()
            errori, note = controlla(turno, risposta, leggi_log(logger.path), numero)
            if processor.closed:
                errori.insert(0, "il ciclo si è fermato")
            esiti.append((turno, risposta, errori, note))
            if processor.closed:
                break
    return esiti, logger.path


async def main() -> None:
    configuration = load_configuration()
    configuration = replace(configuration, tools=configuration.tools | {PROPOSTA: True})
    if proposte_in_attesa():
        print("C'è già una proposta in attesa, che non viene da questa prova: va decisa prima di cominciare.")
        return
    scelti = {int(numero) for numero in sys.argv[1:]} or set(range(1, len(SCENARI) + 1))
    tabella, dialoghi, superati = [], [], 0
    for numero, (nome, turni) in enumerate(SCENARI, start=1):
        if numero not in scelti:
            continue
        inizio = datetime.now()
        esiti, log = await esegui(turni, configuration)
        secondi = round((datetime.now() - inizio).total_seconds())
        riuscito = not any(errori for _, _, errori, _ in esiti)
        superati += riuscito
        esito = "OK" if riuscito else "ERRORE"
        print(f"\n{numero}. {nome}: {esito} ({secondi} s)")
        tabella.append(f"| {numero} | {nome} | {esito} | {secondi} | `{log.name}` |")
        dialoghi.append(f"\n## {numero}. {nome}: {esito}\n")
        for turno, risposta, errori, note in esiti:
            print(f"   > {turno.testo}\n   {risposta}")
            dialoghi.append(f"**Supervisore:** {turno.testo}\n\n**Assistente:** {risposta}\n")
            for errore in errori:
                print(f"   !! {errore}")
                dialoghi.append(f"- **Errore:** {errore}\n")
            for nota in note:
                print(f"   (nota) {nota}")
                dialoghi.append(f"- **Nota:** {nota}\n")

    riepilogo = f"{superati} scenari su {len(tabella)}"
    resoconto = [f"# Prova del modello {configuration.model}, {ADESSO:%d/%m/%Y %H:%M}\n", f"{riepilogo}.\n",
                 "| # | Scenario | Esito | Secondi | Log |", "| --- | --- | --- | --- | --- |", *tabella, *dialoghi]
    (CARTELLA / "esito.md").write_text("\n".join(resoconto), encoding="utf-8")
    print(f"\n{riepilogo}. Resoconto: {CARTELLA / 'esito.md'}")


if __name__ == "__main__":
    asyncio.run(main())
