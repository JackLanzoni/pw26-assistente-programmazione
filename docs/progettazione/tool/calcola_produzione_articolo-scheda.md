**Scheda di calcolo**: calcola_produzione_articolo
**Tipo**: Calcolo
**readOnlyHint**: true
**Passi**: UC1 5, 5a, 5b, 5c

### Descrizione
Calcola come coprire una richiesta di materiale: con la giacenza, oppure con un LOTTO nuovo. Dice anche se serve una ROTAZIONE, o se quella a programma va cambiata.

Testo che legge il modello:

> Calcola come coprire una richiesta di materiale: con la giacenza oppure con un LOTTO nuovo, e se la ROTAZIONE va programmata o cambiata. Usalo per ogni richiesta di materiale con una quantità, anche quando la giacenza sembra sufficiente: non fare il conto da solo. La data limite è nel formato AAAA-MM-GG: se il Supervisore non l'ha detta, chiedila e non sceglierla tu. Il codice si ottiene con cerca_articoli_per_nome. Non modifica i dati e non registra la richiesta: riferisci il campo azione come cosa da fare, non come cosa fatta. Negli ordini, codice_ordine null indica un ordine nuovo, che non è ancora a programma: posizione_programma è il posto che prenderebbe.

### Parametri in ingresso
| Nome | Tipo | Obbligatorio | Significato |
| --- | --- | --- | --- |
| codice_articolo | string | sì | Codice dell'articolo, restituito da `cerca_articoli_per_nome` |
| quantita_mq | integer | sì | Quantità chiesta dal Supervisore, in mq |
| data_limite | string (data) | sì | Data limite, nel formato AAAA-MM-GG |

### Parametri in uscita
| Nome | Tipo | Significato |
| --- | --- | --- |
| azione | string | Spiega in due frasi come si copre la richiesta e che cosa succede alla ROTAZIONE |
| codice_articolo | string | Codice dell'articolo |
| nome_serie | string | Nome della serie |
| nome_colore | string | Nome del colore |
| larghezza_mm | integer | Larghezza della piastrella, in millimetri |
| lunghezza_mm | integer | Lunghezza della piastrella, in millimetri |
| giacenza_mq | integer | Giacenza che resterebbe dopo la richiesta, in mq |
| ordini | array di oggetti | Ordini da inserire o da modificare; vuoto se non ce ne sono |

#### Campi di ciascun ordine
| Nome | Tipo | Significato |
| --- | --- | --- |
| codice_articolo | string | Codice dell'articolo |
| tipo_ordine | string | LOTTO o ROTAZIONE |
| quantita_mq | integer | Quantità da produrre, in mq |
| data_limite | string (data) oppure null | Data limite; null per una ROTAZIONE |
| codice_ordine | string oppure null | Codice dell'ordine da modificare; null se è nuovo |
| posizione_programma | integer | Posizione che l'ordine prenderebbe nel programma |

### Regole di calcolo

| Giacenza | ROTAZIONE a programma | Risultato |
| --- | --- | --- |
| copre, e il residuo non scende sotto la minima | indifferente | scende la giacenza (5a) |
| copre, ma il residuo scende sotto la minima | basta a ripristinarla | scende la giacenza |
| copre, ma il residuo scende sotto la minima | assente o non basta | scende la giacenza; ROTAZIONE nuova o aumentata (5b) |
| copre, ma il residuo scende sotto la minima | non basta ed è congelata | scende solo la giacenza, e `azione` lo dice |
| non copre | copre la richiesta e non è congelata | LOTTO nuovo; la ROTAZIONE si riduce (5c) |
| non copre | tutti gli altri casi | LOTTO nuovo; la ROTAZIONE non cambia (5) |

- Nessuna quantità da produrre è minore del lotto minimo dello scenario.
- La ROTAZIONE che ripristina la minima è la maggiore tra la quantità che manca e il lotto minimo.
- Il LOTTO nuovo va in fondo al programma, prima delle ROTAZIONI in coda che non sono congelate.

### Effetti sui dati
- Legge: Magazzino; Programma_Produzione; Ordine; Articolo; Pressa_Scheda; Tampone; Formato; Smalteria_Scheda; Applicazione; Tempi_Standard; Scenario_produttivo; Giorno_lavorativo; Giorno_festivo
- Scrive: niente

### Errori
Ogni errore ferma il ciclo agentico e il messaggio arriva al Supervisore. Il server mette davanti `Error executing tool` e il nome del tool.

