**Scheda di lettura**: leggi_articolo
**Tipo**: Lettura
**readOnlyHint**: true
**Passi**: UC1 4; UC6 2

### Descrizione
Legge la situazione giacenza e ordini di un articolo.

### Parametri in ingresso
| Nome | Tipo | Obbligatorio | Significato |
| --- | --- | --- | --- |
codice_identificativo | string | sì | Codice dell'articolo, restituito da cerca_articoli_per_nome |

### Parametri in uscita
| Nome | Tipo | Significato |
| --- | --- | --- |
| codice_identificativo | string | Codice dell'articolo |
| nome_serie | string | Nome della serie |
| nome_colore | string | Nome del colore |
| formato | string | Formato, per esempio "60x60" |
| giacenza_mq | number | Giacenza in magazzino, in mq |
| giacenza_minima_mq | number | Giacenza minima, in mq |
| ordini | array di oggetti | Ordini a programma dell'articolo, nell'ordine della sequenza |

#### Campi di ciascun ordine:
| Nome | Tipo | Significato |
| --- | --- | --- |
| codice_ordine | string | Codice dell'ordine |
| tipo_ordine | string | LOTTO o ROTAZIONE |
| data_limite | string (data) oppure null | Data limite; null per una ROTAZIONE |
| posizione_programma | integer | Posizione nel programma |
| quantita | number | Quantità da produrre, in mq |

### Effetti sui dati
- Legge: Articolo; Programma_Produzione; Magazzino
- Scrive: niente

### Errori
- Base dati non raggiungibile: il ciclo si ferma (F-09).
- Codice mancante o vuoto: parametri errati (F-10).
- Codice inesistente: parametri errati (F-10). Il codice deve venire da
  `cerca_articoli_per_nome`, quindi un codice che non esiste vuol dire
  che il modello l'ha inventato o copiato male.

Un articolo senza ordini a programma non è un errore: `ordini` è un elenco vuoto.

### Esempi
Richiesta:
```json
{ "name": "leggi_articolo", "arguments": { "codice_identificativo": "ART-0012" } }
```

Risultato:
```json
{
  "codice_identificativo": "ART-0012",
  "nome_serie": "Travertino",
  "nome_colore": "Giallo",
  "formato": "60x60",
  "giacenza_mq": 420.0,
  "giacenza_minima_mq": 600.0,
  "ordini": [
    { "codice_ordine": "ORD-0458", "tipo_ordine": "LOTTO", "data_limite": "2027-01-15",
      "posizione_programma": 4, "quantita": 950.5 },
    { "codice_ordine": "ORD-0466", "tipo_ordine": "ROTAZIONE", "data_limite": null,
      "posizione_programma": 9, "quantita": 1500.0 }
  ]
}
```