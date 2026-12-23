**Scheda di lettura**: scrivi_proposta
**Tipo**: Scrittura
**readOnlyHint**: false
**Passi**: UC1 7; UC2 5a4, 6, 6a; UC3 5a, 7; UC4 5; UC5 2a1; UC6 5, 6a1

### Descrizione
Registra una proposta di modifica in attesa della decisione del Supervisore: il messaggio che la motiva, la giacenza aggiornata e gli ordini da inserire o da modificare. Non cambia i dati di produzione. È l'ultimo tool da chiamare: dopo la scrittura la richiesta è conclusa.

### Parametri in ingresso
| Nome | Tipo | Obbligatorio | Significato |
| --- | --- | --- | --- |
| azione | string | true | Messaggio che spiega se la giacenza copre l'ordine o se è necessario creare un ordine |
| causa | string | true | richiesta_materiale, problema_produzione, riordino, riassortimento o cambio_data_limite |
| giacenza_mq | number oppure null | true | Giacenza aggiornata in magazzino dopo la gestione dell'ordine, in mq |
| codice_identificativo | string oppure null | true | Codice dell'articolo |
| ordini | array di oggetti | true | Ordini da inserire o da modificare; vuoto se non ce ne sono |
 
#### Campi di ciascun ordine:
| Nome | Tipo | Significato |
| --- | --- | --- |
| codice_ordine | string oppure null | Codice dell'ordine da modificare; null se è nuovo |
| codice_identificativo | string | Codice dell'articolo |
| tipo_ordine | string | LOTTO o ROTAZIONE |
| data_limite | string (data) oppure null | Data limite; null per una ROTAZIONE |
| posizione_programma | integer | Posizione nel programma |
| quantita | number | Quantità da produrre, in mq |

### Parametri in uscita
| Nome | Tipo | Significato |
| --- | --- | --- |
| modifica_database | array di oggetti | Array delle modifiche da applicare al database |
| codice_proposta | string | Codice della riga di Log_Sistema |
| causa | string | Tipo di operazione |
| data_modifica | string | Data di scrittura del log |

#### Campi di modifica_database
| Nome | Tipo | Significato |
| --- | --- | --- |
| record | string | Codice della riga modificata; per un inserimento, il codice generato per la riga nuova |
| tabella | string | Nome della tabella da modificare |
| colonna | string | Nome della colonna da modificare |
| valore_vecchio | string oppure null | Valore prima della modifica; null per un inserimento |
| valore_nuovo | string oppure null | Valore dopo la modifica; null per la data limite di una ROTAZIONE 

### Effetti sui dati
- Legge: Articolo; Magazzino; Ordine; Programma_Produzione; Log_Sistema
- Scrive, in un'unica transazione (R-08):
  - Log_Sistema: una riga, con `azione` in `descrizione`, `visualizzazione` e `accettazione` FALSE, `data_accettazione` null. `utente` e `data_modifica` li assegna il codice.
  - Log_Modifica_Database: una riga per ogni casella che cambia, comprese le posizioni degli ordini che slittano. Un valore uguale a quello attuale non genera una casella.
- I dati di produzione non cambiano fino all'accettazione.

### Errori
- Base dati non raggiungibile o transazione non riuscita: esecuzione del tool fallita (F-09); nel log non resta niente della proposta.
- Una proposta è già in attesa: esecuzione del tool fallita (F-09).
- `causa` fuori dall'elenco: parametro errato (F-10).
- `codice_ordine` o `codice_identificativo` inesistente: parametro errato (F-10).
- `giacenza_mq` negativa, o senza `codice_identificativo`: parametro errato (F-10).
- `quantita` minore o uguale a zero, `data_limite` non valida o mancante per un LOTTO: parametro errato (F-10).
- Nessuna modifica da registrare: parametro errato (F-10).

### Esempi
**La giacenza copre la richiesta (UC1 5a)**

Richiesta:
```json
{
  "azione": "La giacenza copre la richiesta di 800 mq: passa da 1500 a 700 mq e resta sopra la giacenza minima di 500 mq.",
  "causa": "richiesta_materiale",
  "giacenza_mq": 700,
  "codice_identificativo": "ART-0012",
  "ordini": []
}
```
Risposta:
```json
{
  "modifica_database": [
    { "record": "ART-0012", "tabella": "Magazzino", "colonna": "giacenza_mq", "valore_vecchio": "1500", "valore_nuovo": "700" }
  ],
  "codice_proposta": "LOG-0101",
  "causa": "richiesta_materiale",
  "data_modifica": "2026-12-22 19:15"
}
```

**La ROTAZIONE a programma copre la richiesta (UC1 5c)**: programma di nove ordini, con due ROTAZIONI in fondo; la giacenza non cambia.

Richiesta:
```json
{
  "azione": "La giacenza di 200 mq non copre la richiesta di 800 mq, ma la ROTAZIONE a programma di 1000 mq sì: va inserito un LOTTO di 800 mq e la ROTAZIONE passa a 600 mq, pari al lotto minimo.",
  "causa": "richiesta_materiale",
  "giacenza_mq": null,
  "codice_identificativo": null,
  "ordini": [
    {
      "codice_ordine": null,
      "codice_identificativo": "ART-0012",
      "tipo_ordine": "LOTTO",
      "data_limite": "2027-01-20",
      "posizione_programma": 8,
      "quantita": 800
    },
    {
      "codice_ordine": "ORD-0042",
      "codice_identificativo": "ART-0012",
      "tipo_ordine": "ROTAZIONE",
      "data_limite": null,
      "posizione_programma": 10,
      "quantita": 600
    }
  ]
}
```
Risposta:
```json
{
  "modifica_database": [
    { "record": "ORD-0051", "tabella": "Ordine", "colonna": "codice_articolo", "valore_vecchio": null, "valore_nuovo": "ART-0012" },
    { "record": "ORD-0051", "tabella": "Ordine", "colonna": "richiedente", "valore_vecchio": null, "valore_nuovo": "LOTTO" },
    { "record": "ORD-0051", "tabella": "Ordine", "colonna": "data_limite", "valore_vecchio": null, "valore_nuovo": "2027-01-20" },
    { "record": "ORD-0051", "tabella": "Ordine", "colonna": "mq_richiesti", "valore_vecchio": null, "valore_nuovo": "800" },
    { "record": "PRG-0051", "tabella": "Programma_Produzione", "colonna": "codice_ordine", "valore_vecchio": null, "valore_nuovo": "ORD-0051" },
    { "record": "PRG-0051", "tabella": "Programma_Produzione", "colonna": "mq_da_produrre", "valore_vecchio": null, "valore_nuovo": "800" },
    { "record": "PRG-0051", "tabella": "Programma_Produzione", "colonna": "posizione_programma", "valore_vecchio": null, "valore_nuovo": "8" },
    { "record": "PRG-0038", "tabella": "Programma_Produzione", "colonna": "posizione_programma", "valore_vecchio": "8", "valore_nuovo": "9" },
    { "record": "PRG-0042", "tabella": "Programma_Produzione", "colonna": "posizione_programma", "valore_vecchio": "9", "valore_nuovo": "10" },
    { "record": "PRG-0042", "tabella": "Programma_Produzione", "colonna": "mq_da_produrre", "valore_vecchio": "1000", "valore_nuovo": "600" },
    { "record": "ORD-0042", "tabella": "Ordine", "colonna": "mq_richiesti", "valore_vecchio": "1000", "valore_nuovo": "600" }
  ],
  "codice_proposta": "LOG-0102",
  "causa": "richiesta_materiale",
  "data_modifica": "2026-12-22 19:20"
}
```
