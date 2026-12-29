import asyncio
import json

import pytest

from assistant.harness.configuration import CONFIG_PATH, ConfigurationError, load_configuration
from assistant.mcp_server.tool import server


def test_file_del_repository():
    configuration = load_configuration()
    assert configuration.backend == "ollama"
    assert configuration.is_tool_enabled("calcola_riempimento")


def test_file_mancante(tmp_path):
    with pytest.raises(ConfigurationError, match="non trovato"):
        load_configuration(tmp_path / "config.json")


@pytest.mark.parametrize("voce, valore", [
    ("backend", "altro"),
    ("base_url", ""),
    ("model", None),
    ("max_iterations", 0),
    ("max_iterations", True),
    ("timeout_seconds", "120"),
    ("tools", {"leggi_programma": "no"}),
    ("max_iteration", 8),
])
def test_valore_non_valido(tmp_path, voce, valore):
    valori = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    valori[voce] = valore
    file = tmp_path / "config.json"
    file.write_text(json.dumps(valori), encoding="utf-8")
    with pytest.raises(ConfigurationError, match=voce):
        load_configuration(file)


def test_tool_uguali_a_quelli_del_server():
    offerti = [tool.name for tool in asyncio.run(server.list_tools())]
    load_configuration().check_tools(offerti)


@pytest.mark.parametrize("offerti, nome", [
    (["leggi_programma", "tool_inventato"], "tool_inventato"),      # manca in configurazione
    (["leggi_programma"], "calcola_riempimento"),                   # il server non lo offre
])
def test_tool_diversi_da_quelli_del_server(offerti, nome):
    with pytest.raises(ConfigurationError, match=nome):
        load_configuration().check_tools(offerti)
