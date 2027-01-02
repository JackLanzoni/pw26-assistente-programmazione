| Tool | Tipo | readOnlyHint | Cosa fa | Passi | Stato |
| --- | --- | --- | --- | --- | --- |
| `cerca_articoli_per_nome` | Lettura | true | Restituisce gli articoli il cui nome corrisponde | UC1 3 | realizzato |
| `cerca_articoli_per_risorsa` | Lettura | true | Ricava articoli, quantità e data limite partendo da una risorsa utilizzata | UC2 3, 4 | progettato |
| `leggi_programma` | Lettura | true | Legge la sequenza degli ordini, con quantità, data limite, fine prevista, ritardo e congelato | UC2 5, UC3 2, UC4 2, UC6 3 | realizzato |
| `leggi_articolo` | Lettura | true | Legge la giacenza e gli ordini di un dato articolo | UC1 4, UC6 2 | realizzato |
| `calcola_produzione_articolo` | Calcolo | true | Calcola come coprire una richiesta di materiale, con la giacenza o con un LOTTO nuovo, e se la ROTAZIONE va programmata o cambiata | UC1 5, 5a, 5b, 5c | realizzato |
| `calcola_data` | Calcolo | true | Calcola la fine prevista e il ritardo di un LOTTO nuovo | UC1 6, 6a; UC6 4, 6a1 | realizzato |
| `scrivi_proposta` | Scrittura | false | Registra in attesa la proposta per una richiesta di materiale; programma e giacenza non cambiano | UC1 7; UC2 5a4, 6, 6a; UC3 5a, 7; UC4 5; UC5 2a1; UC6 5, 6a1 | realizzato |
| `ordina_programma_data` | Calcolo | true | Ordina il programma per data limite crescente oltre l' orizzonte congelato e dice se tutte le date limite sono rispettate | UC2 5a4; UC3 3 | progettato |
| `ordina_programma_ritardo_totale` | Calcolo | true | Ordina il programma oltre l' orizzonte congelato spostando solo gli ordini in ritardo, minimizzando il ritardo totale | UC5 2a1 | progettato |
| `ordina_programma_ordini_ritardo` | Calcolo | true | Ordina il programma oltre l' orizzonte congelato spostando solo gli ordini in ritardo, minimizzando il numero di ordini in ritardo | UC2 6, 6a; UC3 7 | progettato |
| `ottimizza_programma` | Calcolo | true | Riordina gli ordini oltre l'orizzonte congelato per ridurre i minuti di cambio | UC3 6 | progettato |
| `calcola_riempimento` | Calcolo | true | Calcola il riempimento del programma | UC4 3 | realizzato |
| `calcola_riassortimento` | Calcolo | true | Calcola quali articoli vadano riassortiti | UC4 4, 4b | progettato |

I passi dei casi d'uso UC2, UC3, UC5 e UC6 sono quelli previsti dal progetto: sono realizzati UC1 e, di UC4, la verifica del riempimento.
