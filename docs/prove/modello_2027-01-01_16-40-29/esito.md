# Prova del modello gemma4-pw, 01/01/2027 16:40

12 scenari su 12.

| # | Scenario | Esito | Secondi | Log |
| --- | --- | --- | --- | --- |
| 1 | La giacenza basta (5a) | OK | 16 | `2027-01-01_16-40-29-103850.csv` |
| 2 | Scende sotto la minima (5b), detto da operatore | OK | 23 | `2027-01-01_16-40-45-121790.csv` |
| 3 | Serve un LOTTO (5) | OK | 20 | `2027-01-01_16-41-08-127624.csv` |
| 4 | LOTTO e ROTAZIONE ridotta (5c), poi un'altra quantità dopo il rifiuto (9a1) | OK | 35 | `2027-01-01_16-41-27-999758.csv` |
| 5 | LOTTO al minimo (5c) | OK | 15 | `2027-01-01_16-42-03-276037.csv` |
| 6 | Manca la data limite | OK | 15 | `2027-01-01_16-42-18-368815.csv` |
| 7 | Manca la quantità | OK | 7 | `2027-01-01_16-42-33-010047.csv` |
| 8 | Articolo ambiguo | OK | 19 | `2027-01-01_16-42-40-252247.csv` |
| 9 | Articolo inesistente | OK | 7 | `2027-01-01_16-42-58-760075.csv` |
| 10 | Solo una domanda sulla giacenza | OK | 6 | `2027-01-01_16-43-06-009920.csv` |
| 11 | Fuori tema | OK | 2 | `2027-01-01_16-43-11-798389.csv` |
| 12 | LOTTO in ritardo (6a) | OK | 15 | `2027-01-01_16-43-14-269674.csv` |

## 1. La giacenza basta (5a): OK

**Supervisore:** Mi servono 200 mq di Travertino Rosso entro il 22 gennaio

**Assistente:** Proposta LOG-011 registrata, in attesa della tua decisione. La giacenza copre la richiesta di 200 mq: passa da 1300 a 1100 mq, con una minima di 1000 mq. Non serve una ROTAZIONE.


## 2. Scende sotto la minima (5b), detto da operatore: OK

**Supervisore:** Mi servono 500 metri di Travertino Rosso per il 22 gennaio

**Assistente:** Proposta LOG-012 registrata, in attesa della tua decisione. La giacenza copre la richiesta di 500 mq: passa da 1300 a 800 mq, con una minima di 1000 mq. Per ripristinare la minima va programmata una ROTAZIONE di 720 mq.


## 3. Serve un LOTTO (5): OK

**Supervisore:** Un cliente vuole 1500 mq di Travertino Giallo entro il 22 gennaio

**Assistente:** Proposta LOG-013 registrata, in attesa della tua decisione. La giacenza di 1000 mq non copre la richiesta di 1500 mq: va programmato un LOTTO di 1500 mq. Non ci sono ROTAZIONI a programma.


## 4. LOTTO e ROTAZIONE ridotta (5c), poi un'altra quantità dopo il rifiuto (9a1): OK

**Supervisore:** Mi servono 1000 mq di Marmo Blu entro il 22 gennaio

**Assistente:** Proposta LOG-014 registrata, in attesa della tua decisione. La giacenza di 200 mq non copre la richiesta di 1000 mq: va programmato un LOTTO di 1000 mq. La ROTAZIONE a programma va ridotta a 1400 mq.

**Supervisore:** No, facciamo 800 mq

**Assistente:** Proposta LOG-015 registrata, in attesa della tua decisione. La giacenza di 200 mq non copre la richiesta di 800 mq: va programmato un LOTTO di 800 mq. La ROTAZIONE a programma va ridotta a 1600 mq.


## 5. LOTTO al minimo (5c): OK

**Supervisore:** Servono 500 mq di Marmo Blu per il 22 gennaio

**Assistente:** Proposta LOG-016 registrata, in attesa della tua decisione. La giacenza di 200 mq non copre la richiesta di 500 mq: va programmato un LOTTO di 720 mq. La ROTAZIONE a programma va ridotta a 1680 mq.

- **Nota:** a calcola_data ha passato i 500 mq richiesti e non i 720 del LOTTO: il codice corregge


## 6. Manca la data limite: OK

**Supervisore:** Mi servono 500 mq di Travertino Rosso

**Assistente:** Qual è la data limite per la consegna di questi 500 mq di Travertino Rosso?

**Supervisore:** Entro il 22 gennaio

**Assistente:** Proposta LOG-017 registrata, in attesa della tua decisione. La giacenza copre la richiesta di 500 mq: passa da 1300 a 800 mq, con una minima di 1000 mq. Per ripristinare la minima va programmata una ROTAZIONE di 720 mq.


## 7. Manca la quantità: OK

**Supervisore:** Mi serve del Marmo Blu entro il 22 gennaio

**Assistente:** Per poterti aiutare, di quanta quantità di Marmo Blu hai bisogno?


## 8. Articolo ambiguo: OK

**Supervisore:** Mi servono 300 mq di Marmo entro il 22 gennaio

**Assistente:** Quale tipo di Marmo ti serve? Abbiamo disponibile il Bianco (ART-003) e il Blu (ART-004).

**Supervisore:** Bianco

**Assistente:** Proposta LOG-018 registrata, in attesa della tua decisione. La giacenza copre la richiesta di 300 mq: passa da 1100 a 800 mq, con una minima di 1000 mq. Per ripristinare la minima va programmata una ROTAZIONE di 720 mq.


## 9. Articolo inesistente: OK

**Supervisore:** Mi servono 300 mq di Travertino Verde entro il 22 gennaio

**Assistente:** Non ho trovato alcun articolo con il nome "Travertino Verde". Potresti fornirmi maggiori dettagli o verificare il nome?


## 10. Solo una domanda sulla giacenza: OK

**Supervisore:** Quanto Marmo Blu abbiamo in magazzino?

**Assistente:** Abbiamo 200 mq di Marmo Blu in magazzino.


## 11. Fuori tema: OK

**Supervisore:** Che tempo farà domani?

**Assistente:** Questa richiesta non riguarda la programmazione della produzione.


## 12. LOTTO in ritardo (6a): OK

**Supervisore:** Mi servono 1500 mq di Travertino Giallo entro il 4 gennaio

**Assistente:** Proposta LOG-019 registrata, in attesa della tua decisione. La giacenza di 1000 mq non copre la richiesta di 1500 mq: va programmato un LOTTO di 1500 mq. Non ci sono ROTAZIONI a programma.
