**Scheda di lettura**: cerca_articoli_per_risorsa
**Tipo**: Lettura
**readOnlyHint**: true
**Passi**: UC2 3, 4

### Descrizione
Cerca le risorse il cui nome corrisponde alle parole indicate e, per
ciascuna, restituisce gli articoli le cui schede la usano e i loro
ordini a programma. Se le risorse trovate sono più d'una o nessuna,
chiedi chiarimenti al Supervisore.

### Parametri in ingresso
| Nome | Tipo | Obbligatorio | Significato |
| --- | --- | --- | --- |
| risorse | string | true | Le parole con cui il Supervisore indica la risorsa(tampone, terra, tipo_engobbio, tipo_smalto) |

### Parametri in uscita
| Nome | Tipo | Significato |
| --- | --- | --- |
| risorse | array di oggetti | Le risorse il cui nome corrisponde: più d'una se il testo è ambiguo, nessuna se non corrisponde niente |

#### Campi di ciascuna risorsa:

| Nome | Tipo | Significato |
| --- | --- | --- |
| tipo | string | Tipo della risorsa: tampone, terra, tipo di engobbio, tipo di smalto |
| codice_identificativo | string | Codice della risorsa |
| nome | string | Nome della risorsa |
| articoli | array di oggetti | Articoli le cui schede usano la risorsa |
| ordini | array di oggetti | Ordini a programma di quegli articoli |

#### Campi di ciascun articolo: come in `cerca_articoli_per_nome`
(codice_identificativo, nome_serie, nome_colore, formato).

#### Campi di ciascun ordine:

| Nome | Tipo | Significato |
| --- | --- | --- |
| codice_ordine | string | Codice dell'ordine |
| codice_articolo | string | Codice dell'articolo dell'ordine |
| data_limite | string (data) | Data limite dell'ordine |

### Effetti sui dati
- Legge: Articolo; Smalteria_Scheda; Pressa_Scheda; Tampone; Terra; Smalto; Ordine
- Scrive: niente

### Errori
- Base dati non raggiungibile: il ciclo si ferma (F-09).
- Testo vuoto: parametri errati (F-10).

Un elenco di risorse vuoto o con più risorse non è un errore: è un
risultato normale, su cui il modello chiede chiarimenti (UC2 3a).
Molti articoli e ordini per la stessa risorsa sono il risultato atteso.

### Esempi
Richiesta:

```json
{ "name": "cerca_articoli_per_risorsa", "arguments": { "risorse": "tampone rilievo pietra" } }
```

Risultato:

```json
{
  "risorse": [
    {
      "tipo": "tampone",
      "codice_identificativo": "TMP-0031",
      "nome": "Rilievo pietra 60x60",
      "articoli": [ { "codice_identificativo": "ART-0012", "nome_serie": "Travertino", "nome_colore": "Giallo", "formato": "60x60" } ],
      "ordini": [ { "codice_ordine": "ORD-0458", "codice_articolo": "ART-0012", "data_limite": "2027-01-15" } ]
    }
  ]
}
```