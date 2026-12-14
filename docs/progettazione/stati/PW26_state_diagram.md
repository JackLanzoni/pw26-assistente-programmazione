# Diagramma di stato per l'harness
```mermaid
stateDiagram-v2
    state "Attesa di richiesta" as start
    state "Inserisci richiesta in linguaggio naturale" as inserisci
    state "Ciclo agentico" as ciclo
    state question1 <<choice>> %% Risposta solo testuale?
    state question2 <<choice>> %% Necessita di replica?
    state "Proposta sottoposta al Supervisore" as risposta
    state "Chiusura della sessione" as close
    state "Modifica il programma" as modifica
    state "Chiedi cosa cambiare nella proposta" as emenda
    [*] --> start
    start --> inserisci
    inserisci --> ciclo: inserisciTesto(testo)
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
        iterazione --> tool: [iterazioni < massimo]
        iterazione --> errore: [else]
        tool --> valutazione: [else] / iterazioni + 1
        tool --> errore: [errore del tool]
        tool --> errore: after(tempo massimo)
        tool --> formulazione: [proposta registrata]
    }
    errore --> close: / mostra il motivo dell'arresto
    formulazione --> question1
    question1 --> question2: [solo testo]
    question1 --> view: [else] 
    question2 --> inserisci: [chiarimento]
    question2 --> close: [else]
    state "Visualizza la proposta" as view
    view --> risposta: visualizzaProposta(proposta)
    risposta --> modifica: accettaProposta(proposta)
    state esito <<choice>>
    modifica --> esito
    esito --> close: [modifiche applicate]
    esito --> risposta: [else] / mostra il motivo del fallimento
    risposta --> emenda: rifiutaProposta(proposta)
    emenda --> close: annullaSessione() 
    emenda --> ciclo: inserisciTesto(testo)
    close --> [*]
```

Il ramo [else] di question2 copre le risposte senza proposta e senza domanda: il fuori ambito (UC1 3b, UC2 3b, UC3 1b, UC4 1b; in UC6 è 2b) e le risposte che informano soltanto (UC4 3a e 4a).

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