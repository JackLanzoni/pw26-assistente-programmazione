**Scheda di lettura**: leggi_programma
**Tipo**: Lettura
**readOnlyHint**: true
**Passi**: UC4 2

### Descrizione
Legge il programma in vigore e calcola per ogni ordine la fine prevista, il ritardo e se è nell'orizzonte congelato. Una proposta in attesa non compare: il programma cambia solo con l'accettazione.

Testo che legge il modello:

> Elenca gli ordini in programma, in sequenza, esponendo i dettagli di produzione come dizionario. Non calcola il riempimento e non basta per dire se il programma è pieno.

### Parametri in ingresso
Nessuno.

### Parametri in uscita
| Nome | Tipo | Significato |
| --- | --- | --- |
| programma | array di oggetti | Gli ordini a programma, nell'ordine della sequenza |

#### Campi di ciascun ordine
| Nome | Tipo | Significato |
| --- | --- | --- |
| posizione_programma | integer | Posizione nel programma |
| codice_ordine | string | Codice dell'ordine |
| tipo_ordine | string | LOTTO, ROTAZIONE o FERMO |
| quantita_mq | integer | Quantità da produrre, in mq |
| data_limite | string (data) oppure null | Data limite; null per una ROTAZIONE o un FERMO |
| codice_articolo | string | Codice dell'articolo |
| nome_serie | string | Nome della serie |
| nome_colore | string | Nome del colore |
| larghezza_mm | integer | Larghezza della piastrella, in millimetri |
| lunghezza_mm | integer | Lunghezza della piastrella, in millimetri |
| data_prevista | string (data e ora) | Fine prevista della produzione |
| ritardo | integer oppure null | Giorni di ritardo sulla data limite; 0 in orario, null senza data limite |
| congelato | boolean | true se l'ordine comincia prima della fine dell'orizzonte congelato |

### Regole di calcolo
- La fine prevista parte dal momento della chiamata e somma, lungo la sequenza, produzione e cambi sul calendario dello scenario in vigore.
- Il primo ordine si conta per intero, perché la base dati non dice quanto ne è già stato prodotto.

### Effetti sui dati
- Legge: Programma_Produzione; Ordine; Articolo; Pressa_Scheda; Tampone; Formato; Smalteria_Scheda; Applicazione; Tempi_Standard; Scenario_produttivo; Giorno_lavorativo; Giorno_festivo
- Scrive: niente

### Errori
Ogni errore ferma il ciclo agentico e il messaggio arriva al Supervisore. Il server mette davanti `Error executing tool` e il nome del tool.

| Situazione | Requisito | Messaggio |
| --- | --- | --- |
| Base dati non raggiungibile | F-09 | `La base dati non risponde` |
| Nessuno scenario produttivo in vigore | F-09 | `Nessuno scenario produttivo in vigore` |

Un parametro non previsto non è un errore: il server lo ignora.

Non è un errore un programma vuoto: il tool restituisce un elenco vuoto.

### Esempi
Gli esempi sono risposte vere del server, sulla base dati dimostrativa creata il 2/1/2027.

**Tre dei dieci ordini del programma**

Richiesta:
```json
{}
```
Risultato:
```json
{
  "programma": [
    {"posizione_programma": 1, "codice_ordine": "ORD-001", "tipo_ordine": "LOTTO", "quantita_mq": 1440, "data_limite": "2027-01-11", "codice_articolo": "ART-002", "nome_serie": "Travertino", "nome_colore": "Rosso", "larghezza_mm": 200, "lunghezza_mm": 500, "data_prevista": "2027-01-04T14:21:00+01:00", "ritardo": 0, "congelato": true},
    {"posizione_programma": 9, "codice_ordine": "ORD-009", "tipo_ordine": "LOTTO", "quantita_mq": 2000, "data_limite": "2027-01-21", "codice_articolo": "ART-005", "nome_serie": "Ardesia", "nome_colore": "Nera", "larghezza_mm": 500, "lunghezza_mm": 500, "data_prevista": "2027-01-09T14:11:00+01:00", "ritardo": 0, "congelato": false},
    {"posizione_programma": 10, "codice_ordine": "ORD-010", "tipo_ordine": "ROTAZIONE", "quantita_mq": 2400, "data_limite": null, "codice_articolo": "ART-004", "nome_serie": "Marmo", "nome_colore": "Blu", "larghezza_mm": 200, "lunghezza_mm": 500, "data_prevista": "2027-01-11T23:26:00+01:00", "ritardo": null, "congelato": false}
  ]
}
```

### Sviluppi futuri
Serve anche a UC2 (5), UC3 (2) e UC6 (3).
