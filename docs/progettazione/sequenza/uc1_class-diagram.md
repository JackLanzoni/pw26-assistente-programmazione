```mermaid
classDiagram
    namespace Applicazione{
        class controller {
            +start_application()
            +handle_user_request()
            +send_message_to_user()
        }
    }
    namespace Harness{
        class processor {
            +start_harness()
            +handle_request()
        }
        class client {
            +invoke_serverMCP()
            +get_tools_list()
            +call_tool()
        }
        class adapter {
            <<interface>>
            +generate(messages, tools) ModelResponse
        }
        class adapter_ollama {
            +generate(messages, tools) ModelResponse
        }
        class logger {
            +write_request()
            +write_agent_action()
            +write_tool_error()
            +write_harness_error()
            +write_tool_result()
            +write_end_session()
        }
    }
    namespace ServerMCP{
        class tool {
            +start_serverMCP()
            +send_tools_list()
            +cerca_articoli_per_nome()
            +leggi_programma()
            +leggi_articolo()
            +calcola_produzione_articolo()
            +calcola_data()
            +scrivi_proposta()
            +calcola_riempimento()
        }
        class function {
            +cerca_articoli_per_nome()
            +leggi_programma()
            +leggi_articolo()
            +calcola_produzione_articolo()
            +calcola_data()
            +scrivi_proposta()
            +calcola_riempimento()
        }
    }
    namespace Database{
        class manager {
            +get_articoli_by_name(parole)
            +get_programma()
            +get_articolo(codice)
            +get_scenario()
            +get_calendario()
            +get_formato(codice)
            +get_tempi_standard()
            +get_schede(codice)
            +insert_proposta(modifiche)
        }
    }
    controller ..> processor
    processor ..> client
    processor ..> adapter
    processor ..> logger
    client ..> tool: MCP su stdio
    tool ..> function
    function ..> manager
    adapter <|.. adapter_ollama
```