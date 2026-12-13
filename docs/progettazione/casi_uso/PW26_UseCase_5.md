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
2. Il Supervisore verifica la proposta e la accetta.
3. Il sistema applica le modifiche e registra la decisione nel log.

### Estensioni
- **2a**. Il Supervisore rifiuta la proposta: il sistema registra il rifiuto e gli chiede cosa cambiare.
  - **2a1**. Il Supervisore dà indicazioni, per esempio di minimizzare il ritardo totale invece del numero di ordini in ritardo: il sistema prepara una nuova proposta tenendone conto e riprende dal passo 1.
  - **2a2**. Il Supervisore annulla e procede manualmente: il programma resta invariato.