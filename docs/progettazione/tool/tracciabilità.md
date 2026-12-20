| Caso d'uso | Passo | Azione | Tool |
|---|---|---|---|
| UC1 | 3. Il sistema ricava articolo, quantità e data limite. | Modello + Lettura | `cerca_articoli_per_nome` |
| UC1 | 3a. La richiesta è ambigua, per esempio un nome che corrisponde a più articoli o più richieste di materiale nello stesso testo o una data relativa: il sistema chiede chiarimenti al Supervisore e riprende dal passo 2. | Modello (risposta testuale) | - |
| UC1 | 3b. La richiesta è fuori ambito: il sistema lo dice e il caso d'uso termina senza modifiche. | Modello (risposta testuale) | - |
| UC1 | 4. Il sistema legge la giacenza dell'articolo, il programma e le modifiche registrate nel log. | Modello + Lettura | `leggi_situazione` |
| UC1 | 4a**. La lettura dei dati non riesce: il sistema segnala l'errore e il caso d'uso termina senza modifiche. | Harness | - |
| UC1 | 5. Il sistema rileva che la giacenza non copre la richiesta e prepara l'inserimento di un nuovo LOTTO. | Modello + Calcolo | `calcola_produzione_articolo` |
| UC1 | 5a. La giacenza copre la richiesta e il residuo resta sopra la giacenza minima: il sistema prepara la riduzione della giacenza e riprende dal passo 7. | Modello + Calcolo | `calcola_produzione_articolo` |
| UC1 | 5b. La giacenza copre la richiesta, il residuo scende sotto la giacenza minima e a programma non c'è una ROTAZIONE che basti a ripristinarla: oltre alla riduzione della giacenza, il sistema prepara l'inserimento di una ROTAZIONE, oppure la correzione della quantità di quella esistente, e riprende dal passo 7. | Modello + Calcolo | `calcola_produzione_articolo` |
| UC1 | 5c. La giacenza non copre la richiesta, ma la ROTAZIONE a programma basta a coprirla: il sistema prepara la ripartizione di una parte della ROTAZIONE in un nuovo LOTTO e riprende dal passo 6. | Modello + Calcolo | `calcola_produzione_articolo` |
| UC1 | 6. Il sistema calcola la data prevista di fine produzione del LOTTO e la confronta con la data limite. | Modello + Calcolo | `calcola_data` |
| UC1 | 6a. La data prevista supera la data limite: il sistema lo segnala nella proposta e riprende dal passo 7. | Modello + Calcolo | `calcola_data` |
| UC1 | 7. Il sistema presenta la proposta: le modifiche, il prospetto del nuovo programma e la data prevista. | Modello + Scrittura | `scrivi_proposta` |
| UC 2 | 3. Il sistema ricava il tipo di problema, la risorsa coinvolta e da quando sarà di nuovo disponibile. | Modello + Lettura | `cerca_articoli_per_risorsa` |
| UC 2 | 3a. La richiesta è ambigua, per esempio la risorsa non è identificabile o manca la data di ripartenza: il sistema chiede chiarimenti al Supervisore e riprende dal passo 2. | Modello (risposta testuale) | - |
| UC 2 | 3b. La richiesta è fuori ambito: il sistema lo dice e il caso d'uso termina senza modifiche. | Modello (risposta testuale) | - |
| UC2 | 4. Il sistema individua le schede colpite e gli ordini a programma che le usano. |  Modello + Lettura | `cerca_articoli_per_risorsa` |
| UC2 | 4a. La lettura dei dati non riesce: il sistema segnala l'errore e il caso d'uso termina senza modifiche. | Harness | - |
| UC2 | 5. Il sistema verifica che nessun ordine colpito sia nell'orizzonte congelato. | Modello + Lettura | `leggi_situazione` |
| UC2 | 5a1. Il sistema segnala al Supervisore che bisogna intervenire sull'orizzonte congelato. | Modello (risposta testuale) | - |
| UC2 | 5a2. Il Supervisore autorizza l'intervento sull'orizzonte congelato. | - |
| UC2 | 5a3. Il sistema gli chiede indicazioni su come ordinare. | Modello (risposta testuale) | - |
| UC2 | 5a4. Il Supervisore dà indicazioni: il sistema prepara la proposta tenendone conto e riprende dal passo 7. | Modello + Calcolo + Scrittura | `ordina_programma_data` + `scrivi_proposta` |
| UC2 | 5a2a. Il Supervisore non autorizza l'intervento e blocca il processo: il caso d'uso termina senza modifiche. | Modello (risposta testuale) | - |
| UC2 | 6. Il sistema prepara un programma che minimizza il numero di ordini in ritardo. | Modello + Calcolo | `ordina_programma_ordini_ritardo` + `scrivi_proposta` |
| UC2 | 6a. Spostando solo gli ordini colpiti, nessun ordine va in ritardo: il sistema sposta solo quelli, senza riordinare il resto del programma, e riprende dal passo 7. Con un guasto bloccante tutto il programma slitta nel tempo e l'ordine resta lo stesso; con un guasto parziale o un semilavorato mancante, gli ordini colpiti passano dopo la data in cui la risorsa torna disponibile. | Modello + Calcolo | `ordina_programma_ordini_ritardo` + `scrivi_proposta` |
| UC2 | 7. Il Supervisore decide sulla proposta: Decidere sulla proposta di programma. | Operazione di Sistema | - |
| UC3 | 1a. La richiesta è ambigua: il sistema chiede chiarimenti al Supervisore e riprende dal passo 1. | Modello (risposta testuale) | - |
| UC3 | 1b. La richiesta è fuori ambito: il sistema lo dice e il caso d'uso termina senza modifiche. | Modello (risposta testuale) | - |
| UC3 | 2. Il sistema legge il programma, le schede degli articoli, i tempi standard di cambio e le modifiche registrate nel log. | Modello + Lettura | `leggi_situazione` |
| UC3 | 2a. La lettura dei dati non riesce: il sistema segnala l'errore e il caso d'uso termina senza modifiche. | Harness | - |
| UC3 | 3. Il sistema ordina per data limite crescente gli ordini oltre l'orizzonte congelato e verifica che la sequenza rispetti tutte le date. | Modello + Calcolo | `ordina_programma_data` |
| UC3 | 3a. La sequenza per data non rispetta tutte le date: il sistema lo segnala e riprende dal passo 6, perché riducendo i cambi una sequenza valida può ancora esistere. | Modello (sull'uscita di `ordina_programma_data`) | - |
| UC3 | 4. Il sistema chiede al Supervisore se proseguire con la riduzione dei minuti di cambio. | Modello (risposta testuale) | - |
| UC3 | 5a. Il Supervisore sceglie il programma ordinato per data: il sistema riprende dal passo 8. | Modello + Scrittura | `scrivi_proposta` |
| UC3 | 6. Il sistema riordina gli ordini oltre l'orizzonte congelato per ridurre i minuti di cambio. | Modello + Calcolo | `ottimizza_programma` |
| UC3 | 7. Il sistema sposta gli ordini che finirebbero dopo la data limite, cambiando il meno possibile. | Modello + Calcolo | `ordina_programma_ordini_ritardo` + `scrivi_proposta` |
| UC3 | 7a. Nessuna sequenza rispetta tutte le date: il sistema prepara un programma che minimizza il numero di ordini in ritardo e riprende dal passo 8. | Modello (sull'uscita di ordina_programma_ordini_ritardo) | - |
| UC4 | 1a. La richiesta è ambigua: il sistema chiede chiarimenti al Supervisore e riprende dal passo 1. | Modello (risposta testuale) | - |
| UC4 | 1b. La richiesta è fuori ambito: il sistema lo dice e il caso d'uso termina senza modifiche. | Modello (risposta testuale) | - |
| UC4 | 2. Il sistema legge il programma, lo scenario produttivo in vigore, le giacenze e le modifiche registrate nel log. | Modello + Lettura | `leggi_situazione` |
| UC4 | 2a. La lettura dei dati non riesce: il sistema segnala l'errore e il caso d'uso termina senza modifiche. | Harness | - |
| UC4 | 3. Il sistema calcola il riempimento del programma, lo confronta con la soglia e rileva che è insufficiente. | Modello + Calcolo | `calcola_riempimento`|
| UC4 | 3a. Il riempimento raggiunge la soglia: il sistema comunica al Supervisore quanti giorni copre il programma rispetto alla soglia, e il caso d'uso termina senza modifiche. | Modello (risposta testuale) | - |
| UC4 | 4. Il sistema prepara l'inserimento di una ROTAZIONE per gli articoli che non ne hanno una a programma e che hanno una richiesta annua maggiore di zero, partendo da quelli con la copertura di magazzino più bassa, finché il riempimento raggiunge la soglia. La quantità di ogni ROTAZIONE è il maggiore tra (richiesta annua / 365 × giorni di copertura obiettivo − giacenza) e il lotto minimo. | Modello + Calcolo | `calcola_riassortimento` |
| UC4 | 4a. Nessun articolo è da riassortire: il sistema comunica il riempimento e l'assenza di articoli candidati, e il caso d'uso termina senza modifiche. | Modello (risposta testuale) | - |
| UC4 | 4b. Gli articoli candidati finiscono prima di raggiungere la soglia: il sistema prepara le ROTAZIONI possibili, segnala quanto manca alla soglia e riprende dal passo 5. | Modello + Calcolo | `calcola_riassortimento` |
| UC4 | 5. Il sistema presenta la proposta: il riempimento prima e dopo, le ROTAZIONI da inserire e il prospetto del nuovo programma. | Modello + Scrittura | `scrivi_proposta` |
| UC5 | 1. Il sistema presenta la proposta: le modifiche, il prospetto del nuovo programma, i minuti di cambio e gli eventuali ordini in ritardo. | Operazione di sistema (visualizzaProposta) | - |
| UC5 | 2. Il Supervisore verifica la proposta e la accetta. | Operazione di sistema (accettaProposta) | - |
| UC5 | 2a. Il Supervisore rifiuta la proposta: il sistema registra il rifiuto e gli chiede cosa cambiare. | Operazione di sistema (rifiutaProposta) | - |
| UC5 | 2a1. Il Supervisore dà indicazioni, per esempio di minimizzare il ritardo totale invece del numero di ordini in ritardo: il sistema prepara una nuova proposta tenendone conto e riprende dal passo 1. | Modello + Calcolo + Scrittura | `ordina_programma_ritardo_totale`+ `scrivi_proposta`|
| UC5 | 2a2. Il Supervisore annulla e procede manualmente: il programma resta invariato. | Operazione di sistema (annullaSessione) | - |
| UC6 | 2. Il sistema ricava l'ordine e la nuova data. | Modello + Lettura | `leggi_situazione` |
| UC6 | 2a. La richiesta è ambigua, per esempio l'articolo ha più ordini a programma o la data è relativa: il sistema chiede chiarimenti al Supervisore e riprende dal passo 1. | Modello (risposta testuale) | - |
| UC6 | 2b. La richiesta è fuori ambito: il sistema lo dice e il caso d'uso termina senza modifiche. | Modello (risposta testuale) | - |
| UC6 | 2c. L'ordine non esiste: il sistema lo segnala e il caso d'uso termina senza modifiche. | Modello (risposta testuale) | - |
| UC6 | 2d. L'ordine è una ROTAZIONE, che non ha data limite: il sistema lo segnala e il caso d'uso termina senza modifiche. | Modello (risposta testuale) | - |
| UC6 | 3. Il sistema legge l'ordine, il programma e le modifiche registrate nel log. | Modello + Lettura | `leggi_situazione` |
| UC6 | 3a. La lettura dei dati non riesce: il sistema segnala l'errore e il caso d'uso termina senza modifiche. | Harness | - |
| UC6 | 4. Il sistema prepara la modifica della data limite, calcola la fine prevista dell'ordine e verifica che rispetti la nuova data. | Modello + Calcolo | `calcola_data` |
| UC6 | 4a. Con la nuova data l'ordine finirebbe in ritardo: il sistema lo segnala nella proposta e riprende dal passo 5. | Modello (sull'uscita di calcola_data) | - |
| UC6 | 5. Il sistema presenta la proposta: la data attuale, quella nuova e la fine prevista dell'ordine. | Modello + Scrittura | `scrivi_proposta` |
| UC6 | 6. Il Supervisore verifica la proposta e la conferma.  | Operazione di sistema (accettaProposta) | - | 
| UC6 | 6a. Il Supervisore rifiuta la proposta: il sistema registra il rifiuto e gli chiede cosa cambiare. | Operazione di sistema (rifiutaProposta) | - |
| UC6 | 6a1. Il Supervisore dà indicazioni sulla data: il sistema prepara una nuova proposta tenendone conto e riprende dal passo 4. | Modello + Scrittura | `calcola_data` + `scrivi_proposta` |
| UC6 | 6a2. Il Supervisore annulla e procede manualmente: l'ordine resta invariato. | Operazione di sistema (annullaSessione) | - |
| UC6 | 7a. Dopo l'applicazione l'ordine è in ritardo: il sistema notifica al Supervisore che il programma non rispetta più tutte le date, e il Supervisore può avviare *Riordinare il programma di produzione*. | Controllo del programma (dopo accettaProposta) | - |