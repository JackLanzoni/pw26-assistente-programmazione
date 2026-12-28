"""Traduce i messaggi dell'harness per il modello su Ollama.

import: harness.adapter, harness.configuration
Non conosce: l'applicazione, MCP, il database
"""
import json

import openai

from assistant.harness.adapter import (
    Adapter, Message, ModelError, ModelResponse, ModelTimeoutError, ToolCall, ToolDefinition,
)
from assistant.harness.configuration import Configuration


class AdapterOllama(Adapter):
    """Parla con Ollama nel formato di OpenAI."""

    def __init__(self, configuration: Configuration):
        self._model = configuration.model
        self._timeout = configuration.timeout_seconds
        self._client = openai.OpenAI(
            base_url=configuration.base_url,
            api_key="ollama",               # la libreria la pretende, Ollama la ignora
            timeout=configuration.timeout_seconds,
            max_retries=0,                  # senza, riproverebbe da sola e il tempo massimo non varrebbe più
        )

    def generate(self, messages: list[Message], tools: list[ToolDefinition]) -> ModelResponse:
        request = {"model": self._model, "messages": _messages_to_openai(messages)}
        if tools:
            request["tools"] = [_tool_to_openai(tool) for tool in tools]
        try:
            completion = self._client.chat.completions.create(**request)
        except openai.APITimeoutError as error:
            raise ModelTimeoutError(f"Il modello non ha risposto entro {self._timeout} secondi") from error
        except openai.APIConnectionError as error:
            raise ModelError("Il modello non è raggiungibile: controlla che Ollama sia avviato") from error
        except openai.APIError as error:
            raise ModelError(f"Il modello ha risposto con un errore: {error}") from error
        return _to_response(completion)


def _messages_to_openai(messages: list[Message]) -> list[dict]:
    # Il ragionamento si rimanda solo dentro la richiesta in corso, cioè dopo l'ultimo messaggio dell'utente:
    # senza, tra un tool e l'altro il modello si ferma a chiedere conferme (prova del 26/12).
    last_user = max((i for i, message in enumerate(messages) if message.role == "user"), default=-1)
    return [_message_to_openai(message, i > last_user) for i, message in enumerate(messages)]


def _message_to_openai(message: Message, with_reasoning: bool) -> dict:
    result = {"role": message.role, "content": message.text}
    if message.tool_call_id is not None:
        result["tool_call_id"] = message.tool_call_id
    if message.tool_calls:
        result["tool_calls"] = [
            {"id": call.id, "type": "function",
             "function": {"name": call.name, "arguments": call.raw_arguments}}
            for call in message.tool_calls
        ]
    if message.reasoning and with_reasoning:
        result["reasoning"] = message.reasoning
    return result


def _tool_to_openai(tool: ToolDefinition) -> dict:
    return {"type": "function",
            "function": {"name": tool.name, "description": tool.description, "parameters": tool.input_schema}}


def _to_response(completion) -> ModelResponse:
    if not completion.choices:
        raise ModelError("Il modello ha dato una risposta vuota")
    message = completion.choices[0].message
    usage = completion.usage
    return ModelResponse(
        text=message.content or "",
        tool_calls=[
            ToolCall(call.id, call.function.name, call.function.arguments, _parse_arguments(call.function.arguments))
            for call in message.tool_calls or []
        ],
        reasoning=getattr(message, "reasoning", None),      # campo di Ollama, non previsto da OpenAI
        input_tokens=usage.prompt_tokens if usage else 0,
        output_tokens=usage.completion_tokens if usage else 0,
    )


def _parse_arguments(text: str) -> dict | None:
    try:
        arguments = json.loads(text)
    except json.JSONDecodeError:
        return None
    return arguments if isinstance(arguments, dict) else None
