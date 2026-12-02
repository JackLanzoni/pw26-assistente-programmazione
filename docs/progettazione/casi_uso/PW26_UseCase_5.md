## Caso d'uso 5: Decidere sulla proposta di programma

**Sistema**: Assistente alla programmazione della produzione
**Livello**: sottofunzione
**Incluso da**: Adeguare il programma a un problema della Produzione; Riordinare il programma di produzione
**Attore primario**: Supervisore Programmazione
**Attore secondario**: Modello linguistico

### Precondizione
Il sistema ha preparato una proposta di nuovo programma.

### Garanzie
- **Garanzia minima**: senza l'accettazione del Supervisore, il programma non cambia. Ogni passo è registrato nel log.
- **Garanzia di successo**: con l'accettazione, il programma è aggiornato e la decisione è nel log.

### Scenario principale
1. Il sistema presenta la proposta: le modifiche, il prospetto del nuovo programma, i minuti di cambio e gli eventuali ordini in ritardo.
2. Il Supervisore verifica la proposta e la conferma.
3. Il sistema applica le modifiche e registra la decisione nel log.

### Estensioni
- **2a**. Il Supervisore rifiuta la proposta con il numero minimo di ordini in ritardo, e almeno un ordine è in ritardo: il sistema prepara un programma che minimizza il ritardo totale e riprende dal passo 1.
- **2b**. Il Supervisore rifiuta una proposta senza ordini in ritardo, la proposta con il ritardo totale minimo, oppure una proposta rifatta con le sue indicazioni:
  - **2b1**. Il sistema gli chiede indicazioni su come ordinare.
  - **2b2**. Il Supervisore dà indicazioni: il sistema rifà la proposta tenendone conto e riprende dal passo 1.
  - **2b2a**. Il Supervisore procede manualmente: il sistema registra il rifiuto e il programma resta invariato.