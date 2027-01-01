"""Prova il ciclo agentico con un modello e un client finti: niente Ollama, MCP o base dati."""
import asyncio
import csv
import json
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from assistant.harness.adapter import ModelError, ModelResponse, ToolCall, ToolDefinition
from assistant.harness.client import ToolExecutionError
from assistant.harness.configuration import Configuration, ConfigurationError
from assistant.harness.logger import Logger
from assistant.harness.processor import Processor


NOMI = ("leggi_programma", "calcola_riempimento")


class FakeAdapter:
    """Un modello che dà, una dopo l'altra, le risposte preparate dal test."""

    def __init__(self, *responses):
        self._responses = list(responses)
        self.received = []                      # i messaggi visti a ogni chiamata

    def generate(self, messages, tools):
        self.received.append(list(messages))
        response = self._responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


class FakeClient:
    """Un client che annota le chiamate e risponde sempre allo stesso modo."""

    def __init__(self, result="13 turni su 10"):
        self._result = result
        self.calls = []

    async def get_tools_list(self):
        return [ToolDefinition(nome, "", {"type": "object", "properties": {}}) for nome in NOMI]

    async def call_tool(self, name, arguments):
        self.calls.append((name, arguments))
        if isinstance(self._result, Exception):
            raise self._result
        return self._result


def risponde(text):
    return ModelResponse(text, [], None, 10, 5)


def chiede(*tool_calls):
    return ModelResponse("", list(tool_calls), None, 10, 5)


RIEMPIMENTO = ToolCall("call_1", "calcola_riempimento", "{}", {})
PROGRAMMA = ToolCall("call_2", "leggi_programma", "{}", {})
INESISTENTE = ToolCall("call_3", "leggi_meteo", "{}", {})
JSON_ROTTO = ToolCall("call_4", "calcola_riempimento", "{", None)


def prepara(tmp_path, adapter, client, max_iterations=8):
    configuration = Configuration("ollama", "http://finto", "finto", max_iterations, 5, {nome: True for nome in NOMI})
    processor = Processor(configuration, adapter, client, Logger("ollama", "finto", tmp_path))
    processor._tools = [ToolDefinition(nome, "", {"type": "object", "properties": {}}) for nome in NOMI]
    return processor


def chiedi(processor, text="Il programma è abbastanza pieno?"):
    return asyncio.run(processor.handle_request(text))


# 1. SCELTA: risposta

def test_1_risposta_di_testo(tmp_path):
    adapter, client = FakeAdapter(risponde("Ciao")), FakeClient()
    assert chiedi(prepara(tmp_path, adapter, client)) == "Ciao"
    assert client.calls == []


def test_1_ricorda_la_conversazione(tmp_path):
    adapter = FakeAdapter(risponde("Bianco o Blu?"), risponde("Va bene"))
    processor = prepara(tmp_path, adapter, FakeClient())
    chiedi(processor, "500 metri di Marmo")
    chiedi(processor, "Bianco")
    assert [message.role for message in adapter.received[1]] == ["user", "assistant", "user"]


# 2. STATO: esecuzione dei tool

def test_2_un_tool(tmp_path):
    adapter, client = FakeAdapter(chiede(RIEMPIMENTO), risponde("Sì, è pieno")), FakeClient()
    assert chiedi(prepara(tmp_path, adapter, client)) == "Sì, è pieno"
    assert client.calls == [("calcola_riempimento", {})]
    risultato = adapter.received[1][-1]         # l'ultimo messaggio visto al secondo giro
    assert (risultato.role, risultato.text, risultato.tool_call_id) == ("tool", "13 turni su 10", "call_1")


def test_2_due_tool_insieme(tmp_path):
    adapter, client = FakeAdapter(chiede(RIEMPIMENTO, PROGRAMMA), risponde("Fatto")), FakeClient()
    assert chiedi(prepara(tmp_path, adapter, client)) == "Fatto"
    assert [message.tool_call_id for message in adapter.received[1][-2:]] == ["call_1", "call_2"]


# 3. STATO: arresto del ciclo

def test_3_modello_non_raggiungibile(tmp_path):
    adapter = FakeAdapter(ModelError("Il modello non è raggiungibile"))
    assert "non è raggiungibile" in chiedi(prepara(tmp_path, adapter, FakeClient()))


def test_3_tool_fallito(tmp_path):
    client = FakeClient(ToolExecutionError("Nessuno scenario in vigore"))
    assert "Nessuno scenario in vigore" in chiedi(prepara(tmp_path, FakeAdapter(chiede(RIEMPIMENTO)), client))


# 4. SCELTA: controllo. La prima chiamata è giusta, ma non deve partire nemmeno quella

def test_4_tool_non_disponibile(tmp_path):
    client = FakeClient()
    messaggio = chiedi(prepara(tmp_path, FakeAdapter(chiede(RIEMPIMENTO, INESISTENTE)), client))
    assert "leggi_meteo" in messaggio
    assert client.calls == []


def test_4_parametri_errati(tmp_path):
    client = FakeClient()
    messaggio = chiedi(prepara(tmp_path, FakeAdapter(chiede(PROGRAMMA, JSON_ROTTO)), client))
    assert "calcola_riempimento" in messaggio
    assert client.calls == []


