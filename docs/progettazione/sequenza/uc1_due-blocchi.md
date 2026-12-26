```mermaid
sequenceDiagram 
    actor user as Supervisore
    box Sistema
        participant harness as Harness
        participant server as Server MCP
        participant db as Database
    end
    actor agent as Modello Linguistico
    autonumber
    user ->> harness: Avvia harness
    harness ->> server: Avvia server MCP
    user () ->> harness: Invia la richiesta di materiale
    harness () ->> server: Richiede il catalogo dei tool disponibili
    server () -->> harness: Invia il catalogo dei tool disponibili
    harness () ->> agent: Invia la richiesta dell'utente e il catalogo dei tool disponibili nel server MCP
    loop (0, *) [Il Modello chiede l'utilizzo di un tool per gestire la richiesta e la proposta non è ancora registrata]
        agent () -->> harness: Chiede di attivare il tool con determinati parametri
        break [Numero di iterazioni limite raggiunto oppure tempo limite raggiunto]
            harness -->> user: Invia il messaggio di arresto con la motivazione
        end
        harness () ->> server: Richiede il tool richiesto con i parametri inviati
        server () ->> db: Esegue il tool sul database
        db () -->> server: Restituisce i risultati del tool
        server () -->> harness: Restituisce i risultati
        break [Errore del tool]
            harness -->> user: Invia il messaggio di arresto con la motivazione
        end
        harness () -->> agent: Restituisce i risultati al modello linguistico
        opt [Il Modello chiede il tool scrivi_proposta]
            agent -->> harness: Invia la proposta da registrare
            harness ->> server: Inoltra la proposta da registrare
            server ->> db: Inserisce la proposta nel database
            db -->> server: Invia l'ACK della proposta
            server -->> harness: Invia l'ACK della proposta
        end
    end
    alt [proposta registrata]
        harness -->> user: Segnala una nuova proposta
    else [risposta testuale]
        agent -->> harness: Restituisce una risposta testuale
        harness -->> user: Inoltra la risposta
    end
```