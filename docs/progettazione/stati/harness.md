```mermaid
stateDiagram-v2
    state "Attesa di richiesta" as start
    [*] --> start
    state "Inserisci richiesta in linguaggio naturale" as inserisci
    start --> inserisci
    inserisci --> ciclo: inserisciTesto(testo)
    state "Ciclo Agentico" as ciclo {
        state "Attesa della risposta del modello" as valutazione
        state iterazione <<choice>>
        state "Uso del tool" as tool
        state "Errore del ciclo agentico" as errore
        state "Risposta per il Supervisore" as formulazione
        [*] --> valutazione
        valutazione --> formulazione: Proposta formulata
        valutazione --> formulazione: Rispondi con un testo
        valutazione --> iterazione: Chiede un tool
        valutazione --> errore: Tempo massimo raggiunto
        iterazione --> tool: Iterazioni sotto il massimo
        iterazione --> errore: Numero iterazioni massime raggiunto
        tool --> valutazione: Risultato del tool
        tool --> errore: Errore del tool
        tool --> errore: Tempo massimo raggiunto
    }
    errore --> start: Errore nel ciclo agentico
    formulazione --> risposta: formulazione di una risposta
    state "Risposta con testo sottoposta a Supervisore" as risposta
    risposta --> inserisci: Richiedi chiarimenti
    risposta --> start: Richiesta fuori ambito
    risposta --> modifica: accettaProposta(proposta)
    state "Modifica il programma" as modifica
    modifica --> start
    risposta --> start: rifiutaProposta(proposta)
```