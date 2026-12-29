"""Prova i tool passando dal server MCP vero, come fa l'harness. Serve la base dati accesa."""
import asyncio
import json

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
