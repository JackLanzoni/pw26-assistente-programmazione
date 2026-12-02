## Caso d'uso 6: Cambiare la data limite di un ordine

**Sistema**: Assistente alla programmazione della produzione
**Livello**: obiettivo dell'utente
**Attore primario**: Supervisore Programmazione
**Attore secondario**: Modello linguistico

### Parti interessate
- **Commerciale**: vuole che la nuova data sia confermata.
- **Supervisore**: vuole aggiornare la data senza perdere di vista gli effetti sul programma.

### Innesco
Il Commerciale chiede al Supervisore di cambiare la data di consegna di un ordine già a programma, anche dopo aver rifiutato una data proposta. Lo scambio avviene fuori dal sistema.

### Garanzie
- **Garanzia minima**: senza l'accettazione del Supervisore, l'ordine e il programma non cambiano. Ogni passo è registrato nel log.
- **Garanzia di successo**: con l'accettazione, l'ordine ha la nuova data limite e la decisione è nel log. Se con la nuova data l'ordine finisce in ritardo, il Supervisore lo sa.

### Scenario principale
1. Il Supervisore chiede al sistema, in linguaggio naturale, di cambiare la data limite di un ordine.
2. Il sistema ricava l'ordine e la nuova data.
3. Il sistema legge l'ordine, il programma e le modifiche registrate nel log.
4. Il sistema prepara la modifica della data limite, calcola la fine prevista dell'ordine e verifica che rispetti la nuova data.
5. Il sistema presenta la proposta: la data attuale, quella nuova e la fine prevista dell'ordine.
6. Il Supervisore verifica la proposta e la conferma.
7. Il sistema applica la modifica e registra la decisione nel log.

### Estensioni
- **1a**. C'è già una proposta in attesa di decisione: il sistema mette la richiesta in coda e la elabora dopo la decisione.
- **2a**. La richiesta è ambigua, per esempio l'articolo ha più ordini a programma o la data è relativa: il sistema chiede chiarimenti al Supervisore e riprende dal passo 1.
- **2b**. La richiesta è fuori ambito: il sistema lo dice e il caso d'uso termina senza modifiche.
- **2c**. L'ordine non esiste: il sistema lo segnala e il caso d'uso termina senza modifiche.
- **2d**. L'ordine è una ROTAZIONE, che non ha data limite: il sistema lo segnala e il caso d'uso termina senza modifiche.
- **3a**. La lettura dei dati non riesce: il sistema segnala l'errore e il caso d'uso termina senza modifiche.
- **4a**. Con la nuova data l'ordine finirebbe in ritardo: il sistema lo segnala nella proposta e riprende dal passo 5.
- **6a**. Il Supervisore chiede una revisione con indicazioni, per esempio un'altra data: il sistema rifà la proposta tenendone conto e riprende dal passo 5.
- **6b**. Il Supervisore rifiuta la proposta: il sistema registra il rifiuto e l'ordine resta invariato.
- **7a**. Dopo l'applicazione l'ordine è in ritardo: il sistema notifica al Supervisore che il programma non rispetta più tutte le date, e il Supervisore può avviare *Riordinare il programma di produzione*.