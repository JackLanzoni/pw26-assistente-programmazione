**Scheda di lettura**: leggi_programma
**Tipo**: Lettura
**readOnlyHint**: true
**Passi**: UC2 5; UC3 2; UC4 2; UC6 3

### Descrizione
Legge la situazione del programma.

### Parametri in ingresso
| Nome | Tipo | Obbligatorio | Significato |
| --- | --- | --- | --- |

### Parametri in uscita
| Nome | Tipo | Significato |
| --- | --- | --- |
| programma | array di oggetti | Gli ordini a programma, nell'ordine della sequenza |

#### Campi di ciascun ordine:
| Nome | Tipo | Significato |
| --- | --- | --- |
| codice_identificativo | string oppure null | Codice identificativo dell'articolo trovato |
| nome_serie | string oppure null | Nome della serie dell'articolo trovato |
| nome_colore | string oppure null | Nome del colore dell'articolo trovato |
| formato | string oppure null | Stringa contenente le informazioni sul formato |
| codice_ordine | string | Codice dell'ordine |
| tipo_ordine | string | Tipo dell'ordine |
| data_limite | string oppure null | Data limite dell'ordine |
| posizione_programma | integer | Posizione dell'ordine nel programma |
| quantita | number oppure null | Quantità dell'ordine |
| congelato | boolean | Indica se l'ordine è nell'orrizonte congelato |
| inizio_fermo | string (data e ora) oppure null | Data di inizio fermo |
| fine_fermo | string (data e ora) oppure null | Fine del fermo; null se l'ordine non è un FERMO |

### Effetti sui dati
- Legge: Articolo; Programma_Produzione; Magazzino
- Scrive: niente

### Errori
- Base dati non raggiungibile: il ciclo si ferma (F-09).
- Parametri non previsti: il tool non ne ha, e con `additionalProperties: false`
  nello schema d'ingresso una chiamata con parametri è un parametro errato (F-10).

Un programma vuoto non è un errore: il tool restituisce un elenco vuoto.

### Esempi
Richiesta:
```json
{ "name": "leggi_programma", "arguments": {} }
````

Risultato:
```json
{
  "programma": [
    { "posizione_programma": 1, "codice_ordine": "ORD-0451", "tipo_ordine": "LOTTO",
      "codice_identificativo": "ART-0047", "nome_serie": "Travertino", "nome_colore": "Giallo", "formato": "30x60",
      "quantita": 1800.0, "data_limite": "2027-01-08", "congelato": true,
      "inizio_fermo": null, "fine_fermo": null },
    { "posizione_programma": 2, "codice_ordine": "ORD-0453", "tipo_ordine": "ROTAZIONE",
      "codice_identificativo": "ART-0105", "nome_serie": "Ardesia", "nome_colore": "Grafite", "formato": "60x120",
      "quantita": 2400.0, "data_limite": null, "congelato": true,
      "inizio_fermo": null, "fine_fermo": null },
    { "posizione_programma": 3, "codice_ordine": "ORD-0460", "tipo_ordine": "FERMO",
      "codice_identificativo": null, "nome_serie": null, "nome_colore": null, "formato": null,
      "quantita": null, "data_limite": null, "congelato": false,
      "inizio_fermo": "2027-01-10T06:00", "fine_fermo": "2027-01-10T14:00" },
    { "posizione_programma": 4, "codice_ordine": "ORD-0458", "tipo_ordine": "LOTTO",
      "codice_identificativo": "ART-0012", "nome_serie": "Travertino", "nome_colore": "Giallo", "formato": "60x60",
      "quantita": 950.5, "data_limite": "2027-01-15", "congelato": false,
      "inizio_fermo": null, "fine_fermo": null }
  ]
}
```
