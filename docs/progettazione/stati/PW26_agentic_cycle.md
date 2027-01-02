```mermaid
---
title: Ciclo agentico
---
stateDiagram
    state "Attesa della risposta del modello" as modello
    state risposta <<choice>>
    state controllo <<choice>>
    state "Esecuzione dei tool" as tool
    state "Risposta per il Supervisore" as testo
    state "Arresto del ciclo" as arresto

    [*] --> modello: inserisciTesto(testo) / iterazioni = 1
    modello --> risposta: risposta ricevuta
    modello --> arresto: modello non raggiungibile o tempo scaduto

    risposta --> testo: [solo testo]
    risposta --> controllo: [richiesta di tool]

    controllo --> arresto: [tool non nel catalogo]
    controllo --> arresto: [parametri errati]
    controllo --> arresto: [iterazioni = massimo]
    controllo --> tool: [else]

    tool --> testo: [proposta registrata]
    tool --> modello: tutti eseguiti [else] / iterazioni + 1
    tool --> arresto: errore del tool o tempo scaduto

    testo --> [*]: / traccia la fine
    arresto --> [*]: / traccia la fine e il motivo
```

```
iterazioni ← 1
aggiungi la richiesta dell'utente alla conversazione

prova:
    ripeti:
        # STATO: attesa della risposta del modello
        risposta ← chiedi al modello (conversazione, catalogo dei tool)
        aggiungi la risposta alla conversazione

        # SCELTA: risposta
        se la risposta non chiede tool:
            traccia la fine
            restituisci il testo della risposta

        # SCELTA: controllo, prima di eseguire qualunque tool
        per ogni chiamata nella risposta:
            se il tool non è nel catalogo:   arresta "tool non disponibile"     (F-08)
            se i parametri sono errati:      arresta "parametri errati"         (F-10)
        se iterazioni = massimo:             arresta "limite di iterazioni"     (R-03)

        # STATO: esecuzione dei tool
        per ogni chiamata nella risposta:
            risultato ← esegui il tool (nome, parametri)
            aggiungi il risultato alla conversazione
            se il tool è scrivi_proposta:                                       (R-05)
                traccia la fine
                restituisci il messaggio sulla proposta registrata
        iterazioni ← iterazioni + 1

se il ciclo è arrestato, il modello non risponde o un tool fallisce:            (F-09, R-06)
    # STATO: arresto del ciclo
    traccia la fine e il motivo
    restituisci il messaggio di arresto
```