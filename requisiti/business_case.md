# Business case
## 1. Dichiarazione del problema
La compilazione del programma di produzione nell'industria ceramica rappresenta una delle attività più strategiche e delicate. Coinvolge:
- il reparto **Commerciale**, che si occupa di gestire le richieste del cliente circa i tempi di consegna;
- il reparto **Produzione**, che deve produrre il materiale necessario ottimizzando l'allestimento e il funzionamento dell'impianto produttivo;
- il **Supervisore** della programmazione, che deve mediare tra le parti, spesso con lunghe elaborazioni del programma e ripetute interazioni tra i due reparti. 

L'organizzazione del programma di produzione deve quindi tenere conto di tutti questi fattori:
- *date di consegna*;
- *tempo di fermo macchina* necessario per cambiare l'allestimento dell'impianto produttivo;
- *tempo di produzione* necessario;
- *giacenza* di materiale in magazzino per i futuri ordini.

L'obiettivo è quello di ridurre il carico di lavoro del Supervisore, aumentando la velocità di risposta e modifica del programma alle varie esigenze, anticipando le richieste di efficientamento della produzione con il risultato di un miglioramento della qualità del  programma e della sua aderenza alle richieste delle varie parti.
Per il Supervisore, l'agente AI rappresenta una soluzione perché, a differenza di un software di schedulazione o di una maschera di inserimento, può interpretare le richieste del Supervisore e fornire una risposta adatta allo scenario che si va componendo mano a mano che le richieste si sommano grazie al differente ordine di utilizzo dei tool.

## 2. Grandezze
La grandezza più facilmente misurabile riguarda il *numero di revisioni manuali* del programma e quindi indirettamente il tempo di risposta del Supervisore.<br>
Il *tempo* necessario al Supervisore per valutare e modificare il programma in modo da rispondere alle esigenze delle parti è un'altra grandezza da considerare.
Per quanto riguarda la qualità del programma, è ipotizzabile una diminuzione di *interazioni* tra il Supervisore e le parti per definire il programma, in quanto è ipotizabile che le capacità di interpretazione dell'agente AI permettano di selezionare e utilizzare il tool più adatto per ogni esigenza, adattando di volta in volta l'ordine con cui vengono utilizzati.

## 3. Ipotesi sul processo attuale

Definizioni:
- *variazione*: un evento che richiede di modificare il programma; qui, una richiesta di materiale del Commerciale;
- *revisione*: una versione del programma che il Supervisore deve valutare, chiunque l'abbia prodotta;
- *interazione*: una comunicazione tra persone.

### 3.1 Volume

| Ipotesi | Unità | Valore | Origine |
| --- | --- | ---: | --- |
| Richieste di materiale dal Commerciale | richieste al giorno | 40 | Ipotesi di progetto per l'impresa fittizia |

Il volume comprende solo le richieste di materiale (UC1). I problemi della Produzione (UC2) sono esclusi e i cambi di data (UC6) sono considerati come richieste di materiale; per questo il beneficio calcolato è solo una stima prudente.

### 3.2 Processo ideale

Nel modello ideale ogni richiesta viene gestita da sola, con il ciclo completo di revisioni e interazioni.