| Situazione | Requisito | Messaggio |
| --- | --- | --- |
| Base dati non raggiungibile | F-09 | `La base dati non risponde` |
| Nessuno scenario produttivo in vigore | F-09 | `Nessuno scenario produttivo in vigore` |
| `codice_articolo` inesistente | F-10 | `Parametri errati: l'articolo ART-999 non esiste` |
| `quantita_mq` minore o uguale a zero | F-10 | `Non si può passare una quantità nulla o uguale o inferiore a 0` |
| `data_limite` già passata | F-10 | `La data limite è passata: 2026-12-01` |
| Parametro mancante, o di tipo sbagliato | F-10 | testo in inglese della libreria che controlla lo schema |

Un parametro non previsto non è un errore: il server lo ignora.

Non sono errori la giacenza che non copre la richiesta e la ROTAZIONE congelata: il tool restituisce un risultato normale e lo spiega in `azione`.

### Esempi
Gli esempi sono risposte vere del server, sulla base dati dimostrativa creata il 2/1/2027.

**La giacenza copre la richiesta (UC1 5a)**

Richiesta:
```json
{"codice_articolo": "ART-002", "quantita_mq": 200, "data_limite": "2027-01-20"}
```
Risultato:
```json
{
  "azione": "La giacenza copre la richiesta di 200 mq: passa da 1300 a 1100 mq, con una minima di 1000 mq. Non serve una ROTAZIONE.",
  "codice_articolo": "ART-002",
  "nome_serie": "Travertino",
  "nome_colore": "Rosso",
  "larghezza_mm": 200,
  "lunghezza_mm": 500,
  "giacenza_mq": 1100,
  "ordini": []
}
```

**La giacenza copre la richiesta ma scende sotto la minima (UC1 5b)**

Richiesta:
```json
{"codice_articolo": "ART-002", "quantita_mq": 500, "data_limite": "2027-01-20"}
```
Risultato:
```json
{
  "azione": "La giacenza copre la richiesta di 500 mq: passa da 1300 a 800 mq, con una minima di 1000 mq. Per ripristinare la minima va programmata una ROTAZIONE di 720 mq.",
  "codice_articolo": "ART-002",
  "nome_serie": "Travertino",
  "nome_colore": "Rosso",
  "larghezza_mm": 200,
  "lunghezza_mm": 500,
  "giacenza_mq": 800,
  "ordini": [
    {"codice_articolo": "ART-002", "tipo_ordine": "ROTAZIONE", "quantita_mq": 720, "data_limite": null, "codice_ordine": null, "posizione_programma": 11}
  ]
}
```

**Serve un LOTTO, e non ci sono ROTAZIONI dell'articolo (UC1 5)**

Richiesta:
```json
{"codice_articolo": "ART-001", "quantita_mq": 1500, "data_limite": "2027-01-20"}
```
Risultato:
```json
{
  "azione": "La giacenza di 1000 mq non copre la richiesta di 1500 mq: va programmato un LOTTO di 1500 mq. Non ci sono ROTAZIONI a programma.",
  "codice_articolo": "ART-001",
  "nome_serie": "Travertino",
  "nome_colore": "Giallo",
  "larghezza_mm": 200,
  "lunghezza_mm": 500,
  "giacenza_mq": 1000,
  "ordini": [
    {"codice_articolo": "ART-001", "tipo_ordine": "LOTTO", "quantita_mq": 1500, "data_limite": "2027-01-20", "codice_ordine": null, "posizione_programma": 10}
  ]
}
```

**Serve un LOTTO, e la ROTAZIONE a programma si riduce (UC1 5c)**

Richiesta:
```json
{"codice_articolo": "ART-004", "quantita_mq": 1000, "data_limite": "2027-01-20"}
```
Risultato:
```json
{
  "azione": "La giacenza di 200 mq non copre la richiesta di 1000 mq: va programmato un LOTTO di 1000 mq. La ROTAZIONE a programma va ridotta a 1400 mq.",
  "codice_articolo": "ART-004",
  "nome_serie": "Marmo",
  "nome_colore": "Blu",
  "larghezza_mm": 200,
  "lunghezza_mm": 500,
  "giacenza_mq": 200,
  "ordini": [
    {"codice_articolo": "ART-004", "tipo_ordine": "LOTTO", "quantita_mq": 1000, "data_limite": "2027-01-20", "codice_ordine": null, "posizione_programma": 10},
    {"codice_articolo": "ART-004", "tipo_ordine": "ROTAZIONE", "quantita_mq": 1400, "data_limite": null, "codice_ordine": "ORD-010", "posizione_programma": 11}
  ]
}
```
