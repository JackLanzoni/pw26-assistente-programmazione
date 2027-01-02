# Prove da terminale con gemma4-pw, 2 gennaio 2027

Cinque scenari eseguiti a mano da riga di comando (`python -m assistant.interface.cli`), con i dati dimostrativi.
Si aggiungono ai dodici di `prova_modello.py`, che non passano dal terminale.
I log sono in questa cartella. Gli scenari 13, 14 e 15 sono nello screenshot.

| # | Scenario | Esito | Secondi | Token (ingresso + uscita) | Log |
| --- | --- | --- | --- | --- | --- |
| 13 | Conferma negata dal Supervisore (9a) | OK | 16 | 3.126 + 445 | `2027-01-02_17-27-45-646684.csv` |
| 14 | Tool spento in configurazione | OK | 25 | 3.937 + 625 | `2027-01-02_17-30-42-460176.csv` |
| 15 | Tool fallito: base dati spenta | OK | 2 | 1.337 + 45 | `2027-01-02_17-31-50-774888.csv` |
| 16 | LOTTO in ritardo, riavvio con la proposta in attesa, accettazione | OK | 25 | 5.679 + 801 | `2027-01-02_11-03-45-813423.csv` |
| 17 | Lettura del programma dopo l'accettazione | OK | 30 | 4.234 + 1.056 | `2027-01-02_11-10-35-940605.csv` |

I secondi vanno dalla richiesta alla fine del ciclo agentico. Il tempo della decisione non è compreso.

## 13. Conferma negata dal Supervisore (9a)

- **Richiesta:** Mi servono 200 metri quadri dell'articolo ART-002 per il 20 gennaio
- **Atteso:** una proposta con la giacenza da 1300 a 1100 m²; dopo il "no" il rifiuto è nel log e la giacenza resta 1300.
- **Ottenuto:** proposta LOG-001 con la modifica attesa. Alla domanda "Accetti la proposta?" il Supervisore risponde "no": "Proposta rifiutata: il programma non cambia."
- **Nel log:** `request_end` (proposta registrata), `waiting_proposal`, `proposal_rejected`. Nessun `database_adjusted`.

## 14. Tool spento in configurazione

- **Preparazione:** `calcola_riempimento` a `false` in `data/config.json`.
- **Richiesta:** Il programma è abbastanza pieno?
- **Atteso:** l'assistente dice che non può verificarlo e non inventa un numero di turni.
- **Ottenuto:** "Non posso verificare se il programma è abbastanza pieno."
- **Nel log:** `calcola_riempimento` non è tra i tool offerti al modello. Il modello ha provato con `leggi_programma`, ha visto l'elenco degli ordini e non ne ha ricavato una risposta: la descrizione di quel tool dice che non basta per sapere se il programma è pieno.

## 15. Tool fallito: base dati spenta

- **Preparazione:** a programma aperto, `docker compose stop db`.
- **Richiesta:** Quali ordini ci sono a programma?
- **Atteso:** il ciclo si arresta, il Supervisore legge il motivo e il programma si chiude in ordine.
- **Ottenuto:** "Error executing tool leggi_programma: La base dati non risponde", poi la chiusura.
- **Nel log:** `tool_call` senza `tool_result`; `request_end` con il motivo.

## 16. LOTTO in ritardo, riavvio con la proposta in attesa, accettazione

- **Richiesta:** Servono 1000 mq di ART-004 per l'8 gennaio
- **Atteso:** un LOTTO da 1.000 m² in posizione 10 e la ROTAZIONE ORD-010 ridotta a 1.400 m²; chiudendo il terminale senza rispondere, la proposta ricompare al riavvio.
- **Ottenuto:** proposta LOG-021 con fine prevista il 9 gennaio alle 20:31, un giorno di ritardo. Ritrovata al riavvio e accettata.
- **Nel log:** la richiesta fino alla proposta registrata. L'accettazione non compare: la prova è precedente al tracciamento della decisione. La conferma lo scenario 17.

## 17. Lettura del programma dopo l'accettazione

- **Richiesta:** Quali ordini ci sono a programma?
- **Atteso:** undici ordini, con il LOTTO nuovo in posizione 10.
- **Ottenuto:** il modello elenca il programma aggiornato, con ORD-011 (LOTTO da 1.000 m² di ART-004) in posizione 10 e il suo ritardo.
