**Scheda di lettura**: cerca_articoli_per_nome
**Tipo**: Lettura
**readOnlyHint**: true
**Passi**: UC1 3

### Descrizione
Restutuisce gli articoli il cui nome corrisponde al testo passato come parametro; se gli articoli sono più d'uno o nessuno, il modello chiede chiarimenti al Supervisore.

### Parametri in ingresso
| Nome | Tipo | Obbligatorio | Significato |
| --- | --- | --- | --- |
| testo | string | true | Le parole con cui il Supervisore indica l'articolo (serie, colore o tutti e due) |

### Parametri in uscita
| Nome | Tipo | Significato |
| --- | --- | --- |
| articoli | array di oggetti (codice_identificativo, nome_serie, nome_colore, formato) | Array degli articoli trovati |

#### Campi di ciascun articolo:
| Nome | Tipo | Significato |
| --- | --- | --- |
| codice_identificativo | string | Codice identificativo dell'articolo trovato |
| nome_serie | string | Nome della serie dell'articolo trovato |
| nome_colore | string | Nome del colore dell'articolo trovato |
| formato | string | Stringa contenente le informazioni sul formato |

### Effetti sui dati
- Legge: Articolo; Smalteria_Scheda; Pressa_Scheda
- Scrive: niente

### Errori
- Base dati non raggiungibile: il ciclo si ferma (F-09).
- Testo vuoto: parametri errati (F-10).

Un elenco vuoto o con più articoli non è un errore: è un risultato
normale, su cui il modello chiede chiarimenti (UC1 3a).

### Esempi
Richiesta:

```json
{ "name": "cerca_articoli_per_nome", "arguments": { "testo": "travertino giallo" } }
```

Risultato:

```json
{
  "articoli": [
    { "codice_identificativo": "ART-0012", "nome_serie": "Travertino", "nome_colore": "Giallo", "formato": "60x60" },
    { "codice_identificativo": "ART-0047", "nome_serie": "Travertino", "nome_colore": "Giallo", "formato": "30x60" }
  ]
}
```