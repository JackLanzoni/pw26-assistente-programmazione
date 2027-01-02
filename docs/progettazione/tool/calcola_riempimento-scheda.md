**Scheda di calcolo**: calcola_riempimento
**Tipo**: Calcolo
**readOnlyHint**: true
**Passi**: UC4 3, 3a

### Descrizione
Calcola per quanti turni il programma dà lavoro alla linea e dice se raggiunge la soglia di riempimento dello scenario in vigore.

Testo che legge il modello:

> Calcola per quanti turni il programma dà lavoro alla linea e dice se raggiunge la soglia di riempimento dello scenario in vigore. La soglia è il lavoro minimo che la linea deve avere davanti: superarla è un bene e non vuol dire che la linea è satura. Non dice se c'è posto per un nuovo ordine.

### Parametri in ingresso
Nessuno.

### Parametri in uscita
| Nome | Tipo | Significato |
| --- | --- | --- |
| riempimento_raggiunto | boolean | true se il riempimento raggiunge la soglia |
| messaggio | string | Turni di riempimento, soglia e turni che mancano, se non basta |

### Regole di calcolo
- Contano solo i minuti di produzione. I cambi sono esclusi: altrimenti un programma con molti cambi sembrerebbe più pieno.
- Le ROTAZIONI contano, i FERMI no.
- I turni sono interi, arrotondati per difetto.

### Effetti sui dati
- Legge: Programma_Produzione; Ordine; Articolo; Pressa_Scheda; Tampone; Formato; Smalteria_Scheda; Applicazione; Scenario_produttivo
- Scrive: niente

### Errori
Ogni errore ferma il ciclo agentico e il messaggio arriva al Supervisore. Il server mette davanti `Error executing tool` e il nome del tool.

| Situazione | Requisito | Messaggio |
| --- | --- | --- |
| Base dati non raggiungibile | F-09 | `La base dati non risponde` |
| Nessuno scenario produttivo in vigore | F-09 | `Nessun scenario produttivo in vigore` |

Un parametro non previsto non è un errore: il server lo ignora.

Non è un errore un riempimento insufficiente: il tool restituisce un risultato normale, con `riempimento_raggiunto` false.

### Esempi
Gli esempi sono risposte vere del server, sulla base dati dimostrativa creata il 2/1/2027.

**Il riempimento raggiunge la soglia (UC4 3a)**

Richiesta:
```json
{}
```
Risultato:
```json
{
  "riempimento_raggiunto": true,
  "messaggio": "Il programma copre 13 turni di produzione e la soglia di riempimento è di 10 turni: il riempimento è sufficiente."
}
```

**Il riempimento non raggiunge la soglia (UC4 3): stesso programma, scenario con una soglia di 68 turni**

Richiesta:
```json
{}
```
Risultato:
```json
{
  "riempimento_raggiunto": false,
  "messaggio": "Il programma copre 13 turni di produzione e la soglia di riempimento è di 68 turni: il riempimento è insufficiente, mancano 55 turni."
}
```

### Sviluppi futuri
Con un riempimento insufficiente UC4 prosegue con `calcola_riassortimento`, che è progettato ma non realizzato.
