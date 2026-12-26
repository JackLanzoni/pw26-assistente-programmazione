```mermaid
sequenceDiagram 
    actor user as Supervisore
    box Applicazione
        participant controller as Controller
    end
    box Harness
        participant processor as Ciclo Agentico
        participant client as Client MCP
        participant adapter as Adattatore
        participant logger as Log di tracciamento
    end
    box Server MCP
        participant tool as Raccolta di Tools
        participant function as Funzioni
    end
    box Database
        participant manager as Gestione Database
        participant db as Database
    end
    actor agent as Modello Linguistico
    autonumber
    user () ->> controller: Avvia applicazione
    controller ->> processor: Avvia harness
    processor ->> client: Richiede avvio server MCP
    client ->> tool: Avvia server MCP
    user () ->> controller: Invia la richiesta di materiale
    controller ->> processor: Inoltra la richiesta di materiale
    processor -->> logger: Traccia la richiesta di materiale
    processor ->> client: Richiede elenco dei tool disponibili
    client ->> tool: Invia richiesta di elenco dei tool
    tool -->> client: Invia il catalogo dei tool disponibili
    client -->> processor: Inoltra il catalogo dei tool
    processor ->> adapter: Invia la richiesta di materiale e il catalogo dei tool disponibili
    adapter ->> agent: Invia la richiesta dell'utente e il catalogo dei tool disponibili nel server MCP
    loop (0, *) [Il Modello chiede l'utilizzo di un tool per gestire la richiesta e scrivi_proposta non è ancora stato richiesto]
        agent () -->> adapter: Chiede di attivare il tool con determinati parametri
        adapter ->> processor: Inoltra la richiesta dell'agente
        processor -->> logger: Traccia la richiesta dell'agente: tool, parametri e token
        break [Tool non presente nel catalogo]
            processor -->> logger: Segnala tool non presente
            processor -->> controller: Invia il messaggio di arresto per tool non presente
            controller -->> user: Inoltra il messaggio di arresto per tool non presente
        end
        break [Numero di iterazioni limite raggiunto oppure tempo limite raggiunto]
            processor -->> logger: Traccia il messaggio di arresto con la motivazione
            processor -->> controller: Invia il messaggio di arresto con la motivazione
            controller -->> user: Inoltra il messaggio di arresto con la motivazione
        end
        processor ->> client: Richiede il tool richiesto con i parametri inviati
        client ->> tool: Richiede il tool richiesto con i parametri inviati
        tool ->> function: Inoltra la richiesta per essere tradotta per il database
        function () ->> manager: Inoltra la funzione da eseguire sul database
        manager ->> db: Esegue la funzione sul database
        db -->> manager: Restituisce i risultati della funzione
        manager -->> function: Inoltra i risultati della funzione
        function -->> tool: Restituisce la risposta al tool
        tool -->> client: Restituisce i risultati del tool
        client -->> processor: Restituisce i risultati del tool
        processor -->> logger: Traccia i risultati del tool
        break [Errore del tool]
            processor -->> logger: Traccia il messaggio di arresto con la motivazione
            processor -->> controller: Invia il messaggio di arresto con la motivazione
            controller -->> user: Inoltra il messaggio di arresto con la motivazione
        end
        processor () -->> adapter: Restituisce i risultati per essere inviati al Modello Linguistico
        adapter -->> agent: Invia i risultati al Modello Linguistico
        opt [Il Modello chiede il tool scrivi_proposta]
            agent -->> adapter: Invia la proposta da registrare
            adapter -->> processor: Inoltra la proposta da registrare
            processor -->> logger: Traccia la proposta da registrare
            opt [scrivi_proposta è nel catalogo]
                processor -->> client: Inoltra la proposta da registrare
                client -->> tool: Inoltra la proposta da registrare
                tool -->> function: Inoltra la proposta da registrare
                function () ->> manager: Invia la richiesta di proposta da registrare nel database
                manager ->> db: Registra la proposta nel database
                db -->> manager: Invia il messaggio di esito di registrazione
                manager -->> function: Inoltra il messaggio di esito di registrazione
                function -->> tool: Inoltra il messaggio di esito di registrazione
                tool -->> client: Inoltra il messaggio di esito di registrazione
                client -->> processor: Inoltra il messaggio di esito di registrazione
            end
        end

    end
    alt [proposta registrata]
        processor -->> logger: Traccia la fine del processo: esito, iterazioni e token totali
        processor -->> controller: Scrive il messaggio sulla proposta registrata
        controller -->> user: Visualizza il messaggio sulla proposta registrata
    else [registrazione fallita]
        processor -->> logger: Traccia la fine del processo: esito, iterazioni e token totali
        processor -->> controller: Scrive il messaggio sulla proposta fallita
        controller -->> user: Visualizza il messaggio sulla proposta fallita
    else [risposta testuale]
        agent -->> adapter: Scrive il messaggio di fine processo
        adapter -->> processor: Inoltra il messaggio di fine processo
        processor -->> logger: Traccia la fine del processo: esito, iterazioni e token totali
        processor -->> controller: Inoltra il messaggio di fine processo
        controller -->> user: Visualizza il messaggio di fine processo
    end
```