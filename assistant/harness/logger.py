"""Traccia le operazioni richieste ed effettuate per conto del modello.

Non conosce: l'applicazione, il modello, il database, il server MCP
"""
import csv
import json
from dataclasses import asdict, is_dataclass
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

LOG_FOLDER = Path(__file__).parents[2] / "data" / "logs"
ROME = ZoneInfo("Europe/Rome")
COLUMNS = ("timestamp", "request", "iteration", "event", "tool", "content", "input_tokens", "output_tokens")


class Logger:
    """Scrive un file CSV per ogni esecuzione del programma, una riga per evento."""

    def __init__(self, backend: str, model: str, folder: Path = LOG_FOLDER):
        folder.mkdir(parents=True, exist_ok=True)
        self.path = folder / f"{datetime.now(ROME):%Y-%m-%d_%H-%M-%S-%f}.csv"
        self._request = 0        # numero della richiesta dell'utente
        self._iteration = 0      # chiamate al modello per quella richiesta
        self._input_tokens = 0
        self._output_tokens = 0
        # utf-8-sig e punto e virgola: così Excel in italiano apre il file con le colonne giuste
        with self.path.open("w", newline="", encoding="utf-8-sig") as file:
            csv.writer(file, delimiter=";").writerow(COLUMNS)
        self._write("session_start", {"backend": backend, "model": model})

    def write_request(self, text: str) -> None:
        """Richiesta dell'utente: qui comincia il ciclo."""
        self._request += 1
        self._iteration = 0
        self._input_tokens = 0
        self._output_tokens = 0
        self._write("user_request", text)

    def write_model_request(self, messages: list, tool_names: list[str]) -> None:
        """Ciò che l'harness manda al modello. Ogni chiamata al modello è un'iterazione."""
        self._iteration += 1
        self._write("model_request", {"messages": messages, "tools": tool_names})

    def write_agent_action(self, response, input_tokens: int, output_tokens: int) -> None:
        """Ciò che il modello ha risposto, con i token usati."""
        self._input_tokens += input_tokens
        self._output_tokens += output_tokens
        self._write("model_response", response, input_tokens=input_tokens, output_tokens=output_tokens)

    def write_tool_call(self, tool: str, arguments: dict | str) -> None:
        """Un tool chiesto dal modello, con i parametri."""
        self._write("tool_call", arguments, tool=tool)

    def write_tool_result(self, tool: str, result) -> None:
        self._write("tool_result", result, tool=tool)

    def write_tool_error(self, tool: str, message: str) -> None:
        """Tool non disponibile, fallito o chiamato con parametri errati."""
        self._write("tool_error", message, tool=tool)

    def write_harness_error(self, message: str) -> None:
        """Errore che non dipende da un tool: tempo scaduto, modello non raggiungibile."""
        self._write("harness_error", message)

    def write_end_request(self, reason: str) -> None:
        """Fine del ciclo: motivo dell'arresto, iterazioni e token totali della richiesta."""
        self._write("request_end", {"reason": reason, "iterations": self._iteration},
                    input_tokens=self._input_tokens, output_tokens=self._output_tokens)

    def write_waiting_proposal(self, proposal: str) -> None:
        """Scrive che una proposta è in attesa del giudizio del Supervisore"""
        self._write("waiting_proposal", {'proposal': proposal})

    def write_decision_accepted(self, proposal: str) -> None:
        """Scrive che una proposta in attesa è stata accettata"""
        self._write("proposal_accepted", {'proposal': proposal})

    def write_decision_rejected(self, proposal: str) -> None:
        """Scrive che una proposta in attesa è stata respinta"""
        self._write("proposal_rejected", {'proposal': proposal})

    def write_database_adjustment(self, proposal: str) -> None:
        """Scrive la modifica del database di una proposta accettata"""
        self._write("database_adjusted", {'proposal': proposal})

    def write_database_error(self, motivation: str, proposal: str) -> None:
        """Scrive l'errore nella modifica del database di una proposta accettata"""
        self._write("database_adjusted_error", {'motivation': motivation, 'proposal': proposal})

    def _write(self, event: str, content, tool: str = "", input_tokens="", output_tokens="") -> None:
        if not isinstance(content, str):
            content = json.dumps(content, ensure_ascii=False, default=_to_dict)
        row = (datetime.now(ROME).isoformat(timespec="milliseconds"), self._request, self._iteration,
               event, tool, content, input_tokens, output_tokens)
        # il file si apre e si chiude a ogni riga: se il programma si interrompe, il log resta
        with self.path.open("a", newline="", encoding="utf-8") as file:
            csv.writer(file, delimiter=";").writerow(row)


def _to_dict(value):
    """Dice a json come scrivere le strutture dell'harness, che sono dataclass."""
    if is_dataclass(value):
        return asdict(value)
    return str(value)
