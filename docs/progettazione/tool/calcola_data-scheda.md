**Scheda di calcolo**: calcola_data
**Tipo**: Calcolo
**readOnlyHint**: true
**Passi**: UC1 6, 6a

### Descrizione
Calcola quando finirebbe la produzione di un LOTTO nuovo e con quanti giorni di ritardo sulla data limite: 0 vuol dire in orario. Va chiamato dopo `calcola_produzione_articolo` quando tra gli ordini c'è un LOTTO, con la quantità di quel LOTTO e la stessa data limite. Non va chiamato se la giacenza copre la richiesta, né per una ROTAZIONE.

Testo che legge il modello:

> Calcola quando finirebbe la produzione di un LOTTO nuovo e con quanti giorni di ritardo sulla data limite: 0 vuol dire in orario. Chiamalo sempre dopo calcola_produzione_articolo quando tra gli ordini c'è un LOTTO, con la quantità di quel LOTTO e la stessa data limite, prima di rispondere. Non chiamarlo se la giacenza copre la richiesta, né per una ROTAZIONE. Nella risposta riporta sempre la data prevista e l'eventuale ritardo. Non modifica i dati: il LOTTO non è ancora a programma.

### Parametri in ingresso
| Nome | Tipo | Obbligatorio | Significato |
| --- | --- | --- | --- |
| codice_articolo | string | true | Codice dell'articolo |
| quantita_mq | integer | true | Quantità del LOTTO, in mq; se è minore del lotto minimo, il calcolo usa il lotto minimo |
| data_limite | string (data) | true | Data limite del LOTTO, nel formato AAAA-MM-GG |

### Parametri in uscita
| Nome | Tipo | Significato |
| --- | --- | --- |
| data_prevista | string (data e ora) | Fine prevista della produzione, nel formato AAAA-MM-GG HH:MM |
| ritardo | integer | Giorni di ritardo sulla data limite; 0 se la produzione finisce entro quel giorno |

### Regole di calcolo
- Il LOTTO va in fondo al programma, prima delle ROTAZIONI in coda che non sono nell'orizzonte congelato: è la stessa posizione data da `calcola_produzione_articolo`.
- Il calcolo parte dal momento della chiamata e somma, lungo la sequenza, produzione e cambi sul calendario dello scenario in vigore.
- Il primo ordine del programma si conta per intero, perché la base dati non dice quanto ne è già stato prodotto.

### Effetti sui dati
- Legge: Articolo; Pressa_Scheda; Smalteria_Scheda; Tampone; Formato; Applicazione; Ordine; Programma_Produzione; Tempi_Standard; Scenario_produttivo; Giorno_lavorativo; Giorno_festivo
- Scrive: niente

### Errori
- Base dati non raggiungibile: esecuzione del tool fallita (F-09).
- Nessuno scenario produttivo in vigore: esecuzione del tool fallita (F-09).
- `codice_articolo` inesistente: parametro errato (F-10).
- `quantita_mq` minore o uguale a zero: parametro errato (F-10).
- `data_limite` che non è una data valida nel formato AAAA-MM-GG: parametro errato (F-10).
- `data_limite` precedente alla data odierna: parametro errato (F-10).

Non è un errore un LOTTO in ritardo: il tool restituisce i giorni di ritardo e il modello li segnala nella risposta.

### Esempi
Gli esempi usano la base dati dimostrativa, con la chiamata fatta il 31/12/2026 alle 10:00.

**LOTTO nuovo, in orario (UC1 6)**

Richiesta:
```json
{
  "codice_articolo": "ART-004",
  "quantita_mq": 1000,
  "data_limite": "2027-01-20"
}
```
Risposta:
```json
{
  "data_prevista": "2027-01-08 19:25",
  "ritardo": 0
}
```

**LOTTO nuovo, in ritardo (UC1 6a)**

Richiesta:
```json
{
  "codice_articolo": "ART-001",
  "quantita_mq": 1500,
  "data_limite": "2027-01-03"
}
```
Risposta:
```json
{
  "data_prevista": "2027-01-08 23:35",
  "ritardo": 5
}
```

### Sviluppi futuri
UC6 (4, 4a, 6a1) chiede la fine prevista di un ordine già a programma con una data limite nuova. Cambierà la preparazione della sequenza, cioè la data limite dell'ordine al posto dell'inserimento di un LOTTO; il calcolo della fine e del ritardo resta lo stesso.
