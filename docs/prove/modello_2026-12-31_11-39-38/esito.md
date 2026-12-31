# Prova del modello gemma4-pw, 31/12/2026 11:39

12 scenari su 12.

| # | Scenario | Esito | Secondi | Log |
| --- | --- | --- | --- | --- |
| 1 | La giacenza basta (5a) | OK | 12 | `2026-12-31_11-39-38-924916.csv` |
| 2 | Scende sotto la minima (5b), detto da operatore | OK | 13 | `2026-12-31_11-39-50-622559.csv` |
| 3 | Serve un LOTTO (5) | OK | 17 | `2026-12-31_11-40-04-015928.csv` |
| 4 | LOTTO e ROTAZIONE ridotta (5c), poi chiede di registrare | OK | 23 | `2026-12-31_11-40-21-126444.csv` |
| 5 | LOTTO al minimo (5c) | OK | 14 | `2026-12-31_11-40-43-757157.csv` |
| 6 | Manca la data limite | OK | 16 | `2026-12-31_11-40-57-460085.csv` |
| 7 | Manca la quantità | OK | 8 | `2026-12-31_11-41-13-014855.csv` |
| 8 | Articolo ambiguo | OK | 14 | `2026-12-31_11-41-20-834743.csv` |
| 9 | Articolo inesistente | OK | 6 | `2026-12-31_11-41-35-316668.csv` |
| 10 | Solo una domanda sulla giacenza | OK | 7 | `2026-12-31_11-41-40-878791.csv` |
| 11 | Fuori tema | OK | 3 | `2026-12-31_11-41-47-735478.csv` |
| 12 | LOTTO in ritardo (6a) | OK | 14 | `2026-12-31_11-41-50-897290.csv` |

## 1. La giacenza basta (5a): OK

**Supervisore:** Mi servono 200 mq di Travertino Rosso entro il 21 gennaio

**Assistente:** La giacenza copre la richiesta di 200 mq di Travertino Rosso: la giacenza passerà da 1300 a 1100 mq (la minima è di 1000 mq). Non è necessaria alcuna ROTAZIONE.


## 2. Scende sotto la minima (5b), detto da operatore: OK

**Supervisore:** Mi servono 500 metri di Travertino Rosso per il 21 gennaio

**Assistente:** La giacenza copre la richiesta di 500 mq di Travertino Rosso: la giacenza scenderebbe da 1300 a 800 mq. Poiché la minima è di 1000 mq, va programmata una ROTAZIONE di 720 mq.


## 3. Serve un LOTTO (5): OK

**Supervisore:** Un cliente vuole 1500 mq di Travertino Giallo entro il 21 gennaio

**Assistente:** La giacenza di 1000 mq non copre la richiesta di 1500 mq per l'articolo Travertino Giallo (ART-001). 

È necessario programmare un nuovo LOTTO di 1500 mq in posizione 10 del programma. La produzione di questo lotto sarebbe prevista per il 09-01-2027, rispettando la data limite del 21 gennaio.


## 4. LOTTO e ROTAZIONE ridotta (5c), poi chiede di registrare: OK

**Supervisore:** Mi servono 1000 mq di Marmo Blu entro il 21 gennaio

**Assistente:** Per coprire la richiesta di 1000 mq di Marmo Blu (ART-004) entro il 21 gennaio 2027, la giacenza attuale di 200 mq non è sufficiente.

Ecco cosa bisogna fare:
- Programmare un nuovo LOTTO di 1000 mq in posizione 10.
- Ridurre la ROTAZIONE (ORD-010) in posizione 11 a 1400 mq.

La produzione del nuovo LOTTO sarebbe prevista per il 08-01-2027, quindi rispetta la data limite senza ritardi.

**Supervisore:** Va bene, registralo

**Assistente:** Non ho la possibilità di registrare o inserire ordini a programma.


## 5. LOTTO al minimo (5c): OK

**Supervisore:** Servono 500 mq di Marmo Blu per il 21 gennaio

**Assistente:** Per coprire la richiesta di 500 mq di Marmo Blu (ART-004) per il 21 gennaio 2027, la giacenza attuale di 200 mq non è sufficiente.

Ecco cosa bisogna fare:
- Programmare un nuovo LOTTO di 720 mq in posizione 10.
- Ridurre la ROTAZIONE (ORD-010) in posizione 11 a 1680 mq.

La produzione del nuovo LOTTO di 720 mq sarebbe prevista per il 08-01-2027, quindi rispetta la data limite senza ritardi.


## 6. Manca la data limite: OK

**Supervisore:** Mi servono 500 mq di Travertino Rosso

**Assistente:** Per procedere con il calcolo per i 500 mq di Travertino Rosso (ART-002), per favore indicami la data limite per la consegna.

**Supervisore:** Entro il 21 gennaio

**Assistente:** La giacenza attuale di 1300 mq copre la richiesta di 500 mq, portando la giacenza a 800 mq. Poiché la giacenza minima è di 1000 mq, è necessaria una ROTAZIONE di 720 mq.

Per ripristinare la minima, va programmata una ROTAZIONE di 720 mq in posizione 11 del programma.


## 7. Manca la quantità: OK

**Supervisore:** Mi serve del Marmo Blu entro il 21 gennaio

**Assistente:** Per procedere con il calcolo, di che quantità di Marmo Blu (ART-004) hai bisogno?


## 8. Articolo ambiguo: OK

**Supervisore:** Mi servono 300 mq di Marmo entro il 21 gennaio

**Assistente:** Quale tipo di Marmo ti serve? Abbiamo a disposizione Marmo Bianco (ART-003) e Marmo Blu (ART-004).

**Supervisore:** Bianco

**Assistente:** La giacenza copre la richiesta di 300 mq: la giacenza scenderebbe da 1100 a 800 mq, ma poiché la minima è di 1000 mq, va programmata una ROTAZIONE di 720 mq.


## 9. Articolo inesistente: OK

**Supervisore:** Mi servono 300 mq di Travertino Verde entro il 21 gennaio

**Assistente:** Non ho trovato alcun articolo con il nome "Travertino Verde". Potresti fornirmi maggiori dettagli o verificare il nome?


## 10. Solo una domanda sulla giacenza: OK

**Supervisore:** Quanto Marmo Blu abbiamo in magazzino?

**Assistente:** Abbiamo 200 mq di Marmo Blu in magazzino.


## 11. Fuori tema: OK

**Supervisore:** Che tempo farà domani?

**Assistente:** La tua richiesta non riguarda la programmazione della produzione.


## 12. LOTTO in ritardo (6a): OK

**Supervisore:** Mi servono 1500 mq di Travertino Giallo entro il 3 gennaio

**Assistente:** Per coprire la richiesta di 1500 mq di Travertino Giallo (ART-001) entro il 3 gennaio 2027, la giacenza attuale di 1000 mq non è sufficiente.

È necessario programmare un nuovo LOTTO di 1500 mq in posizione 10 del programma. La produzione di questo lotto sarebbe prevista per il 9 gennaio 2027, con un ritardo di 6 giorni rispetto alla data limite richiesta.
