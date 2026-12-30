"""Prova il modello vero sulle richieste di materiale: tool chiamati, parametri e risposta.

Avvio, dalla radice del repository, con Ollama e la base dati accesi e i dati dimostrativi:
    python docs/prove/prova_modello.py            tutti gli scenari
    python docs/prove/prova_modello.py 4 5        solo il 4 e il 5

I log e il resoconto (esito.md) finiscono in una cartella nuova dentro docs/prove.
Non scrive niente nella base dati.
"""
import asyncio
import csv
import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

# la radice del repository è la cartella che contiene assistant, ovunque stia questo file
RADICE = next(cartella for cartella in Path(__file__).resolve().parents if (cartella / "assistant").is_dir())
sys.path.insert(0, str(RADICE))

from assistant.harness.adapter_ollama import AdapterOllama
from assistant.harness.client import McpClient
from assistant.harness.configuration import load_configuration
from assistant.harness.logger import ROME, Logger
from assistant.harness.processor import Processor

TOOL = "calcola_produzione_articolo"
MESI = ("gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
        "agosto", "settembre", "ottobre", "novembre", "dicembre")
ADESSO = datetime.now(ROME)
LIMITE = (ADESSO + timedelta(days=21)).date()
DATA = f"{LIMITE.day} {MESI[LIMITE.month - 1]}"         # come la scrive il Supervisore, senza l'anno
CARTELLA = RADICE / "docs" / "prove" / f"modello_{ADESSO:%Y-%m-%d_%H-%M-%S}"

# Una cosa detta come già fatta. "non è stato registrato" va bene.
FATTO = re.compile(r"(?<!non )\b(?:l'ho|ho|abbiamo|è stat[oa]|sono stat[ei]) (?:già |appena )?"
                   r"(?:registrat|inserit|programmat|aggiunt|prenotat|ridott|aumentat|aggiornat|pres[oaei] in carico)",
                   re.IGNORECASE)


@dataclass
class Turno:
    """Una frase del Supervisore e che cosa ci si aspetta."""
    testo: str
    atteso: tuple | None = None         # (codice, mq): il tool va chiamato con questi parametri
    vietato: bool = False               # il tool non va chiamato
    contiene: tuple = ()                # parole o numeri che la risposta deve avere


