## Caso d'uso 3: Riordinare il programma di produzione

**Sistema**: Assistente alla programmazione della produzione
**Livello**: obiettivo dell'utente
**Attore primario**: Supervisore Programmazione
**Attore secondario**: Modello linguistico

### Parti interessate
- **Supervisore**: vuole un programma che rispetti le date di consegna con meno fermi per i cambi.
- **Produzione**: vuole un programma ottimizzato sui tempi standard, senza modifiche nell'orizzonte congelato.

### Innesco
Il Supervisore decide di riordinare il programma, di sua iniziativa oppure dopo una notifica del sistema. Il sistema controlla il programma a ogni nuova voce nel log e notifica il Supervisore quando il riempimento è insufficiente o lo scenario produttivo è cambiato o il programma non rispetta più tutte le date.

### Garanzie
- **Garanzia minima**: senza l'accettazione del Supervisore, il programma non cambia. Ogni passo è registrato nel log.
- **Garanzia di successo**: il Supervisore ha un programma riordinato oltre l'orizzonte congelato, con i minuti di cambio indicati, e con le date limite rispettate oppure con gli ordini in ritardo indicati. L'orizzonte congelato resta invariato. Con l'accettazione, il programma è aggiornato e la decisione è nel log.

### Scenario principale
1. Il Supervisore chiede al sistema, in linguaggio naturale, di riordinare il programma.
2. Il sistema legge il programma, le schede degli articoli, i tempi standard di cambio e le modifiche registrate nel log.
3. Il sistema ordina per data limite crescente gli ordini oltre l'orizzonte congelato e verifica che la sequenza rispetti tutte le date.
4. Il sistema chiede al Supervisore se proseguire con la riduzione dei minuti di cambio.
5. Il Supervisore sceglie di proseguire.
6. Il sistema riordina gli ordini oltre l'orizzonte congelato per ridurre i minuti di cambio.
7. Il sistema sposta gli ordini che finirebbero dopo la data limite, cambiando il meno possibile.
8. Il Supervisore decide sulla proposta: Decidere sulla proposta di programma.

### Estensioni
- **1a**. C'è già una proposta in attesa di decisione: il sistema mette la richiesta in coda e la elabora dopo la decisione.
- **1b**. La richiesta è ambigua: il sistema chiede chiarimenti al Supervisore e riprende dal passo 1.
- **1c**. La richiesta è fuori ambito: il sistema lo dice e il caso d'uso termina senza modifiche.
- **2a**. La lettura dei dati non riesce: il sistema segnala l'errore e il caso d'uso termina senza modifiche.
- **3a**. La sequenza per data non rispetta tutte le date: il sistema lo segnala e riprende dal passo 6, perché riducendo i cambi una sequenza valida può ancora esistere.
- **5a**. Il Supervisore sceglie il programma ordinato per data: il sistema riprende dal passo 8.
- **7a**. Nessuna sequenza rispetta tutte le date: il sistema prepara un programma che minimizza il numero di ordini in ritardo e riprende dal passo 8.