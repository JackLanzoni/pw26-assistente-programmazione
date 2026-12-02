## Caso d'uso: Cambiare lo scenario produttivo

**Sistema**: Assistente alla programmazione della produzione
**Livello**: obiettivo dell'utente
**Attore primario**: Supervisore Programmazione

Il Supervisore crea un nuovo scenario produttivo, per esempio per ferie, uno sciopero o un fermo coatto, oppure ne rimette in vigore uno esistente. Lo fa con un comando diretto, senza il modello, indicando i parametri di produzione, i giorni lavorativi con i turni e i giorni festivi. Il sistema controlla i vincoli dello scenario e del calendario. Se sono rispettati, il nuovo scenario diventa quello in vigore e la modifica è registrata nel log come già accettata. Se un vincolo non è rispettato, il sistema rifiuta lo scenario e indica quale vincolo manca. Il cambio fa partire il controllo del programma: il sistema notifica al Supervisore che lo scenario è cambiato e, se le date non tengono più, che il programma va riordinato.

## Caso d'uso: Modificare il programma manualmente

**Sistema**: Assistente alla programmazione della produzione
**Livello**: obiettivo dell'utente
**Attore primario**: Supervisore Programmazione

Il Supervisore modifica direttamente il programma, senza il modello: per esempio sposta un ordine nella sequenza o corregge una quantità da produrre. Il sistema controlla i vincoli di integrità, per esempio una sola ROTAZIONE per articolo e una quantità da produrre non minore di quella richiesta. Se sono rispettati, registra le modifiche nel database e nel log come già accettate; se no, rifiuta la modifica e indica quale vincolo manca. Ogni modifica fa partire il controllo del programma, con le notifiche di riempimento insufficiente o di date non rispettate. È il caso d'uso in cui arrivano le uscite "procede manualmente" e "flusso tradizionale" delle altre schede.

## Caso d'uso: Consultare il programma

**Sistema**: Assistente alla programmazione della produzione
**Livello**: obiettivo dell'utente
**Attori primari**: Produzione, Supervisore Programmazione

La Produzione o il Supervisore visualizzano il programma in vigore, cioè con le sole modifiche accettate: la sequenza degli ordini con articolo, quantità, inizio e fine previsti, data limite, eventuali ritardi e il confine dell'orizzonte congelato. La consultazione non modifica niente e non passa dal modello.