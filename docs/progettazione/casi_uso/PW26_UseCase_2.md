## Caso d'uso 2: Adeguare il programma a un problema della Produzione

**Sistema**: Assistente alla programmazione della produzione
**Livello**: obiettivo dell'utente
**Attore primario**: Supervisore Programmazione
**Attore secondario**: Modello linguistico

### Parti interessate
- **Supervisore**: vuole un programma che regga nonostante il problema.
- **Produzione**: vuole un programma realizzabile con la risorsa ferma.
- **Commerciale**: vuole sapere quali consegne slittano.

### Innesco
La Produzione comunica al Supervisore un'esigenza di modifica dovuta alla situazione contingente. Lo scambio avviene fuori dal sistema.

### Garanzie
- **Garanzia minima**: senza l'accettazione del Supervisore, il programma non cambia. Ogni passo è registrato nel log.
- **Garanzia di successo**: il Supervisore ha un programma realizzabile nonostante il problema, con gli eventuali ordini in ritardo indicati. Con l'accettazione, il programma è aggiornato e la decisione è nel log.

### Scenario principale
1. Il Supervisore riceve dalla Produzione un'esigenza di modifica: guasto bloccante, guasto parziale o mancanza di un semilavorato.
2. Il Supervisore chiede al sistema una soluzione, in linguaggio naturale.
3. Il sistema ricava il tipo di problema, la risorsa coinvolta e da quando sarà di nuovo disponibile.
4. Il sistema individua le schede colpite e gli ordini a programma che le usano.
5. Il sistema verifica che nessun ordine colpito sia nell'orizzonte congelato.
6. Il sistema prepara un programma che minimizza il numero di ordini in ritardo.
7. Il Supervisore decide sulla proposta: Decidere sulla proposta di programma.

### Estensioni
- **3a**. C'è già una proposta in attesa di decisione: il sistema mette la richiesta in coda e la elabora dopo la decisione.
- **3b**. La richiesta è ambigua, per esempio la risorsa non è identificabile o manca la data di ripartenza: il sistema chiede chiarimenti al Supervisore e riprende dal passo 2.
- **3c**. La richiesta è fuori ambito: il sistema lo dice e il caso d'uso termina senza modifiche.
- **4a**. La lettura dei dati non riesce: il sistema segnala l'errore e il caso d'uso termina senza modifiche.
- **5a**. Il problema riguarda l'orizzonte congelato:
  - **5a1**. Il sistema segnala al Supervisore che bisogna intervenire sull'orizzonte congelato.
  - **5a2**. Il Supervisore autorizza i cambiamenti: il sistema riprende dal passo 6 e può modificare anche l'orizzonte congelato.
  - **5a2a**. Il Supervisore blocca il processo:
    - **5a2a1**. Il sistema gli chiede indicazioni su come ordinare.
    - **5a2a2**. Il Supervisore dà indicazioni: il sistema rifà la proposta tenendone conto e riprende dal passo 7.
    - **5a2a2a**. Il Supervisore procede manualmente: il sistema registra la decisione e il programma resta invariato.
- **6a**. Spostando solo gli ordini colpiti, nessun ordine va in ritardo: il sistema sposta solo quelli, senza riordinare il resto del programma, e riprende dal passo 7. Con un guasto bloccante tutto il programma slitta nel tempo e l'ordine resta lo stesso; con un guasto parziale o un semilavorato mancante, gli ordini colpiti passano dopo la data in cui la risorsa torna disponibile.