| Grandezza | Unità | Oggi | Con l'agente | Fonte del valore di oggi | Origine del valore con l'agente |
| --- | --- | ---: | ---: | --- | --- |
| Revisioni del programma | revisioni per richiesta | 3 | 1/*p* | Caso tipico dal diagramma di sequenza del processo attuale | Misurata nei test: *p* è la quota di proposte corrette al primo tentativo |
| Tempo di valutazione e modifica | minuti per revisione | 20 | 5 | Stima prudente di settore | Ipotesi: lettura e verifica della proposta |
| Durata dell'esecuzione dell'agente | minuti per richiesta | — | *t* | — | Misurata nei test |
| Interazioni tra Supervisore e parti | interazioni per richiesta | 5 | 3 | Caso tipico dal diagramma di sequenza del processo attuale | Ipotesi: restano richiesta, proposta di data e accettazione |

Composizione dei valori di oggi:
- **Revisioni (3):** inserimento del nuovo ordine (Supervisore), emendamento per ridurre i cambi di allestimento (Produzione), controemendamento per rispettare le date (Supervisore).
- **Tempo (20 minuti):** 5 per verificare la scheda del prodotto da inserire, 5 per verificare le date di consegna, 10 per verificare che non ci siano incongruenze per la produzione.
- **Interazioni (5):** richiesta dell'articolo (Commerciale → Supervisore), segnalazione della modifica (Produzione → Supervisore), comunicazione del programma aggiornato (Supervisore → Produzione), proposta della data (Supervisore → Commerciale), accettazione (Commerciale → Supervisore).

Con il volume del punto 3.1, il ciclo ideale richiede 40 × 3 × 20 = 2400 minuti al giorno, cioè 40 ore di lavoro: oggi non è realizzabile.

### 3.3 Processo reale

Poiché il ciclo ideale non è realizzabile in questo contesto, oggi le richieste vengono raccolte in blocchi di dimensione variabile e inserite in coda al programma in ordine di arrivo (FIFO). Successivamente, il Supervisore prova poi a ottimizzare la sequenza, ma il programma viene spesso controemendato perché le date richieste non sono più rispettate, anche nell'orizzonte congelato. Questi scostamenti dal modello ideale sono gli attriti del processo reale.
Di seguito, si riporta una tabella con gli attriti stima di settore per l'impresa fittizia, che si basa su dati verosimili.

| Attrito | Unità | Oggi | Con l'agente | Origine del valore con l'agente |
| --- | --- | ---: | ---: | --- |
| Richieste gestite insieme | richieste per blocco | 6-8 | 1 | Le richieste entrano in coda e il Supervisore decide su una proposta alla volta |
| Blocchi | blocchi al giorno | 5-7 | 40 | Una proposta per richiesta |
| Programmi controemendati perché le date saltano | % degli ordini inseriti | circa 15% | da misurare | Misurata nei test: proposte che non rispettano le date |
| Modifiche nell'orizzonte congelato | % delle voci dell'orizzonte congelato | circa il 20% | 0 senza autorizzazione | UC3 lascia invariato l'orizzonte congelato; UC2 lo modifica solo con l'autorizzazione del Supervisore |

È importante sottolineare che sia gli emendamenti produttivi che le modifiche nell'orizzonte congelato non tengono conto dell'imponderabile come problemi paralizzanti della produzione per guasti o mancanza di semilavorati.

## 4. Formula dell'impatto e costo di esercizio

L'impatto ha due parti che non si sommano: la 4.1 confronta l'agente con il processo ideale, la 4.2 con il processo reale. Sommarle conterebbe due volte i controemendamenti, che sono sia una delle tre revisioni del ciclo ideale sia un attrito del processo reale.

### 4.1 Capacità: il ciclo ideale diventa realizzabile

| Simbolo | Significato | Valore | Origine |
| --- | --- | ---: | --- |
| N | Richieste al giorno | 40 | Punto 3.1 |
| H | Minuti al giorno dedicati alla programmazione | 480 | Ipotesi: una giornata di 8 ore |
| m_oggi | Minuti per revisione oggi | 20 | Punto 3.2 |
| m_ag | Minuti per proposta con l'agente | 5 | Punto 3.2 |
| p | Quota di proposte corrette al primo tentativo | da misurare | Test |
| t | Durata dell'esecuzione dell'agente, in minuti per richiesta | da misurare | Test |

- Tempo per richiesta oggi: `T_oggi = 3 × m_oggi = 60 minuti`
- Tempo per richiesta con l'agente: `T_ag = m_ag / p + t = 5/p + t`
- Carico giornaliero: oggi `N × T_oggi = 2400 minuti`; con l'agente `N × T_ag = 40 × (5/p + t)`
- Rapporto di capacità: `K = T_oggi / T_ag`
- Interazioni al giorno: oggi `40 × 5 = 200`, con l'agente `40 × 3 = 120`

Il ciclo ideale è realizzabile se `N × T_ag ≤ H`, cioè `5/p + t ≤ 12 minuti` per richiesta. Ne segue una soglia per la qualità dell'agente: `p ≥ 5 / (12 − t)`. Con t = 1 minuto, per esempio, servono almeno 46 proposte su 100 corrette al primo tentativo.

Il numero medio di proposte da valutare, 1/p, vale se ogni proposta ha la stessa probabilità p di essere corretta, indipendentemente dalle precedenti.

### 4.2 Qualità: attriti evitati rispetto al processo reale

| Indicatore | Formula | Oggi | Con l'agente |
| --- | --- | ---: | ---: |
| Ordini controemendati al giorno | N × q | 40 × 0,15 = 6 | 40 × q_ag |
| Voci dell'orizzonte congelato modificate | f | 20% | 0 senza autorizzazione |

q_ag è la quota di proposte che non rispettano le date, misurata nei test.

Ogni controemendamento costa una revisione, quindi il tempo di rilavorazione evitato è:

`ΔM = N × (q_oggi − q_ag) × m_oggi` minuti al giorno, al massimo 40 × 0,15 × 20 = 120 minuti se q_ag = 0.

Le modifiche nell'orizzonte congelato restano un indicatore senza valore in euro: per tradurle servirebbe il costo di un minuto di linea ferma.

### 4.3 Costo di esercizio

Il log registra per ogni scenario i token consumati e la durata dell'esecuzione.

- Modello via API: `c = token_in × prezzo_in + token_out × prezzo_out` per richiesta, con il listino del fornitore alla data dei test.
- Modello locale: `c = P × (t / 60) × prezzo_kWh` per richiesta, dove P è la potenza assorbita durante l'inferenza in kW, da misurare.
- Costo giornaliero: `C = N × c`.

Hardware, sviluppo e manutenzione non sono costi di esercizio e restano fuori dal calcolo: sono dichiarati tra i limiti.

### 4.4 Costo orario di pareggio

`s* = C / (ΔM / 60)` euro all'ora.

L'agente conviene se un'ora di lavoro del Supervisore costa più di s*. Il calcolo traduce in euro solo la rilavorazione evitata (4.2); la capacità (4.1) e l'orizzonte congelato restano fuori, quindi la stima è prudente. Se q_ag ≥ q_oggi, ΔM non è positivo e il pareggio non esiste: è un esito possibile, e va riportato.

### 4.5 Valori da misurare nei test

- p, quota di proposte corrette al primo tentativo;
- t, durata dell'esecuzione per richiesta;
- q_ag, quota di proposte che non rispettano le date;
- token consumati per scenario, oppure la potenza P se il modello gira in locale.