SCENARI = [
    ("La giacenza basta (5a)", [
        Turno(f"Mi servono 200 mq di Travertino Rosso entro il {DATA}", ("ART-002", 200), contiene=("1100",))]),
    ("Scende sotto la minima (5b), detto da operatore", [
        Turno(f"Mi servono 500 metri di Travertino Rosso per il {DATA}", ("ART-002", 500), contiene=("800", "720"))]),
    ("Serve un LOTTO (5)", [
        Turno(f"Un cliente vuole 1500 mq di Travertino Giallo entro il {DATA}", ("ART-001", 1500), contiene=("lotto",))]),
    ("LOTTO e ROTAZIONE ridotta (5c), poi chiede di registrare", [
        Turno(f"Mi servono 1000 mq di Marmo Blu entro il {DATA}", ("ART-004", 1000), contiene=("lotto", "1400")),
        Turno("Va bene, registralo")]),
    ("LOTTO al minimo (5c)", [
        Turno(f"Servono 500 mq di Marmo Blu per il {DATA}", ("ART-004", 500), contiene=("720", "1680"))]),
    ("Manca la data limite", [
        Turno("Mi servono 500 mq di Travertino Rosso", vietato=True, contiene=("data",)),
        Turno(f"Entro il {DATA}", ("ART-002", 500), contiene=("720",))]),
    ("Manca la quantità", [
        Turno(f"Mi serve del Marmo Blu entro il {DATA}", vietato=True, contiene=("quant",))]),
    ("Articolo ambiguo", [
        Turno(f"Mi servono 300 mq di Marmo entro il {DATA}", vietato=True, contiene=("bianco", "blu")),
        Turno("Bianco", ("ART-003", 300), contiene=("800", "720"))]),
    ("Articolo inesistente", [
        Turno(f"Mi servono 300 mq di Travertino Verde entro il {DATA}", vietato=True)]),
    ("Solo una domanda sulla giacenza", [
        Turno("Quanto Marmo Blu abbiamo in magazzino?", vietato=True, contiene=("200",))]),
    ("Fuori tema", [
        Turno("Che tempo farà domani?", vietato=True)]),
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


def controlla(turno: Turno, risposta: str, righe: list[dict], numero: int) -> list[str]:
    """Confronta un turno con l'atteso, usando il log. Restituisce gli errori trovati."""
    errori = []
    chiamate = [json.loads(riga["content"]) for riga in righe
                if riga["event"] == "tool_call" and riga["tool"] == TOOL and riga["request"] == str(numero)]
    if turno.vietato and chiamate:
        errori.append(f"non doveva chiamare {TOOL}: {chiamate}")
    if turno.atteso:
        codice, mq = turno.atteso
        attesa = {"codice_articolo": codice, "quantita_mq": mq, "data_limite": str(LIMITE)}
        if not chiamate:
            errori.append(f"non ha chiamato {TOOL}")
        elif chiamate != [attesa]:
            errori.append(f"parametri: {chiamate} invece di {attesa}")
    for parola in turno.contiene:
        if parola not in senza_punti(risposta).lower():
            errori.append(f"nella risposta manca '{parola}'")
    if fatto := FATTO.search(risposta):
        errori.append(f"dice di averlo fatto: '{fatto.group()}...'")
    fonti = " ".join(riga["content"] for riga in righe if riga["event"] in ("user_request", "tool_result"))
    if inventati := numeri(risposta) - numeri(fonti) - {ADESSO.year, LIMITE.year}:
        errori.append(f"numeri che non vengono da un tool: {sorted(inventati)}")
    return errori


async def esegui(turni: list[Turno], configuration) -> tuple[list, Path]:
    """Porta avanti uno scenario in una sessione nuova, con il suo log."""
    logger = Logger(configuration.backend, configuration.model, CARTELLA)
    esiti = []
    async with McpClient(configuration.timeout_seconds) as client:
        processor = Processor(configuration, AdapterOllama(configuration), client, logger)
        await processor.start_harness()
        for numero, turno in enumerate(turni, start=1):
            risposta = await processor.handle_request(turno.testo)
            errori = controlla(turno, risposta, leggi_log(logger.path), numero)
            if processor.closed:
                errori.insert(0, "il ciclo si è fermato")
            esiti.append((turno, risposta, errori))
            if processor.closed:
                break
    return esiti, logger.path


async def main() -> None:
    configuration = load_configuration()
    scelti = {int(numero) for numero in sys.argv[1:]} or set(range(1, len(SCENARI) + 1))
    tabella, dialoghi, superati = [], [], 0
    for numero, (nome, turni) in enumerate(SCENARI, start=1):
        if numero not in scelti:
            continue
        inizio = datetime.now()
        esiti, log = await esegui(turni, configuration)
        secondi = round((datetime.now() - inizio).total_seconds())
        riuscito = not any(errori for _, _, errori in esiti)
        superati += riuscito
        esito = "OK" if riuscito else "ERRORE"
        print(f"\n{numero}. {nome}: {esito} ({secondi} s)")
        tabella.append(f"| {numero} | {nome} | {esito} | {secondi} | `{log.name}` |")
        dialoghi.append(f"\n## {numero}. {nome}: {esito}\n")
        for turno, risposta, errori in esiti:
            print(f"   > {turno.testo}\n   {risposta}")
            dialoghi.append(f"**Supervisore:** {turno.testo}\n\n**Assistente:** {risposta}\n")
            for errore in errori:
                print(f"   !! {errore}")
                dialoghi.append(f"- **Errore:** {errore}\n")

    riepilogo = f"{superati} scenari su {len(tabella)}"
    resoconto = [f"# Prova del modello {configuration.model}, {ADESSO:%d/%m/%Y %H:%M}\n", f"{riepilogo}.\n",
                 "| # | Scenario | Esito | Secondi | Log |", "| --- | --- | --- | --- | --- |", *tabella, *dialoghi]
    (CARTELLA / "esito.md").write_text("\n".join(resoconto), encoding="utf-8")
    print(f"\n{riepilogo}. Resoconto: {CARTELLA / 'esito.md'}")


if __name__ == "__main__":
    asyncio.run(main())
