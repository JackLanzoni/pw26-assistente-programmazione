# Diagramma delle classi dell'harness e del server MCP

```mermaid
classDiagram
    namespace Interfaccia {
        class cli {
            <<module>>
            +main()
            +run_session(controller) bool
            +decidi_proposta(controller)
            +mostra_proposta(proposta)
        }
    }
    namespace Applicazione {
        class Controller {
            +start_application()
            +handle_user_request(text) str
            +is_session_closed() bool
            +is_proposta_in_attesa() bool
            +visualizza_proposta() dict
            +accetta_proposta(codice_proposta)
            +rifiuta_proposta(codice_proposta)
        }
    }
    namespace Harness {
        class Processor {
            +bool closed
            -list~ToolDefinition~ tools
            -list~Message~ messages
            +start_harness()
            +handle_request(text) str
        }
        class Configuration {
            +str backend
            +str base_url
            +str model
            +int max_iterations
            +int timeout_seconds
            +dict tools
            +is_tool_enabled(name) bool
            +check_tools(offered)
        }
        class Logger {
            +Path path
            +write_request(text)
            +write_model_request(messages, tool_names)
            +write_agent_action(response, input_tokens, output_tokens)
            +write_tool_call(tool, arguments)
            +write_tool_result(tool, result)
            +write_end_request(reason)
            +write_waiting_proposal(proposal)
            +write_decision_accepted(proposal)
            +write_decision_rejected(proposal)
            +write_database_adjustment(proposal)
            +write_database_error(motivation, proposal)
        }
        class McpClient {
            +get_tools_list() list~ToolDefinition~
            +call_tool(name, arguments) str
        }
        class Adapter {
            <<abstract>>
            +generate(messages, tools)* ModelResponse
        }
        class AdapterOllama {
            +generate(messages, tools) ModelResponse
        }
        class Message {
            +str role
            +str text
            +str reasoning
            +str tool_call_id
        }
        class ModelResponse {
            +str text
            +str reasoning
            +int input_tokens
            +int output_tokens
            +to_message() Message
        }
        class ToolCall {
            +str id
            +str name
            +str raw_arguments
            +dict arguments
        }
        class ToolDefinition {
            +str name
            +str description
            +dict input_schema
        }
    }
    namespace ServerMCP {
        class tool {
            <<module>>
            +leggi_programma() dict
            +leggi_articolo(codice_articolo) dict
            +cerca_articoli_per_nome(testo) dict
            +calcola_riempimento() dict
            +calcola_produzione_articolo(codice_articolo, quantita_mq, data_limite) dict
            +calcola_data(codice_articolo, quantita_mq, data_limite) dict
            +scrivi_proposta(codice_articolo, quantita_mq, data_limite) dict
        }
        class function {
            <<module>>
            +leggi_programma(partenza) list
            +leggi_articolo(codice_articolo) dict
            +cerca_articoli_per_nome(testo) list
            +calcola_riempimento() dict
            +calcola_produzione_articolo(codice_articolo, quantita_mq, data_limite) dict
            +calcola_data(codice_articolo, quantita_mq, data_limite, partenza) dict
            +scrivi_proposta(codice_articolo, quantita_mq, data_limite) dict
            +visualizza_proposta(partenza) dict
        }
    }
    namespace Database {
        class manager {
            <<module>>
            +get_programma() list
            +get_articoli_by_name(parole) list
            +get_articolo(codice) dict
            +get_formato(codice) dict
            +get_schede(codice) dict
            +get_scenario() dict
            +get_calendario() dict
            +get_tempi_standard() list
            +get_ultimi_numeri() dict
            +insert_proposta(causa, azione, caselle) dict
            +get_proposta_in_attesa() dict
            +set_proposta_visualizzata(codice_proposta)
            +get_programma_proposto(caselle) list
            +accetta_proposta(codice_proposta)
            +rifiuta_proposta(codice_proposta)
        }
    }

    cli ..> Controller
    Controller *-- Processor
    Controller *-- McpClient
    Controller *-- AdapterOllama
    Controller *-- Logger
    Controller *-- Configuration
    Controller ..> function
    Controller ..> manager
    Processor --> McpClient
    Processor --> Adapter
    Processor --> Logger
    Processor --> Configuration
    Adapter <|-- AdapterOllama
    AdapterOllama ..> Configuration
    Adapter ..> ModelResponse
    Message o-- "*" ToolCall
    ModelResponse o-- "*" ToolCall
    McpClient ..> ToolDefinition
    McpClient ..> tool: MCP su stdio
    tool ..> function
    function ..> manager
```

`module` indica un modulo Python fatto di funzioni e non di classi: server, calcoli, accesso ai dati e riga di comando non hanno uno stato da conservare.

Non sono mostrate le funzioni interne dei moduli `function` e `manager`, che nessun altro modulo chiama, né le eccezioni.

- **Il controller crea** (rombo pieno) gli oggetti dell'harness e li passa al `Processor`, che li usa senza sapere chi li ha creati.
- **Il `Processor` conosce solo `Adapter`**, non `AdapterOllama`: per cambiare modello si scrive un altro adattatore.
- **Tra `McpClient` e `tool` non c'è un `import`**: sono due processi che si parlano con il protocollo MCP.
- **La decisione sulla proposta non passa dal modello**: dal controller va direttamente a `function` e `manager`.
