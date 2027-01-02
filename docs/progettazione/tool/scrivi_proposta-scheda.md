**Scheda di scrittura**: scrivi_proposta
**Tipo**: Scrittura
**readOnlyHint**: false
**Passi**: UC1 7

### Descrizione
Registra una proposta in attesa della decisione del Supervisore. Riceve la richiesta, non le modifiche: il calcolo lo rifà il codice, con le stesse regole di `calcola_produzione_articolo`. Così il modello non può proporre una modifica inventata. È l'ultimo tool della richiesta: dopo la registrazione il ciclo agentico finisce e il messaggio al Supervisore lo scrive il codice.

Testo che legge il modello:

> Registra come proposta in attesa il modo di coprire una richiesta di materiale: il Supervisore la vedrà e deciderà se accettarla. È l'ultimo tool da chiamare, dopo calcola_produzione_articolo e, se tra gli ordini c'è un LOTTO, dopo calcola_data. Usalo per ogni richiesta di materiale di cui conosci articolo, quantità e data limite, senza chiedere conferma: la conferma è la decisione del Supervisore sulla proposta. Passa la quantità chiesta dal Supervisore, non quella del LOTTO, e la stessa data limite: il calcolo lo rifà il tool. Non usarlo per una domanda che non chiede materiale. Non cambia né il programma né la giacenza.

### Parametri in ingresso
| Nome | Tipo | Obbligatorio | Significato |
| --- | --- | --- | --- |
| codice_articolo | string | sì | Codice dell'articolo, restituito da `cerca_articoli_per_nome` |
| quantita_mq | integer | sì | Quantità chiesta dal Supervisore, in mq |
| data_limite | string (data) | sì | Data limite, nel formato AAAA-MM-GG |

### Parametri in uscita
| Nome | Tipo | Significato |
| --- | --- | --- |
| codice_proposta | string | Codice della riga di Log_Sistema |
| causa | string | Tipo di operazione: sempre `richiesta_materiale` |
| data_modifica | string (data e ora) | Momento della registrazione, nel formato AAAA-MM-GG HH:MM |
| azione | string | La spiegazione data da `calcola_produzione_articolo` |
| modifica_database | array di oggetti | Le modifiche proposte, una per ogni valore che cambia |

#### Campi di ciascuna modifica
| Nome | Tipo | Significato |
| --- | --- | --- |
| record | string | Codice della riga; per un inserimento, quello della riga nuova |
| tabella | string | Nome della tabella, in minuscolo |
| colonna | string | Nome della colonna |
| valore_vecchio | string oppure null | Valore prima della modifica; null per un inserimento |
| valore_nuovo | string oppure null | Valore dopo la modifica; null per la data limite di una ROTAZIONE |

### Effetti sui dati
- Legge: Magazzino; Programma_Produzione; Ordine; Articolo; Pressa_Scheda; Tampone; Formato; Smalteria_Scheda; Applicazione; Tempi_Standard; Scenario_produttivo; Giorno_lavorativo; Giorno_festivo; Utente; Log_Sistema; Log_Modifica_Database
- Scrive, in un'unica transazione (R-08):
  - Log_Sistema: una riga, con `azione` in `descrizione`, `visualizzazione` e `accettazione` FALSE, `data_accettazione` null. L'utente è quello con ruolo MODELLO.
  - Log_Modifica_Database: una riga per ogni modifica, comprese le posizioni degli ordini che slittano. Un valore uguale a quello attuale non genera una modifica.
- **Programma e giacenza non cambiano**: succede solo se il Supervisore accetta.

### Errori
Ogni errore ferma il ciclo agentico e il messaggio arriva al Supervisore. Il server mette davanti `Error executing tool` e il nome del tool.

