| Tool | Tipo | readOnlyHint | Cosa fa | Passi |
| --- | --- | --- | --- | --- |
| `cerca_articoli_per_nome` | Lettura | true | Restituisce gli articoli il cui nome corrisponde | UC1 3 |
| `cerca_articoli_per_risorsa` | Lettura | true | Ricava articoli, quantità e data limite partendo da una risorsa utilizzata | UC2 3, 4 |
| `leggi_programma` | Lettura | true | Legge la sequenza degli ordini, con tipo (LOTTO, ROTAZIONE, FERMO), quantità, data limite e congelato | UC2 5, UC3 2, UC4 2, UC6 3 |
| `leggi_articolo` | Lettura | true | Legge la giacenza e gli ordini di un dato articolo | UC1 4, UC6 2 |
| `calcola_produzione_articolo` | Calcolo | true | Rileva che la quantità di un articolo da produrre tenendo conto della giacenza e della quantità già programmata come ROTAZIONE e calcola la quantità da programmare come LOTTO se c'è una richiesta o come ROTAZIONE se la giacenza è inferiore al limite | UC1 5, 5a, 5b, 5c |
| `calcola_data` | Calcolo | true | Calcola la data prevista di fine produzione | UC1 6, 6a; UC6 4, 6a1 |
| `scrivi_proposta` | Scrittura | false | Scrive la proposta: le modifiche, il prospetto del nuovo programma e la data prevista | UC1 7; UC2 5a4, 6, 6a; UC3 5a, 7; UC4 5; UC5 2a1; UC6 5, 6a1 |
| `ordina_programma_data` | Calcolo | true | Ordina il programma per data limite crescente oltre l' orizzonte congelato e dice se tutte le date limite sono rispettate | UC2 5a4; UC3 3 |
| `ordina_programma_ritardo_totale` | Calcolo | true | Ordina il programma oltre l' orizzonte congelato spostando solo gli ordini in ritardo, minimizzando il ritardo totale | UC5 2a1 |
| `ordina_programma_ordini_ritardo` | Calcolo | true | Ordina il programma oltre l' orizzonte congelato spostando solo gli ordini in ritardo, minimizzando il numero di ordini in ritardo | UC2 6, 6a; UC3 7 |
| `ottimizza_programma` | Calcolo | true | Riordina gli ordini oltre l'orizzonte congelato per ridurre i minuti di cambio | UC3 6 |
| `calcola_riempimento` | Calcolo | true | Calcola il riempimento del programma | UC4 3 |
| `calcola_riassortimento` | Calcolo | true | Calcola quali articoli vadano riassortiti | UC4 4, 4b |