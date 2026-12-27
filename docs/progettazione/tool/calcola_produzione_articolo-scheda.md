**Scheda di lettura**: calcola_produzione_articolo
**Tipo**: calcolo
**readOnlyHint**: true
**Passi**: UC1 5, 5a, 5b, 5c

### Descrizione
Rileva la quantità di un articolo da produrre tenendo conto della giacenza: se essa è sufficiente, destina parte della giacenza all'ordine; se gestito l'ordine, la giacenza è inferiore al limite calcola la quantità da programmare come ROTAZIONE; se non c'è sufficiente giacenza calcola la quantità da programmare come LOTTO.

### Parametri in ingresso
| Nome | Tipo | Obbligatorio | Significato |
| --- | --- | --- | --- |
| codice_identificativo | string | true | Codice identificativo dell'articolo trovato |
| data_limite | string | true | Data limite dell'ordine |
| quantita | number | true | Quantità dell'ordine |

### Parametri in uscita
| Nome | Tipo | Significato |
| --- | --- | --- |
| azione | string | Messaggio che spiega se la giacenza copre l'ordine o se è necessario creare un ordine |
| codice_identificativo | string | Codice dell'articolo |
| nome_serie | string | Nome della serie |
| nome_colore | string | Nome del colore |
| formato | string | Formato, per esempio "60x60" |
| giacenza_mq | number | Giacenza aggiornata in magazzino dopo la gestione dell'ordine, in mq |
| ordini | array di oggetti | Ordini da inserire o da modificare; vuoto se non ce ne sono |

#### Campi di ciascun ordine:
| Nome | Tipo | Significato |
| --- | --- | --- |
| codice_ordine | string oppure null | Codice dell'ordine da modificare; null se è nuovo |
| tipo_ordine | string | LOTTO o ROTAZIONE |
| data_limite | string (data) oppure null | Data limite; null per una ROTAZIONE |
| posizione_programma | integer | Posizione nel programma |
| quantita | number | Quantità da produrre, in mq |

### Effetti sui dati
- Legge: Articolo;  Programma_Produzione; Magazzino
- Scrive: Niente

### Errori
- Base dati non raggiungibile: esecuzione del tool fallita (F-09).
- `codice_identificativo` inesistente: parametro errato (F-10).
- `quantita` minore o uguale a zero: parametro errato (F-10).
- `data_limite` che non è una data valida nel formato AAAA-MM-GG: parametro errato (F-10).
- `data_limite` precedente alla data odierna: parametro errato (F-10).

Non sono errori: la giacenza che non copre la richiesta e la ROTAZIONE nell'orizzonte congelato. Il tool restituisce un risultato normale e lo spiega in `azione`.

### Esempi
Negli esempi la giacenza minima dell'articolo è 500 mq e il lotto minimo è 600 mq.

Richiesta, uguale nei tre casi:
```json
{
  "codice_identificativo": "ART-0012",
  "data_limite": "2027-01-20",
  "quantita": 800
}
```

**La giacenza copre la richiesta (UC1 5a)**: giacenza di 1500 mq.
```json
{
  "azione": "La giacenza copre la richiesta di 800 mq: passa da 1500 a 700 mq e resta sopra la giacenza minima di 500 mq.",
  "codice_identificativo": "ART-0012",
  "nome_serie": "Serena",
  "nome_colore": "Grigio",
  "formato": "60x60",
  "giacenza_mq": 700,
  "ordini": []
}
```

**La giacenza copre la richiesta ma scende sotto la minima (UC1 5b)**: giacenza di 1000 mq, nessuna ROTAZIONE a programma.
```json
{
  "azione": "La giacenza copre la richiesta di 800 mq: passa da 1000 a 200 mq e scende sotto la giacenza minima di 500 mq. Per ripristinarla va inserita una ROTAZIONE di 600 mq, pari al lotto minimo.",
  "codice_identificativo": "ART-0012",
  "nome_serie": "Serena",
  "nome_colore": "Grigio",
  "formato": "60x60",
  "giacenza_mq": 200,
  "ordini": [
    {
      "codice_ordine": null,
      "tipo_ordine": "ROTAZIONE",
      "data_limite": null,
      "posizione_programma": 12,
      "quantita": 600
    }
  ]
}
```

**La ROTAZIONE a programma copre la richiesta (UC1 5c)**: giacenza di 200 mq, ROTAZIONE di 1000 mq.
```json
{
  "azione": "La giacenza di 200 mq non copre la richiesta di 800 mq, ma la ROTAZIONE a programma di 1000 mq sì: va inserito un LOTTO di 800 mq e la ROTAZIONE passa a 600 mq, pari al lotto minimo.",
  "codice_identificativo": "ART-0012",
  "nome_serie": "Serena",
  "nome_colore": "Grigio",
  "formato": "60x60",
  "giacenza_mq": 200,
  "ordini": [
    {
      "codice_ordine": null,
      "tipo_ordine": "LOTTO",
      "data_limite": "2027-01-20",
      "posizione_programma": 8,
      "quantita": 800
    },
    {
      "codice_ordine": "ORD-0042",
      "tipo_ordine": "ROTAZIONE",
      "data_limite": null,
      "posizione_programma": 10,
      "quantita": 600
    }
  ]
}
```
