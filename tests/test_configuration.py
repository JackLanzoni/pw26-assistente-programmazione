import json

import pytest

from assistant.harness.configuration import CONFIG_PATH, ConfigurationError, load_configuration


def test_file_del_repository():
    configuration = load_configuration()
    assert configuration.backend == "ollama"
    assert configuration.is_tool_enabled("calcola_riempimento")
    assert not configuration.is_tool_enabled("tool_inesistente")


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
