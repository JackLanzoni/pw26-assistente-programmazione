```mermaid
flowchart TD
subgraph Sistema
    subgraph interfaccia["Interfaccia"]
        riga["Interfaccia a riga di comando"]
        web["Interfaccia tramite web browser"]
    end 
    subgraph app["Applicazione"]
        riga & web -.import.-> Controller

    end
    subgraph harness["Harness"]
        Controller -.import.-> Configurazione
        ciclo["Ciclo agentico"] -.import.-> client["Client MCP"]
        adapt["Adattatore"] -.import.-> Configurazione
        ciclo -.import.-> Configurazione
        ciclo -.import.-> log["Log di tracciamento"]
        ciclo -.import.-> adapt
    end
    Controller -.import.-> ciclo
    
    subgraph mcp["Server MCP"]
       tool["Tool"]
       funzioni["Funzioni"]
    end
    client --> tool
    tool -.import.-> funzioni
    Controller -.import.-> funzioni

    subgraph database["Database"]
        gestore["Gestione DB"] --SQL--> db["Database"]
    end
    ciclo -.import.-> gestore
    Controller -.import.-> gestore
    funzioni -.import.-> gestore

end
subgraph Modello
    cloud["Servizi cloud"]
    Ollama
end
adapt --> Modello
```
```mermaid
flowchart LR
    subgraph macchina ["«device» Macchina del tester"]
        subgraph app ["«container Docker» app"]
            p_harness["«processo» Programma dell'harness<br/>resta aperto, crea un harness a ogni sessione<br/>(interfaccia, controller, harness, funzioni, Gestione DB)"]
            p_mcp["«processo» Server MCP<br/>avviato dall'harness, vive una sessione<br/>(tool, funzioni, Gestione DB)"]
            p_esplora["«processo» Programma di esplorazione<br/>(interfaccia, controller, funzioni, Gestione DB)"]
        end
        subgraph db ["«container Docker» db"]
            p_pg["«processo» Server PostgreSQL"]
        end
        volume[("«volume Docker» dati di PostgreSQL")]
        subgraph cartella ["«cartella montata nel container app»"]
            csv[/"«file» programma.csv"/]
            csv_prov[/"«file» programma provvisorio .csv"/]
            traccia[/"«file» log di tracciamento, uno per esecuzione"/]
            conf[/"«file» configurazione .json"/]
        end
        env[/"«file» .env"/]
        p_ollama["«processo» Ollama"]
    end
    cloud["«servizio esterno» Modello in cloud"]

    p_harness -- "avvia; MCP su stdio" --> p_mcp
    p_harness -- "SQL su TCP, rete Docker" --> p_pg
    p_mcp -- "SQL su TCP, rete Docker" --> p_pg
    p_esplora -- "SQL su TCP, rete Docker" --> p_pg
    p_harness -- "HTTP, host.docker.internal" --> p_ollama
    p_harness -- "HTTPS" --> cloud
    p_pg -. "legge e scrive" .-> volume
    p_harness -. "scrive" .-> csv
    p_harness -. "crea e cancella" .-> csv_prov
    p_harness -. "scrive" .-> traccia
    p_harness -. "legge" .-> conf
    env -. "variabili d'ambiente" .-> app
    env -. "variabili d'ambiente" .-> db

```