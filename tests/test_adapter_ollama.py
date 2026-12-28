"""Prova l'adattatore con un finto Ollama, che risponde quello che decide il test."""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from assistant.harness.adapter import Message, ModelError, ModelTimeoutError, ToolCall, ToolDefinition
from assistant.harness.adapter_ollama import AdapterOllama
from assistant.harness.configuration import Configuration

TOOL = ToolDefinition("calcola_riempimento", "Dice se il programma è pieno", {"type": "object", "properties": {}})


@pytest.fixture
def ollama():
    """Un server locale: `message` è la risposta da dare, `received` l'ultima richiesta ricevuta."""
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            self.server.received = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            time.sleep(self.server.delay)
            body = json.dumps({
                "id": "x", "object": "chat.completion", "created": 0, "model": "finto",
                "choices": [{"index": 0, "finish_reason": "stop", "message": self.server.message}],
                "usage": {"prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 120},
            }).encode()
            try:
                self.send_response(self.server.status)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(body)
            except OSError:
                pass    # il client ha già chiuso, nel test del tempo scaduto

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    server.message = {"role": "assistant", "content": "Sì"}
    server.delay, server.status = 0, 200
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server
    server.shutdown()
    server.server_close()


def crea_adattatore(server) -> AdapterOllama:
    url = f"http://127.0.0.1:{server.server_port}/v1"
    return AdapterOllama(Configuration("ollama", url, "finto", 8, 1, {}))


def chiamata(arguments: str) -> dict:
    return {"role": "assistant", "content": "", "reasoning": "Devo calcolare",
            "tool_calls": [{"id": "c1", "type": "function",
                            "function": {"name": "calcola_riempimento", "arguments": arguments}}]}


def test_risposta_testuale(ollama):
    risposta = crea_adattatore(ollama).generate([Message("user", "Ciao")], [])
    assert (risposta.text, risposta.tool_calls) == ("Sì", [])
    assert (risposta.input_tokens, risposta.output_tokens) == (100, 20)


def test_richiesta_di_tool(ollama):
    ollama.message = chiamata("{}")
    risposta = crea_adattatore(ollama).generate([Message("user", "È pieno?")], [TOOL])
    assert ollama.received["tools"][0]["function"]["name"] == "calcola_riempimento"
    assert risposta.tool_calls == [ToolCall("c1", "calcola_riempimento", "{}", {})]
    assert risposta.reasoning == "Devo calcolare"


@pytest.mark.parametrize("arguments", ["{non json", "[1, 2]"])
def test_parametri_illeggibili(ollama, arguments):
    ollama.message = chiamata(arguments)
    risposta = crea_adattatore(ollama).generate([Message("user", "È pieno?")], [TOOL])
    assert risposta.tool_calls[0].arguments is None
    assert risposta.tool_calls[0].raw_arguments == arguments


def test_reasoning_solo_nella_richiesta_in_corso(ollama):
    def giro(reasoning):
        return [Message("user", "È pieno?"),
                Message("assistant", "", [ToolCall("c1", "calcola_riempimento", "{}", {})], reasoning),
                Message("tool", "13 turni", tool_call_id="c1")]

    crea_adattatore(ollama).generate(giro("vecchio") + giro("nuovo"), [TOOL])
    inviati = ollama.received["messages"]
    assert "reasoning" not in inviati[1]
    assert inviati[4]["reasoning"] == "nuovo"
    assert inviati[5] == {"role": "tool", "content": "13 turni", "tool_call_id": "c1"}


def test_tempo_scaduto(ollama):
    ollama.delay = 1.5
    with pytest.raises(ModelTimeoutError):
        crea_adattatore(ollama).generate([Message("user", "Ciao")], [])


def test_errore_del_modello(ollama):
    ollama.status = 500
    with pytest.raises(ModelError):
        crea_adattatore(ollama).generate([Message("user", "Ciao")], [])


def test_modello_non_raggiungibile(ollama):
    adattatore = crea_adattatore(ollama)
    ollama.shutdown()
    ollama.server_close()
    with pytest.raises(ModelError, match="Ollama"):
        adattatore.generate([Message("user", "Ciao")], [])