def test_4_limite_di_iterazioni(tmp_path):
    adapter, client = FakeAdapter(chiede(RIEMPIMENTO), chiede(PROGRAMMA), risponde("Troppo tardi")), FakeClient()
    messaggio = chiedi(prepara(tmp_path, adapter, client, max_iterations=2))
    assert messaggio and messaggio != "Troppo tardi"
    assert len(adapter.received) == 2           # due chiamate al modello
    assert len(client.calls) == 1               # il secondo tool non parte


# 5. Avvio dell'harness

def avvia(tmp_path, tools):
    configuration = Configuration("ollama", "http://finto", "finto", 8, 5, tools)
    processor = Processor(configuration, FakeAdapter(), FakeClient(), Logger("ollama", "finto", tmp_path))
    asyncio.run(processor.start_harness())
    return processor


def test_5_catalogo_senza_i_tool_spenti(tmp_path):
    processor = avvia(tmp_path, {"leggi_programma": True, "calcola_riempimento": False})
    assert [tool.name for tool in processor._tools] == ["leggi_programma"]


def test_5_prompt_di_sistema_con_la_data(tmp_path):
    processor = avvia(tmp_path, {"leggi_programma": True, "calcola_riempimento": True})
    assert [message.role for message in processor._messages] == ["system"]
    assert f"{datetime.now(ZoneInfo('Europe/Rome')):%Y-%m-%d}" in processor._messages[0].text


def test_5_configurazione_diversa_dal_server(tmp_path):
    with pytest.raises(ConfigurationError, match="calcola_riempimento"):
        avvia(tmp_path, {"leggi_programma": True})


# 6. Log di tracciamento

def leggi_log(processor):
    with processor._logger.path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file, delimiter=";"))


def test_6_log_con_un_tool(tmp_path):
    processor = prepara(tmp_path, FakeAdapter(chiede(RIEMPIMENTO), risponde("Sì, è pieno")), FakeClient())
    chiedi(processor)
    righe = leggi_log(processor)
    assert [riga["event"] for riga in righe] == [
        "session_start", "user_request",
        "model_request", "model_response", "tool_call", "tool_result",      # iterazione 1
        "model_request", "model_response",                                  # iterazione 2
        "request_end",
    ]
    fine = righe[-1]
    assert json.loads(fine["content"]) == {"reason": "risposta finale", "iterations": 2}
    assert (fine["input_tokens"], fine["output_tokens"]) == ("20", "10")


def test_6_log_di_un_arresto(tmp_path):
    processor = prepara(tmp_path, FakeAdapter(chiede(INESISTENTE)), FakeClient())
    messaggio = chiedi(processor)
    righe = leggi_log(processor)
    assert [riga["event"] for riga in righe[-3:]] == ["model_response", "tool_call", "request_end"]
    assert righe[-2]["tool"] == "leggi_meteo"
    assert json.loads(righe[-1]["content"])["reason"] == messaggio


def test_6_log_del_limite(tmp_path):
    processor = prepara(tmp_path, FakeAdapter(chiede(RIEMPIMENTO)), FakeClient(), max_iterations=1)
    chiedi(processor)
    assert [riga["event"] for riga in leggi_log(processor)[-2:]] == ["tool_call", "request_end"]


# 7. SCELTA: proposta registrata. Il ciclo finisce e il messaggio lo scrive il codice

AZIONE = "La giacenza copre la richiesta di 200 mq."
PROPOSTA = ToolCall("call_5", "scrivi_proposta", "{}", {})
REGISTRATA = json.dumps({"codice_proposta": "LOG-001", "causa": "richiesta_materiale", "azione": AZIONE,
                         "data_modifica": "2027-01-01 15:00", "modifica_database": []})


def prepara_proposta(tmp_path, adapter, client):
    processor = prepara(tmp_path, adapter, client)
    processor._tools.append(ToolDefinition("scrivi_proposta", "", {"type": "object", "properties": {}}))
    return processor


def test_7_la_proposta_chiude_il_ciclo(tmp_path):
    adapter = FakeAdapter(chiede(PROPOSTA), risponde("Ho inserito tutto a programma!"))
    processor = prepara_proposta(tmp_path, adapter, FakeClient(REGISTRATA))
    messaggio = chiedi(processor)
    assert "LOG-001" in messaggio and AZIONE in messaggio
    assert len(adapter.received) == 1           # dopo la registrazione il modello non parla più
    assert processor.closed is False            # dopo un rifiuto si continua nella stessa sessione
    assert json.loads(leggi_log(processor)[-1]["content"])["reason"] == "proposta registrata"


def test_7_la_conversazione_resta_ordinata(tmp_path):
    adapter = FakeAdapter(chiede(PROPOSTA), risponde("Va bene"))
    processor = prepara_proposta(tmp_path, adapter, FakeClient(REGISTRATA))
    messaggio = chiedi(processor)
    chiedi(processor, "Fai 300")
    assert [message.role for message in adapter.received[1]] == ["user", "assistant", "tool", "assistant", "user"]
    assert adapter.received[1][3].text == messaggio


def test_7_registrazione_fallita(tmp_path):
    client = FakeClient(ToolExecutionError("C'è già una proposta in attesa"))
    processor = prepara_proposta(tmp_path, FakeAdapter(chiede(PROPOSTA)), client)
    assert "in attesa" in chiedi(processor)
    assert processor.closed is True