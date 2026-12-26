```mermaid
sequenceDiagram
    actor comm as Commerciale
    actor user as Supervisore
    participant sys as Sistema
    actor agent as Modello Linguistico

    autonumber
    comm ->> user: "Richiede una quantità di un articolo entro una data"
    user ->> sys: "inserisciTesto(testo)"
    loop(1, *) [Il Modello chiede l'utilizzo di un tool per gestire la richiesta e la proposta non è ancora registrata]
        sys ->> agent: "Il sistema inoltra la richiesta"
        agent -->> sys: "Il Modello Linguistico risponde con chiamate di tool o testo finale"
    end
    alt Proposta registrata
        sys -->> user: "Il sistema risponde proponendo il nuovo ordine di produzione"
        user ->> sys: "visualizzaProposta(proposta)"
        alt Supervisore accetta la proposta
            user ->> sys: "accettaProposta(proposta)"
            alt Modifiche applicate
                user -->> comm: "Il Supervisore risponde alla richiesta con una possibile data"
            else Applicazione non riuscita
                sys -->> user: "Il sistema segnala il motivo: la proposta resta in attesa"
                Note over user, sys: Riprende dalla decisione sulla proposta
            end
        else Supervisore rifiuta la proposta
            user ->> sys: "rifiutaProposta(proposta)"
            sys -->> user: "Il sistema chiede cosa cambiare nella proposta"
            alt Supervisore dà indicazioni
                user ->> sys: "inserisciTesto(testo)"
                Note over user, sys: Riprende dal loop
            else Supervisore annulla
                user ->> sys: "annullaSessione()"
                Note over user, sys: Finisce il caso d'uso, il Supervisore procede manualmente
            end
        end
    else La richiesta è ambigua
        sys -->> user: "La richiesta è ambigua e sono richiesti chiarimenti"
        user ->> sys: "inserisciTesto(testo)"
        Note over user, sys: Riprende dal loop
    else La richiesta è fuori ambito
        sys -->> user: "La richiesta è fuori ambito"
        Note over user, sys: Finisce il caso d'uso
    end
```

|Operazione|Parametri|Risposta|Passi di UC1|Passa dal modello|
|---|---|---|---|---|
|`inserisciTesto(testo)`|`testo`: il testo che il Supervisore passa al sistema: la richiesta, la risposta a un chiarimento o le indicazioni dopo un rifiuto | la proposta, con le modifiche, il prospetto del nuovo programma e la data prevista; in 6a segnala che la data limite non è rispettata; la domanda di chiarimento (3a); l'avviso di fuori ambito (3b); l'errore (4a).| 2-7, estensioni 3a, 3b, 4a, 5a–5c, 6a e 9a1 | Sì, avvia ciclo agentico |
| `accettaProposta(proposta)` | `proposta`: l'identificativo della proposta in attesa. | Programma aggiornato; se l'applicazione non riesce (10a), il motivo, con programma e giacenza invariati e la proposta ancora in attesa | 9–10, 10a | No |
| `rifiutaProposta(proposta)` | `proposta`: l'identificativo della proposta in attesa. | Rifiuto registrato, programma invariato; il sistema chiede cosa cambiare nella proposta | 9a | No |
| `annullaSessione()` | nessuno | Sessione chiusa, programma e giacenza invariati | 9a2 | No |
| `visualizzaProposta(proposta)`| `proposta`: l'identificativo della proposta in attesa. | la proposta con la motivazione e le modifiche, con il valore vecchio e quello nuovo di ogni casella | 8 | No |