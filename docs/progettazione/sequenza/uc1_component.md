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
```# Diagramma di sequenza di UC1

Il primo diagramma è il ciclo agentico, dalla richiesta alla risposta o alla proposta registrata. Il secondo è la decisione del Supervisore, in cui il modello non entra.

## Il ciclo agentico

```mermaid
sequenceDiagram
    actor user as Supervisore
    box Applicazione
        participant controller as Controller
    end
    box Harness
        participant processor as Ciclo agentico
        participant logger as Log di tracciamento
        participant adapter as Adattatore
        participant client as Client MCP
    end
    actor agent as Modello linguistico
    box Server MCP
        participant tool as Tool
        participant function as Funzioni
    end
    box Database
        participant manager as Gestione dati
    end
    autonumber
    controller ->> client: Apre la sessione
    client ->> tool: Avvia il server MCP
    controller ->> processor: Avvia l'harness
    processor ->> client: Chiede l'elenco dei tool
    client ->> tool: tools/list
    tool -->> client: Catalogo dei tool
    client -->> processor: Catalogo dei tool
    Note over processor: Toglie i tool spenti in configurazione
    user ->> controller: Scrive la richiesta di materiale
    controller ->> processor: Inoltra la richiesta
    processor ->> logger: Traccia la richiesta
    loop da 1 al massimo di iterazioni
        processor ->> adapter: Conversazione e catalogo dei tool
        adapter ->> agent: Conversazione e catalogo, nel formato del modello
        agent -->> adapter: Testo, oppure richiesta di un tool
        adapter -->> processor: Risposta del modello
        processor ->> logger: Traccia risposta e token
        break solo testo
            processor ->> logger: Traccia la fine: risposta finale
            processor -->> controller: Testo del modello
            controller -->> user: Mostra la risposta
        end
        break tool non nel catalogo, parametri errati o iterazioni = massimo
            processor ->> logger: Traccia la fine e il motivo
            processor -->> controller: Motivo dell'arresto
            controller -->> user: Mostra il motivo
        end
        processor ->> client: Chiede di eseguire il tool con i parametri
        client ->> tool: tools/call
        tool ->> function: Chiama la funzione
        function ->> manager: Legge i dati, o registra la proposta
        manager -->> function: Dati, o codice della proposta
        function -->> tool: Risultato
        tool -->> client: Risultato, oppure errore
        client -->> processor: Risultato, oppure errore
        break errore del tool o tempo scaduto
            processor ->> logger: Traccia la fine e il motivo
            processor -->> controller: Motivo dell'arresto
            controller -->> user: Mostra il motivo
        end
        processor ->> logger: Traccia il risultato
        break proposta registrata
            processor ->> logger: Traccia la fine: proposta registrata
            processor -->> controller: Messaggio sulla proposta
            controller -->> user: Mostra il messaggio
        end
        Note over processor: Aggiunge il risultato alla conversazione
    end
```

- Il modello può chiedere più tool nella stessa risposta: si controllano tutti prima di eseguirne uno. Nel diagramma ce n'è uno solo, per leggibilità.
- Se il modello non risponde entro il tempo massimo, o non è raggiungibile, la strada è quella dell'arresto.
- Il messaggio sulla proposta lo scrive il codice, non il modello.

## La decisione del Supervisore

```mermaid
sequenceDiagram
    actor user as Supervisore
    box Interfaccia
        participant cli as Riga di comando
    end
    box Applicazione
        participant controller as Controller
    end
    box Harness
        participant logger as Log di tracciamento
    end
    box Calcoli
        participant function as Funzioni
    end
    box Database
        participant manager as Gestione dati
    end
    autonumber
    cli ->> controller: C'è una proposta in attesa?
    controller ->> manager: Cerca la proposta in attesa
    manager -->> controller: La proposta
    controller -->> cli: Sì
    cli ->> controller: Visualizza la proposta
    controller ->> logger: Traccia la proposta in attesa
    controller ->> function: Visualizza la proposta
    function ->> manager: Segna la proposta come vista
    function ->> manager: Chiede il programma proposto
    Note over manager: Applica le modifiche, legge il programma e annulla
    manager -->> function: Programma proposto
    function -->> controller: Proposta e programma con date e ritardi
    controller -->> cli: Proposta e programma
    cli -->> user: Mostra modifiche, data prevista e ritardo
    loop finché la proposta non è decisa
        cli ->> user: Accetti la proposta?
        alt sì
            user -->> cli: Sì
            cli ->> controller: Accetta la proposta
            controller ->> logger: Traccia la decisione: accettata
            controller ->> manager: Accetta la proposta
            Note over manager: Modifiche e decisione in una sola transazione
            alt modifiche applicate
                manager -->> controller: Fatto
                controller ->> logger: Traccia la modifica dei dati
                controller -->> cli: Fatto
                cli -->> user: Il programma è aggiornato
            else applicazione non riuscita
                manager -->> controller: Errore: i dati restano com'erano
                controller ->> logger: Traccia il motivo
                controller -->> cli: Motivo
                cli -->> user: Mostra il motivo e ripete la domanda
            end
        else no
            user -->> cli: No
            cli ->> controller: Rifiuta la proposta
            controller ->> logger: Traccia la decisione: rifiutata
            controller ->> manager: Registra il rifiuto
            manager -->> controller: Fatto
            controller -->> cli: Fatto
            cli -->> user: Il programma non cambia
        end
    end
    Note over user, cli: La sessione si chiude e se ne apre un'altra
```

La stessa domanda sulla proposta in attesa si fa anche all'avvio: una proposta rimasta dal giorno prima si decide prima di scrivere altre richieste.

Il modello e il server MCP non entrano in questa parte: il controller chiama direttamente le funzioni e la gestione dei dati.
