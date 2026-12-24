**Scheda di calcolo**: calcola_riempimento
**Tipo**: Calcolo
**readOnlyHint**: true
**Passi**: UC4 3, 3a

### Descrizione
Calcola per quanti turni il programma dà lavoro alla linea e dice se raggiunge la soglia di riempimento dello scenario in vigore. Se non la raggiunge, si prosegue con `calcola_riassortimento`.

### Parametri in ingresso
Nessuno.

### Parametri in uscita
| Nome | Tipo | Significato |
| --- | --- | --- |
| messaggio | string | Turni di riempimento, soglia e quanti turni mancano se non basta |
| riempimento_raggiunto | boolean | true se il riempimento raggiunge la soglia |

### Effetti sui dati
- Legge: Programma_Produzione; Ordine; Articolo; Pressa_Scheda; Smalteria_Scheda; Tampone; Formato; Tempi_Standard; Scenario_produttivo
- Scrive: niente

### Errori
- Base dati non raggiungibile: esecuzione del tool fallita (F-09).
- Nessuno scenario produttivo in vigore: esecuzione del tool fallita (F-09).

Non sono errori un riempimento insufficiente e un programma vuoto: il tool restituisce un risultato normale, con `riempimento_raggiunto` false.

### Esempi
Negli esempi un turno dura 480 minuti e la soglia di riempimento è di 32640 minuti, cioè 68 turni (quattro settimane da 17 turni).

Richiesta, uguale nei due casi:
```json
{}
```

**Il riempimento raggiunge la soglia (UC4 3a)**: 36000 minuti di lavoro a programma.
```json
{
  "messaggio": "Il programma copre 75 turni e la soglia di riempimento è di 68 turni: il riempimento è sufficiente.",
  "riempimento_raggiunto": true
}
```

**Il riempimento non raggiunge la soglia (UC4 3)**: 24000 minuti di lavoro a programma.
```json
{
  "messaggio": "Il programma copre 50 turni e la soglia di riempimento è di 68 turni: il riempimento è insufficiente, mancano 18 turni.",
  "riempimento_raggiunto": false
}
```