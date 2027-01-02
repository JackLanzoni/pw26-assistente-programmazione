**Scheda di lettura**: cerca_articoli_per_nome
**Tipo**: Lettura
**readOnlyHint**: true
**Passi**: UC1 3, 3a

### Descrizione
Restituisce gli articoli il cui nome contiene tutte le parole del testo, in qualunque ordine e senza distinguere maiuscole e minuscole. Cerca nella serie e nel colore, non nel formato. Se gli articoli sono più d'uno o nessuno, il modello chiede chiarimenti al Supervisore.

Testo che legge il modello:

> Cerca gli articoli il cui nome corrisponde alle parole usate dal Supervisore (serie, colore o tutti e due). Se non ne trova uno solo, chiedi chiarimenti: non scegliere tu.

### Parametri in ingresso
| Nome | Tipo | Obbligatorio | Significato |
| --- | --- | --- | --- |
| testo | string | sì | Le parole con cui il Supervisore indica l'articolo: serie, colore o tutti e due |

### Parametri in uscita
| Nome | Tipo | Significato |
| --- | --- | --- |
| articoli | array di oggetti | Gli articoli trovati, in ordine di codice |

#### Campi di ciascun articolo
| Nome | Tipo | Significato |
| --- | --- | --- |
| codice_articolo | string | Codice dell'articolo |
| nome_serie | string | Nome della serie |
| nome_colore | string | Nome del colore |
| larghezza_mm | integer | Larghezza della piastrella, in millimetri |
| lunghezza_mm | integer | Lunghezza della piastrella, in millimetri |

### Effetti sui dati
- Legge: Articolo; Pressa_Scheda; Tampone; Formato
- Scrive: niente

### Errori
Ogni errore ferma il ciclo agentico e il messaggio arriva al Supervisore. Il server mette davanti `Error executing tool` e il nome del tool.

| Situazione | Requisito | Messaggio |
| --- | --- | --- |
| Base dati non raggiungibile | F-09 | `La base dati non risponde` |
| Testo vuoto | F-10 | `Parametri errati: il testo da cercare è vuoto` |
| Parametro mancante, o di tipo sbagliato | F-10 | testo in inglese della libreria che controlla lo schema |

Un parametro non previsto non è un errore: il server lo ignora.

Non è un errore un elenco vuoto o con più articoli: è un risultato normale, su cui il modello chiede chiarimenti (UC1 3a).

### Esempi
Gli esempi sono risposte vere del server, sulla base dati dimostrativa creata il 2/1/2027.

**Un solo articolo (UC1 3)**

Richiesta:
```json
{"testo": "travertino rosso"}
```
Risultato:
```json
{
  "articoli": [
    {"codice_articolo": "ART-002", "nome_serie": "Travertino", "nome_colore": "Rosso", "larghezza_mm": 200, "lunghezza_mm": 500}
  ]
}
```

**Più articoli: il modello chiede quale (UC1 3a)**

Richiesta:
```json
{"testo": "marmo"}
```
Risultato:
```json
{
  "articoli": [
    {"codice_articolo": "ART-003", "nome_serie": "Marmo", "nome_colore": "Bianco", "larghezza_mm": 200, "lunghezza_mm": 500},
    {"codice_articolo": "ART-004", "nome_serie": "Marmo", "nome_colore": "Blu", "larghezza_mm": 200, "lunghezza_mm": 500}
  ]
}
```
