"""Prova i tool passando dal server MCP vero, come fa l'harness. Serve la base dati accesa."""
import asyncio
import json
from datetime import date, timedelta, datetime
import pytest

from assistant.harness.client import McpClient, ToolExecutionError


def chiama(nome, parametri):
    """Avvia il server, chiama un tool e ne restituisce il risultato come dizionario."""
    async def giro():
        async with McpClient(20) as client:
            try:
                return await client.call_tool(nome, parametri), None
            except ToolExecutionError as error:
                return None, error          # l'errore esce dal blocco come valore, altrimenti arriva in un ExceptionGroup
    risultato, errore = asyncio.run(giro())
    if errore:
        raise errore
    return json.loads(risultato)


def test_catalogo():
    async def giro():
        async with McpClient(20) as client:
            return await client.get_tools_list()
    parametri = {tool.name: tool.input_schema["properties"] for tool in asyncio.run(giro())}
    assert parametri["cerca_articoli_per_nome"]["testo"]["type"] == "string"
    assert parametri["leggi_articolo"]["codice_articolo"]["type"] == "string"


def test_cerca_articoli_per_nome():
    articoli = chiama("cerca_articoli_per_nome", {"testo": "marmo"})["articoli"]
    assert [articolo["nome_colore"] for articolo in articoli] == ["Bianco", "Blu"]


def test_leggi_articolo():
    articolo = chiama("leggi_articolo", {"codice_articolo": "ART-004"})
    assert articolo["giacenza_mq"] == 200
    assert len(articolo["ordini"]) == 2


def test_leggi_articolo_inesistente():
    with pytest.raises(ToolExecutionError, match="ART-999 non esiste"):
        chiama("leggi_articolo", {"codice_articolo": "ART-999"})


def test_leggi_programma():
    programma = chiama("leggi_programma", {})["programma"]
    assert len(programma) == 10
    assert programma[0]["quantita_mq"] == 1440


def test_calcola_riempimento():
    assert chiama("calcola_riempimento", {})["riempimento_raggiunto"] is True

def test_calcola_produzione_articolo():
    domani = str(date.today() + timedelta(days=1))
    risultato = chiama("calcola_produzione_articolo",
                       {"codice_articolo": "ART-004", "quantita_mq": 1000, "data_limite": domani})
    assert [(ordine["tipo_ordine"], ordine["quantita_mq"], ordine["data_limite"]) for ordine in risultato["ordini"]] == [
        ("LOTTO", 1000, domani), ("ROTAZIONE", 1400, None)]
    assert "va programmato un LOTTO di 1000 mq" in risultato["azione"]


@pytest.mark.parametrize("data_limite, messaggio", [
    ("20/01/2027", "data_limite"),
    ("2026-01-20", "La data limite è passata"),
])
def test_calcola_produzione_articolo_data_errata(data_limite, messaggio):
    with pytest.raises(ToolExecutionError, match=messaggio):
        chiama("calcola_produzione_articolo",
               {"codice_articolo": "ART-002", "quantita_mq": 500, "data_limite": data_limite})


def test_calcola_data():
    domani = str(date.today() + timedelta(days=1))
    risultato = chiama("calcola_data", {"codice_articolo": "ART-004", "quantita_mq": 1000, "data_limite": domani})
    assert set(risultato) == {"data_prevista", "ritardo"}
    data_prevista = datetime.strptime(risultato["data_prevista"], "%Y-%m-%d %H:%M")      # il formato della scheda
    assert risultato["ritardo"] == (data_prevista.date() - date.today()).days - 1


@pytest.mark.parametrize("parametri, messaggio", [
    ({"codice_articolo": "ART-999"}, "ART-999 non esiste"),
    ({"data_limite": "2026-01-20"}, "La data limite è passata: 2026-01-20"),
    ({"data_limite": "20/01/2027"}, "data_limite"),
])
def test_calcola_data_parametri_errati(parametri, messaggio):
    validi = {"codice_articolo": "ART-004", "quantita_mq": 1000, "data_limite": str(date.today() + timedelta(days=1))}
    with pytest.raises(ToolExecutionError, match=messaggio):
        chiama("calcola_data", validi | parametri)

# Solo casi che non scrivono: il server è un altro processo e qui non si può annullare. Il resto è in test_proposta.py

@pytest.mark.parametrize("parametri, messaggio", [
    ({"codice_articolo": "ART-999"}, "ART-999 non esiste"),
    ({"data_limite": "2026-01-20"}, "La data limite è passata"),
    ({"quantita_mq": 0}, "quantità"),
])
def test_scrivi_proposta_parametri_errati(parametri, messaggio):
    validi = {"codice_articolo": "ART-004", "quantita_mq": 1000, "data_limite": str(date.today() + timedelta(days=1))}
    with pytest.raises(ToolExecutionError, match=messaggio):
        chiama("scrivi_proposta", validi | parametri)