| Situazione | Requisito | Messaggio |
| --- | --- | --- |
| Base dati non raggiungibile | F-09 | `La base dati non risponde` |
| C'è già una proposta in attesa | F-09 | `C'è già una proposta in attesa: va accettata o rifiutata prima di registrarne un'altra` |
| Nessuno scenario produttivo in vigore | F-09 | `Nessuno scenario produttivo in vigore` |
| `codice_articolo` inesistente | F-10 | `Parametri errati: l'articolo ART-999 non esiste` |
| `quantita_mq` minore o uguale a zero | F-10 | `Non si può passare una quantità nulla o uguale o inferiore a 0` |
| `data_limite` già passata | F-10 | `La data limite è passata: 2026-12-01` |
| Parametro mancante, o di tipo sbagliato | F-10 | testo in inglese della libreria che controlla lo schema |

Un parametro non previsto non è un errore: il server lo ignora.

Se la registrazione non riesce, nel log non resta niente della proposta.

### Esempi
Gli esempi sono risposte vere del server, sulla base dati dimostrativa creata il 2/1/2027.

**La giacenza copre la richiesta (UC1 5a): una modifica**

Richiesta:
```json
{"codice_articolo": "ART-002", "quantita_mq": 200, "data_limite": "2027-01-20"}
```
Risultato:
```json
{
  "codice_proposta": "LOG-001",
  "causa": "richiesta_materiale",
  "data_modifica": "2027-01-02 18:20",
  "azione": "La giacenza copre la richiesta di 200 mq: passa da 1300 a 1100 mq, con una minima di 1000 mq. Non serve una ROTAZIONE.",
  "modifica_database": [
    {"record": "ART-002", "tabella": "magazzino", "colonna": "giacenza_mq", "valore_vecchio": "1300", "valore_nuovo": "1100"}
  ]
}
```

**Serve un LOTTO, e la ROTAZIONE a programma si riduce (UC1 5c): dieci modifiche**

Richiesta:
```json
{"codice_articolo": "ART-004", "quantita_mq": 1000, "data_limite": "2027-01-20"}
```
Risultato:
```json
{
  "codice_proposta": "LOG-001",
  "causa": "richiesta_materiale",
  "data_modifica": "2027-01-02 18:20",
  "azione": "La giacenza di 200 mq non copre la richiesta di 1000 mq: va programmato un LOTTO di 1000 mq. La ROTAZIONE a programma va ridotta a 1400 mq.",
  "modifica_database": [
    {"record": "ORD-011", "tabella": "ordine", "colonna": "codice_articolo", "valore_vecchio": null, "valore_nuovo": "ART-004"},
    {"record": "ORD-011", "tabella": "ordine", "colonna": "richiedente", "valore_vecchio": null, "valore_nuovo": "LOTTO"},
    {"record": "ORD-011", "tabella": "ordine", "colonna": "data_limite", "valore_vecchio": null, "valore_nuovo": "2027-01-20"},
    {"record": "ORD-011", "tabella": "ordine", "colonna": "mq_richiesti", "valore_vecchio": null, "valore_nuovo": "1000"},
    {"record": "PRG-011", "tabella": "programma_produzione", "colonna": "codice_ordine", "valore_vecchio": null, "valore_nuovo": "ORD-011"},
    {"record": "PRG-011", "tabella": "programma_produzione", "colonna": "mq_da_produrre", "valore_vecchio": null, "valore_nuovo": "1000"},
    {"record": "PRG-011", "tabella": "programma_produzione", "colonna": "posizione_programma", "valore_vecchio": null, "valore_nuovo": "10"},
    {"record": "PRG-010", "tabella": "programma_produzione", "colonna": "posizione_programma", "valore_vecchio": "10", "valore_nuovo": "11"},
    {"record": "ORD-010", "tabella": "ordine", "colonna": "mq_richiesti", "valore_vecchio": "2400", "valore_nuovo": "1400"},
    {"record": "PRG-010", "tabella": "programma_produzione", "colonna": "mq_da_produrre", "valore_vecchio": "2400", "valore_nuovo": "1400"}
  ]
}
```

### Sviluppi futuri
Il formato delle modifiche vale per qualunque proposta. Per UC2, UC3, UC4, UC5 e UC6 servirà preparare l'elenco in un altro modo, con la `causa` corrispondente.
