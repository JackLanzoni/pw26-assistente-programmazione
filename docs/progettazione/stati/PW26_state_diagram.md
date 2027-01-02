# Diagramma di stato per l'harness
```mermaid
stateDiagram-v2
    state "Attesa di richiesta" as start
    state "Inserisci richiesta in linguaggio naturale" as inserisci
    state "Ciclo agentico" as ciclo
    state question1 <<choice>> %% Risposta solo testuale?
    state avvio <<choice>> %% Proposta rimasta in attesa?
    state "Proposta sottoposta al Supervisore" as risposta
    state "Chiusura della sessione" as close
    state "Modifica il programma" as modifica
    [*] --> avvio
    avvio --> view: [proposta in attesa]
    avvio --> start: [else]
    start --> inserisci
    inserisci --> ciclo: inserisciTesto(testo)
    inserisci --> close: annullaSessione()
    state ciclo {
        state "Attesa della risposta del modello" as valutazione
        state iterazione <<choice>>
        state "Esecuzione del tool" as tool
        state "Arresto del ciclo" as errore
        state "Risposta per il Supervisore" as formulazione
        [*] --> valutazione
        valutazione --> formulazione: [risposta testuale]
        valutazione --> iterazione: [richiesta di tool]
        valutazione --> errore: after(tempo massimo)
        iterazione --> errore: [tool non disponibile, parametri errati o iterazioni = massimo]
        iterazione --> tool: [else]
        tool --> valutazione: [else] / iterazioni + 1
        tool --> errore: [errore del tool]
        tool --> errore: after(tempo massimo)
        tool --> formulazione: [proposta registrata]
    }
    errore --> close: / mostra il motivo dell'arresto
    formulazione --> question1
    question1 --> inserisci: [solo testo]
    question1 --> view: [else]
    state "Visualizza la proposta" as view
    view --> risposta: visualizzaProposta(proposta)
    risposta --> modifica: accettaProposta(proposta)
    state esito <<choice>>
    modifica --> esito
    esito --> close: [modifiche applicate]
    esito --> risposta: [else] / mostra il motivo del fallimento
    risposta --> close: rifiutaProposta(proposta) / registra il rifiuto
    close --> [*]
```

Dopo una risposta di solo testo la sessione resta aperta: il sistema non distingue una domanda di chiarimento (UC1 3a) da un fuori ambito (UC1 3b) o da una risposta che informa soltanto (UC4 3a). La chiude il Supervisore con `annullaSessione()`, il comando `nuova` della riga di comando.

Dopo ogni decisione sulla proposta la sessione si chiude, sia con l'accettazione sia con il rifiuto. Chiusa una sessione, la riga di comando ne apre un'altra.

# Diagramma di stato per la proposta nel log
```mermaid
stateDiagram-v2
    state "Inserimento di  un nuovo log" as log_add
    state "Visualizzazione del log" as log_view
    state "Proposta in valutazione" as accept
    state "Database aggiornato" as db_update
    state "Proposta non accettata" as db_not_update
    state "Proposta valutata" as managed
    state "/ accettazione = FALSE; visualizzazione = FALSE; data_accettazione = NULL; data_modifica = data1" as wait
    state "/ accettazione = FALSE; visualizzazione = TRUE; data_accettazione = NULL; data_modifica = data1" as viewed
    state "/ accettazione = TRUE; visualizzazione = TRUE; data_accettazione = data2; data_modifica = data1" as accepted
    state "/ accettazione = FALSE; visualizzazione = TRUE; data_accettazione = data2; data_modifica = data1" as rejected
    state log_add {
        wait
    }
    [*] --> log_add: / data_modifica = timestamp()
    log_add --> log_view: visualizzaProposta(proposta) / visualizzazione = TRUE
    state log_view {
        viewed
    }
    log_view --> accept
    accept: exit / data_accettazione = timestamp()
    accept --> db_update: accettaProposta(proposta) / accettazione = TRUE
    state db_update {
        accepted
    }
    accept --> db_not_update: rifiutaProposta(proposta) / accettazione = FALSE
    state db_not_update {
        rejected
    }
    db_update --> managed
    db_not_update --> managed
    managed --> [*]
```