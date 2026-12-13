## Caso d'uso 1: Programmare una richiesta di materiale

**Sistema**: Assistente alla programmazione della produzione
**Livello**: obiettivo dell'utente
**Attore primario**: Supervisore Programmazione
**Attore secondario**: Modello linguistico

### Parti interessate
- **Supervisore**: vuole una data affidabile per consegnare il materiale.
- **Commerciale**: vuole una data di evasione da comunicare al cliente.

### Innesco
Il Commerciale chiede al Supervisore una quantità di un articolo entro una data.
 Lo scambio avviene fuori dal sistema.

### Garanzie
- **Garanzia minima**: senza l'accettazione del Supervisore, programma e giacenza non cambiano. Ogni passo è registrato nel log.
- **Garanzia di successo**: il Supervisore sa se la giacenza copre la richiesta o, in caso contrario, la data prevista di fine produzione. Con l'accettazione, programma e giacenza sono aggiornati e la decisione è nel log.

### Scenario principale
1. Il Supervisore riceve una richiesta.
2. Il Supervisore scrive o inoltra la richiesta in linguaggio naturale al sistema.
3. Il sistema ricava articolo, quantità e data limite.
4. Il sistema legge la giacenza dell'articolo, il programma e le modifiche registrate nel log.
5. Il sistema rileva che la giacenza non copre la richiesta e prepara l'inserimento di un nuovo LOTTO.
6. Il sistema calcola la data prevista di fine produzione del LOTTO e la confronta con la data limite.
7. Il sistema presenta la proposta: le modifiche, il prospetto del nuovo programma e la data prevista.
8. Il Supervisore visualizza la proposta.
9. Il Supervisore accetta la proposta.
10. Il sistema applica le modifiche e registra la decisione nel log.
11. Il Supervisore risponde alla richiesta.

### Estensioni
- **3a**. La richiesta è ambigua, per esempio un nome che corrisponde a più articoli o più richieste di materiale nello stesso testo o una data relativa: il sistema chiede chiarimenti al Supervisore e riprende dal passo 2.
- **3b**. La richiesta è fuori ambito: il sistema lo dice e il caso d'uso termina senza modifiche.
- **4a**. La lettura dei dati non riesce: il sistema segnala l'errore e il caso d'uso termina senza modifiche.
- **5a**. La giacenza copre la richiesta e il residuo resta sopra la giacenza minima: il sistema prepara la riduzione della giacenza e riprende dal passo 7.
- **5b**. La giacenza copre la richiesta, il residuo scende sotto la giacenza minima e a programma non c'è una ROTAZIONE che basti a ripristinarla: oltre alla riduzione della giacenza, il sistema prepara l'inserimento di una ROTAZIONE, oppure la correzione della quantità di quella esistente, e riprende dal passo 7.
- **5c**. La giacenza non copre la richiesta, ma la ROTAZIONE a programma basta a coprirla: il sistema prepara la ripartizione di una parte della ROTAZIONE in un nuovo LOTTO e riprende dal passo 6.
- **6a**. La data prevista supera la data limite: il sistema lo segnala nella proposta e riprende dal passo 7.
- **9a**. Il Supervisore rifiuta la proposta: il sistema registra il rifiuto e gli chiede cosa cambiare.
  - **9a1**. Il Supervisore dà indicazioni su cosa cambiare: il sistema prepara una nuova proposta tenendone conto e riprende dal passo 7.
  - **9a2**. Il Supervisore annulla e procede manualmente: il programma resta invariato, la giacenza non viene cambiata.
- **10a**. L'applicazione delle modifiche non riesce: il sistema lo segnala, la proposta resta in attesa e si riprende dal passo 9