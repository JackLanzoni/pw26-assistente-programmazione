import csv
import json

from assistant.harness.logger import COLUMNS, Logger


def test_log_di_una_richiesta(tmp_path):
    logger = Logger("ollama", "gemma4-pw", tmp_path)
    logger.write_request("Il programma è pieno?\nDimmelo; grazie")
    logger.write_model_request([], ["calcola_riempimento"])
    logger.write_agent_action({"text": ""}, 100, 20)
    logger.write_tool_call("calcola_riempimento", {})
    logger.write_tool_result("calcola_riempimento", {"riempimento_raggiunto": True})
    logger.write_model_request([], ["calcola_riempimento"])
    logger.write_agent_action({"text": "Sì"}, 150, 10)
    logger.write_end_request("risposta finale")

    with logger.path.open(newline="", encoding="utf-8-sig") as file:
        righe = list(csv.DictReader(file, delimiter=";"))

    assert tuple(righe[0]) == COLUMNS
    assert [riga["event"] for riga in righe] == [
        "session_start", "user_request", "model_request", "model_response", "tool_call",
        "tool_result", "model_request", "model_response", "request_end",
    ]
    assert json.loads(righe[0]["content"]) == {"backend": "ollama", "model": "gemma4-pw"}
    assert righe[1]["content"] == "Il programma è pieno?\nDimmelo; grazie"
    assert json.loads(righe[-1]["content"]) == {"reason": "risposta finale", "iterations": 2}
    assert (righe[-1]["input_tokens"], righe[-1]["output_tokens"]) == ("250", "30")
