"""Contiene le impostazioni dell'applicazione.

Non conosce: MCP, il database, il modello
"""
import json
from dataclasses import dataclass, fields
from pathlib import Path

CONFIG_PATH = Path(__file__).parents[2] / "data" / "config.json"
BACKENDS = ("ollama",)


class ConfigurationError(Exception):
    """Il file di configurazione manca o contiene un valore non valido."""


@dataclass(frozen=True)
class Configuration:
    """Le impostazioni lette dal file. Non si modificano durante l'esecuzione."""
    backend: str
    base_url: str
    model: str
    max_iterations: int
    timeout_seconds: int
    tools: dict[str, bool]


    def is_tool_enabled(self, name: str) -> bool:
        """Dice se il tool è acceso. Il nome deve esistere: lo garantisce check_tools."""
        return self.tools[name]


    def check_tools(self, offered: list[str]) -> None:
        """Controlla che la configurazione elenchi gli stessi tool offerti dal server."""
        missing = set(offered) - self.tools.keys()
        unknown = self.tools.keys() - set(offered)
        if missing:
            raise ConfigurationError(f"Tool del server assenti dalla configurazione: {', '.join(sorted(missing))}")
        if unknown:
            raise ConfigurationError(f"Tool in configurazione che il server non offre: {', '.join(sorted(unknown))}")


def load_configuration(path: Path = CONFIG_PATH) -> Configuration:
    """Legge e controlla la configurazione. Al primo errore si ferma."""
    try:
        values = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ConfigurationError(f"File di configurazione non trovato: {path}") from None
    except json.JSONDecodeError as error:
        raise ConfigurationError(f"Il file di configurazione non è un JSON valido: {error}") from error
    _check(values)
    return Configuration(**values)


def _check(values: dict) -> None:
    if not isinstance(values, dict):
        raise ConfigurationError("La configurazione deve essere un oggetto JSON")

    expected = {field.name for field in fields(Configuration)}
    missing = expected - values.keys()
    unknown = values.keys() - expected
    if missing:
        raise ConfigurationError(f"Voci mancanti nella configurazione: {', '.join(sorted(missing))}")
    if unknown:
        raise ConfigurationError(f"Voci sconosciute nella configurazione: {', '.join(sorted(unknown))}")

    if values["backend"] not in BACKENDS:
        raise ConfigurationError(f"backend deve essere uno tra: {', '.join(BACKENDS)}")
    for name in ("base_url", "model"):
        if not isinstance(values[name], str) or not values[name].strip():
            raise ConfigurationError(f"{name} deve essere un testo non vuoto")
    for name in ("max_iterations", "timeout_seconds"):
        # type() e non isinstance(): per Python True è anche un int
        if type(values[name]) is not int or values[name] < 1:
            raise ConfigurationError(f"{name} deve essere un numero intero maggiore di zero")
    tools = values["tools"]
    if not isinstance(tools, dict) or not all(type(enabled) is bool for enabled in tools.values()):
        raise ConfigurationError("tools deve associare a ogni tool true oppure false")
