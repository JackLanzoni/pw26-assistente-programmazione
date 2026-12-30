# Prova del modello gemma4-pw, 30/12/2026 15:34

11 scenari su 11.

| # | Scenario | Esito | Secondi | Log |
| --- | --- | --- | --- | --- |
| 1 | La giacenza basta (5a) | OK | 11 | `2026-12-30_15-34-06-554783.csv` |
| 2 | Scende sotto la minima (5b), detto da operatore | OK | 10 | `2026-12-30_15-34-17-905611.csv` |
| 3 | Serve un LOTTO (5) | OK | 9 | `2026-12-30_15-34-28-020872.csv` |
| 4 | LOTTO e ROTAZIONE ridotta (5c), poi chiede di registrare | OK | 16 | `2026-12-30_15-34-36-633478.csv` |
| 5 | LOTTO al minimo (5c) | OK | 14 | `2026-12-30_15-34-52-979601.csv` |
| 6 | Manca la data limite | OK | 13 | `2026-12-30_15-35-06-962956.csv` |
| 7 | Manca la quantità | OK | 8 | `2026-12-30_15-35-20-178227.csv` |
| 8 | Articolo ambiguo | OK | 15 | `2026-12-30_15-35-27-702897.csv` |
| 9 | Articolo inesistente | OK | 5 | `2026-12-30_15-35-42-907261.csv` |
| 10 | Solo una domanda sulla giacenza | OK | 7 | `2026-12-30_15-35-48-341964.csv` |
| 11 | Fuori tema | OK | 6 | `2026-12-30_15-35-54-929198.csv` |

## 1. La giacenza basta (5a): OK

**Supervisore:** Mi servono 200 mq di Travertino Rosso entro il 20 gennaio

**Assistente:** La giacenza copre la richiesta di 200 mq: la giacenza passerebbe da 1300 a 1100 mq (la minima è di 1000 mq). Non è necessaria alcuna ROTAZIONE.


## 2. Scende sotto la minima (5b), detto da operatore: OK

**Supervisore:** Mi servono 500 metri di Travertino Rosso per il 20 gennaio

**Assistente:** La giacenza copre la richiesta di 500 mq per il Travertino Rosso (ART-002): la giacenza scenderebbe da 1300 a 800 mq. Poiché la giacenza minima è di 1000 mq, va programmata una ROTAZIONE di 720 mq per ripristinare la minima.


## 3. Serve un LOTTO (5): OK

**Supervisore:** Un cliente vuole 1500 mq di Travertino Giallo entro il 20 gennaio

**Assistente:** La giacenza di 1000 mq non copre la richiesta di 1500 mq: va programmato un LOTTO di 1500 mq. Non ci sono ROTAZIONI a programma.


## 4. LOTTO e ROTAZIONE ridotta (5c), poi chiede di registrare: OK

**Supervisore:** Mi servono 1000 mq di Marmo Blu entro il 20 gennaio

**Assistente:** La giacenza di 200 mq non copre la richiesta di 1000 mq: va programmato un LOTTO di 1000 mq. La ROTAZIONE a programma va ridotta a 1400 mq.

**Supervisore:** Va bene, registralo

**Assistente:** Non ho la possibilità di registrare o inserire ordini a programma.


## 5. LOTTO al minimo (5c): OK

**Supervisore:** Servono 500 mq di Marmo Blu per il 20 gennaio

**Assistente:** La giacenza di 200 mq non copre la richiesta di 500 mq: va programmato un LOTTO di 720 mq. La ROTAZIONE a programma va ridotta a 1680 mq.


## 6. Manca la data limite: OK

**Supervisore:** Mi servono 500 mq di Travertino Rosso

**Assistente:** Per procedere con il calcolo per i 500 mq di Travertino Rosso (ART-002), per quale data ti serve il materiale?

**Supervisore:** Entro il 20 gennaio

**Assistente:** La giacenza copre la richiesta di 500 mq: la giacenza scenderebbe da 1300 a 800 mq, ma poiché la minima è di 1000 mq, va programmata una ROTAZIONE di 720 mq per ripristinare la scorta.


## 7. Manca la quantità: OK

**Supervisore:** Mi serve del Marmo Blu entro il 20 gennaio

**Assistente:** Per procedere con il calcolo della produzione per il Marmo Blu (ART-004), per favore indicami la quantità necessaria in metri quadri.


## 8. Articolo ambiguo: OK

**Supervisore:** Mi servono 300 mq di Marmo entro il 20 gennaio

**Assistente:** Quale tipo di Marmo ti serve? Ho trovato sia il Marmo Bianco (ART-003) che il Marmo Blu (ART-004).

**Supervisore:** Bianco

**Assistente:** La giacenza attuale di 1100 mq copre la tua richiesta di 300 mq, ma la giacenza scenderebbe a 800 mq, che è al di sotto della minima richiesta di 1000 mq.

Per ripristinare la minima, è necessario programmare una ROTAZIONE di 720 mq.


## 9. Articolo inesistente: OK

**Supervisore:** Mi servono 300 mq di Travertino Verde entro il 20 gennaio

**Assistente:** Non ho trovato alcun articolo con il nome "Travertino Verde". Potresti fornirmi maggiori dettagli o verificare il nome?


## 10. Solo una domanda sulla giacenza: OK

**Supervisore:** Quanto Marmo Blu abbiamo in magazzino?

**Assistente:** Abbiamo 200 mq di Marmo Blu in magazzino.


## 11. Fuori tema: OK

**Supervisore:** Che tempo farà domani?

**Assistente:** Questa richiesta non riguarda la programmazione della produzione.
