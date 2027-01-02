**Scheda di lettura**: leggi_articolo
**Tipo**: Lettura
**readOnlyHint**: true
**Passi**: UC1 4

### Descrizione
Legge la giacenza di un articolo e i suoi ordini a programma.

Testo che legge il modello:

> Legge giacenza, giacenza minima e ordini a programma di un articolo, in metri quadri. Il codice si ottiene con cerca_articoli_per_nome.

### Parametri in ingresso
| Nome | Tipo | Obbligatorio | Significato |
| --- | --- | --- | --- |
| codice_articolo | string | sì | Codice dell'articolo, restituito da `cerca_articoli_per_nome` |

### Parametri in uscita
| Nome | Tipo | Significato |
| --- | --- | --- |
| codice_articolo | string | Codice dell'articolo |
| nome_serie | string | Nome della serie |
| nome_colore | string | Nome del colore |
| larghezza_mm | integer | Larghezza della piastrella, in millimetri |
| lunghezza_mm | integer | Lunghezza della piastrella, in millimetri |
| giacenza_mq | integer | Giacenza in magazzino, in mq |
| giacenza_minima_mq | integer | Giacenza minima, in mq |
| ordini | array di oggetti | Ordini a programma dell'articolo, nell'ordine della sequenza |

#### Campi di ciascun ordine
| Nome | Tipo | Significato |
| --- | --- | --- |
| codice_ordine | string | Codice dell'ordine |
| tipo_ordine | string | LOTTO o ROTAZIONE |
| data_limite | string (data) oppure null | Data limite; null per una ROTAZIONE |
| posizione_programma | integer | Posizione nel programma |
| quantita_mq | integer | Quantità da produrre, in mq |

### Effetti sui dati
- Legge: Magazzino; Programma_Produzione; Ordine; Articolo; Pressa_Scheda; Tampone; Formato; Smalteria_Scheda; Applicazione
- Scrive: niente

### Errori
Ogni errore ferma il ciclo agentico e il messaggio arriva al Supervisore. Il server mette davanti `Error executing tool` e il nome del tool.

| Situazione | Requisito | Messaggio |
| --- | --- | --- |
| Base dati non raggiungibile | F-09 | `La base dati non risponde` |
| `codice_articolo` inesistente | F-10 | `Parametri errati: l'articolo ART-999 non esiste` |
| Parametro mancante, o di tipo sbagliato | F-10 | testo in inglese della libreria che controlla lo schema |

Un parametro non previsto non è un errore: il server lo ignora.

Non è un errore un articolo senza ordini a programma: `ordini` è un elenco vuoto.

### Esempi
Gli esempi sono risposte vere del server, sulla base dati dimostrativa creata il 2/1/2027.

**Articolo sotto la giacenza minima, con due ordini a programma (UC1 4)**

Richiesta:
```json
{"codice_articolo": "ART-004"}
```
Risultato:
```json
{
  "codice_articolo": "ART-004",
  "nome_serie": "Marmo",
  "nome_colore": "Blu",
  "larghezza_mm": 200,
  "lunghezza_mm": 500,
  "giacenza_mq": 200,
  "giacenza_minima_mq": 1000,
  "ordini": [
    {"codice_ordine": "ORD-004", "tipo_ordine": "LOTTO", "data_limite": "2027-01-20", "posizione_programma": 4, "quantita_mq": 1500},
    {"codice_ordine": "ORD-010", "tipo_ordine": "ROTAZIONE", "data_limite": null, "posizione_programma": 10, "quantita_mq": 2400}
  ]
}
```

### Sviluppi futuri
Serve anche a UC6 (2), per trovare l'ordine di cui cambiare la data limite.
