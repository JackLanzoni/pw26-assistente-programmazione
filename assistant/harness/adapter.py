"""Rappresenta l'adattatore tra l'harness e il modello.

Definisce le strutture che l'harness scambia con qualunque modello.
Non conosce: l'applicazione, MCP, il database
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field


class ModelError(Exception):
    """Il modello non è raggiungibile o ha risposto con un errore."""


class ModelTimeoutError(ModelError):
    """Il modello non ha risposto entro il tempo massimo."""


@dataclass
class ToolDefinition:
    """Un tool del catalogo, come lo si presenta al modello."""
    name: str
    description: str
    input_schema: dict


@dataclass
class ToolCall:
    """Un tool chiesto dal modello."""
    id: str
    name: str
    raw_arguments: str          # il testo scritto dal modello
    arguments: dict | None      # None se quel testo non è un oggetto JSON (F-10)


@dataclass
class Message:
    """Un messaggio della conversazione. role: system, user, assistant oppure tool."""
    role: str
    text: str
    tool_calls: list[ToolCall] = field(default_factory=list)    # solo assistant
    reasoning: str | None = None                                # solo assistant
    tool_call_id: str | None = None                             # solo tool: a quale chiamata risponde


@dataclass
class ModelResponse:
    """La risposta del modello: un testo, oppure la richiesta di uno o più tool."""
    text: str
    tool_calls: list[ToolCall]
    reasoning: str | None
    input_tokens: int
    output_tokens: int

    def to_message(self) -> Message:
        """La risposta come messaggio, da aggiungere alla conversazione."""
        return Message("assistant", self.text, self.tool_calls, self.reasoning)


class Adapter(ABC):
    """Quello che ogni adattatore deve saper fare."""

    @abstractmethod
    def generate(self, messages: list[Message], tools: list[ToolDefinition]) -> ModelResponse:
        """Manda la conversazione e il catalogo al modello e ne restituisce la risposta."""
