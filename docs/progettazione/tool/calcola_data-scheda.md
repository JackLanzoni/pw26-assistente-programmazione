**Scheda di lettura**: calcola_data
**Tipo**: Calcolo
**readOnlyHint**: true
**Passi**: UC1 6, 6a; UC6 4, 6a1

### Descrizione
Calcola la data prevista di fine produzione ed eventualmente il ritardo.

### Parametri in ingresso
| Nome | Tipo | Obbligatorio | Significato |
| --- | --- | --- | --- |
| codice_ordine | string oppure null | true | Codice dell'ordine |
| codice_identificativo | string oppure null | true | Codice dell'articolo |
| data_limite | string oppure null | true | Data limite dell'ordine |
| quantita | number oppure null | true | Quantità dell'ordine |
| data | string oppure null | true | Data e ora in cui la linea si libera per l'ordine; se null, si ricava dalla coda degli ordini precedenti, a partire da adesso |

### Parametri in uscita
| data_prevista | string | Data e ora di fine prevista |
| ritardo | number | Ritardo rispetto alla data limite in giorni; 0 se l'ordine è in orario, null se l'ordine non ha data limite |

### Effetti sui dati
- Legge: Articolo; Programma_Produzione
- Scrive: niente

### Errori
- Base dati non raggiungibile: esecuzione del tool fallita (F-09).
- `codice_ordine` o `codice_identificativo` inesistente: parametro errato (F-10).
- `codice_ordine` null senza `codice_identificativo` o senza `quantita`: parametro errato (F-10).
- `quantita` minore o uguale a zero: parametro errato (F-10).
- `data_limite` o `data` in un formato non valido: parametro errato (F-10).

Non è un errore un ordine in ritardo: il tool restituisce i giorni di ritardo e il modello li segnala nella proposta.

### Esempi
**LOTTO nuovo, in orario (UC1 6)**

Richiesta:
```json
{
  "codice_ordine": null,
  "codice_identificativo": "ART-0012",
  "data_limite": "2027-01-20",
  "quantita": 800,
  "data": null
}
```
Risposta:
```json
{
  "data_prevista": "2027-01-19 14:30",
  "ritardo": 0
}
```

**Nuova data limite di un ordine a programma, in ritardo (UC6 4a)**

Richiesta:
```json
{
  "codice_ordine": "ORD-0017",
  "codice_identificativo": null,
  "data_limite": "2027-01-15",
  "quantita": null,
  "data": null
}
```
Risposta:
```json
{
  "data_prevista": "2027-01-18 09:00",
  "ritardo": 3
}
```
