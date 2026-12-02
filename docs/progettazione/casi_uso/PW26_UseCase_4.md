## Caso d'uso: Verificare il riempimento del programma

**Sistema**: Assistente alla programmazione della produzione
**Livello**: obiettivo dell'utente
**Attore primario**: Supervisore Programmazione
**Attore secondario**: Modello linguistico

### Parti interessate
- **Supervisore**: vuole sapere per quanti giorni il programma dà lavoro alla linea.
- **Produzione**: vuole la linea piena, senza fermi per mancanza di lavoro.
- **Azienda**: vuole lavorare sul venduto, senza riempire il magazzino più del necessario.

### Innesco
Il Supervisore vuole sapere se il programma è abbastanza pieno, di sua iniziativa oppure dopo la notifica di riempimento insufficiente.

### Garanzie
- **Garanzia minima**: senza l'accettazione del Supervisore, il programma non cambia. Ogni passo è registrato nel log.
- **Garanzia di successo**: il Supervisore sa quanti giorni copre il programma rispetto alla soglia. Se il riempimento era insufficiente e il Supervisore accetta, il programma contiene le ROTAZIONI che servono a raggiungere la soglia, oppure quelle possibili con l'indicazione di quanto manca. La decisione è nel log.

### Scenario principale
1. Il Supervisore chiede al sistema, in linguaggio naturale, se il programma è abbastanza pieno.
2. Il sistema legge il programma, lo scenario produttivo in vigore, le giacenze e le modifiche registrate nel log.
3. Il sistema calcola il riempimento del programma, lo confronta con la soglia e rileva che è insufficiente.
4. Il sistema prepara l'inserimento di una ROTAZIONE per gli articoli che non ne hanno una a programma e che hanno una richiesta annua maggiore di zero, partendo da quelli con la copertura di magazzino più bassa, finché il riempimento raggiunge la soglia. La quantità di ogni ROTAZIONE è il maggiore tra (richiesta annua / 365 × giorni di copertura obiettivo − giacenza) e il lotto minimo.
5. Il sistema presenta la proposta: il riempimento prima e dopo, le ROTAZIONI da inserire e il prospetto del nuovo programma.
6. Il Supervisore verifica la proposta e la conferma.
7. Il sistema applica le modifiche e registra la decisione nel log.

### Estensioni
- **1a**. C'è già una proposta in attesa di decisione: il sistema mette la richiesta in coda e la elabora dopo la decisione.
- **1b**. La richiesta è ambigua: il sistema chiede chiarimenti al Supervisore e riprende dal passo 1.
- **1c**. La richiesta è fuori ambito: il sistema lo dice e il caso d'uso termina senza modifiche.
- **2a**. La lettura dei dati non riesce: il sistema segnala l'errore e il caso d'uso termina senza modifiche.
- **3a**. Il riempimento raggiunge la soglia: il sistema comunica al Supervisore quanti giorni copre il programma rispetto alla soglia, e il caso d'uso termina senza modifiche.
- **4a**. Nessun articolo è da riassortire: il sistema comunica il riempimento e l'assenza di articoli candidati, e il caso d'uso termina senza modifiche.
- **4b**. Gli articoli candidati finiscono prima di raggiungere la soglia: il sistema prepara le ROTAZIONI possibili, segnala quanto manca alla soglia e riprende dal passo 5.
- **6a**. Il Supervisore chiede una revisione con indicazioni, per esempio di escludere un articolo: il sistema rifà la proposta tenendone conto e riprende dal passo 5.
- **6b**. Il Supervisore rifiuta la proposta: il sistema registra il rifiuto e il programma resta invariato.