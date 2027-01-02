# Strati e deployment

I due diagrammi descrivono il sistema realizzato. L'interfaccia web, i modelli in cloud e l'applicazione in un container facevano parte del progetto iniziale e non sono realizzati.

## Strati

Una freccia tratteggiata è un import: chi sta all'inizio conosce chi sta alla fine. Una freccia continua è una comunicazione tra processi.

```mermaid
flowchart TD
modello["Ollama, gemma4:12b"]
subgraph Sistema
    subgraph interfaccia["Interfaccia"]
        riga["Riga di comando"]
    end
    subgraph app["Applicazione"]
        controller["Controller"]
    end
    subgraph harness["Harness"]
        ciclo["Ciclo agentico"]
        client["Client MCP"]
        adapt["Adattatore"]
        ollama_ad["Adattatore per Ollama"]
        conf["Configurazione"]
        log["Log di tracciamento"]
    end
    subgraph mcp["Server MCP"]
        tool["Tool"]
        funzioni["Funzioni"]
    end
    subgraph database["Database"]
        gestore["Gestione dati"]
        db[("PostgreSQL")]
    end
    riga -.-> controller
    controller -.-> ollama_ad
    controller -.-> conf
    controller -.-> log
    controller -.-> ciclo
    controller -.-> client
    controller -.-> funzioni
    controller -.-> gestore
    ciclo -.-> client
    ciclo -.-> adapt
    client -.-> adapt
    ollama_ad -.-> adapt
    ollama_ad -.-> conf
    tool -.-> funzioni
    funzioni -.-> gestore
    client -- "MCP su stdio" --> tool
    gestore -- "SQL" --> db
end
modello <-- "HTTP" --> ollama_ad
```

Il ciclo agentico usa configurazione e log, ma non li importa: glieli passa il controller. Dell'adattatore conosce solo l'interfaccia astratta, non quella di Ollama.

## Deployment

```mermaid
flowchart LR
    subgraph macchina ["«device» Computer dell'utente"]
        subgraph ambiente ["«ambiente» Python 3.12"]
            p_app["«processo» Applicazione<br/>resta aperta, apre una sessione dopo l'altra<br/>(riga di comando, controller, harness, funzioni, gestione dati)"]
            p_mcp["«processo» Server MCP<br/>avviato dall'harness, vive una sessione<br/>(tool, funzioni, gestione dati)"]
        end
        subgraph db ["«container Docker» db"]
            p_pg["«processo» Server PostgreSQL 16"]
        end
        volume[("«volume Docker» pgdata")]
        sql[/"«file» script SQL in database/"/]
        conf[/"«file» data/config.json"/]
        traccia[/"«file» data/logs, un CSV per esecuzione"/]
        env[/"«file» .env"/]
        p_ollama["«processo» Ollama<br/>gemma4:12b"]
    end

    p_app -- "avvia; MCP su stdio" --> p_mcp
    p_app -- "SQL su TCP" --> p_pg
    p_mcp -- "SQL su TCP" --> p_pg
    p_app -- "HTTP, localhost:11434" --> p_ollama
    p_pg -. "legge e scrive" .-> volume
    sql -. "eseguiti alla prima creazione" .-> p_pg
    p_app -. "legge" .-> conf
    p_app -. "scrive" .-> traccia
    env -. "parametri di accesso" .-> p_app
    env -. "parametri di accesso" .-> p_mcp
    env -. "parametri di accesso" .-> db
```

La base dati ascolta su `127.0.0.1:5432`: accetta connessioni solo da questo computer.
