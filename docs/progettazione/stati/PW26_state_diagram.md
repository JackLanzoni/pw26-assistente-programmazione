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
    question1 --> risposta: [else]
    question2 --> inserisci: [chiarimento]
    question2 --> close: [else]
    risposta --> modifica: accettaProposta(proposta)
    modifica --> close
    risposta --> emenda: rifiutaProposta(proposta)
    emenda --> close: annullaSessione() 
    emenda --> ciclo: inserisciTesto(testo)
    close --> start
```

Il ramo [else] di question2 copre le risposte senza proposta e senza domanda: il fuori ambito (UC1 3b, UC2 3b, UC3 1b, UC4 1b; in UC6 è 2b) e le risposte che informano soltanto (UC4 3a e 4a).