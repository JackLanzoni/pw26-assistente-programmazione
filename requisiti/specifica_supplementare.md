# Specifica supplementare

Di seguito tutto ciò che non è espresso nei casi d'uso: funzionalità trasversali, requisiti di qualità e vincoli.

## 1. Introduzione

<!-- Scopo del documento e ambito (harness agentico e server MCP).
     Riferimenti: traccia del PW 26, business case, casi d'uso, glossario. -->
"Le imprese stanno iniziando a integrare nei propri processi gli AI agent: sistemi in cui un modello linguistico di grandi dimensioni (LLM), anziché limitarsi a generare testo, pianifica ed esegue azioni invocando strumenti (tool) messi a disposizione dai sistemi aziendali. Il Model Context Protocol (MCP) è uno standard aperto che definisce in modo uniforme come un sistema espone tool e dati agli agenti, in modo analogo a quanto le API REST fanno per le applicazioni web e mobile. Il modello linguistico, da solo, non è sufficiente: l’affidabilità di un agente dipende in larga misura dal suo harness, ovvero lo strato software che circonda il modello e ne governa l’esecuzione: il ciclo di interazione tra modello e tool, la gestione degli errori, le condizioni di arresto, i controlli sulle azioni con effetti sui dati, il tracciamento delle operazioni." (dal titolo del PROJECT WORK 26)
Nello specifico, si è selezionato il sistema di programmazione degli ordini in produzione di un'industria ceramica, con lo scopo di rendere accessibili le funzionalità del relativo sistema informativo tramite un server MCP, e di sviluppare un harness agentico che utilizzi tali funzionalità per svolgere compiti espressi in linguaggio naturale.

### Convenzioni

<!-- Formato dei requisiti. Proposta di tabella, da ripetere in ogni sezione:

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| R-01 | ... | ... | ... |

ID: prefisso della categoria e numero progressivo.
Fonte: traccia del PW 26 oppure decisione di progetto.
Verifica: come si dimostra che il requisito è soddisfatto (scenario di test,
estratto del log, test unitario, ispezione del codice). Serve al passo 12. -->

## 2. Funzionalità (F)

### 2.1 Log e tracciamento
| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| L-01 | Log di richieste al modello | PW 26 | Ispezione del log di ogni scenario della batteria: ogni richiesta al modello ha una voce la richiesta effettuata al modello |
| L-02 | Log di risposta del modello | PW 26 | Ispezione del log di ogni scenario della batteria: ogni richiesta al modello ha una voce la risposta del modello alla richiesta effettuata |
| L-03 | Log di token utilizzati | PW 26 | Ispezione del log di ogni scenario della batteria: ogni richiesta al modello ha una voce con i token consumati |
| L-04 | Log di invocazione tool | PW 26 | Ispezione del log di ogni scenario della batteria: ogni tool invocato dal modello ha una voce specifica con il nome del tool |
| L-05 | Log di parametri passati al tool | PW 26 | Ispezione del log di ogni scenario della batteria: ogni tool invocato dal modello ha una voce specifica con i parametri passtai al tool |
| L-06 | Log di risultato | PW 26 |  Ispezione del log di ogni scenario della batteria: ogni tool invocato dal modello ha una voce specifica con i risultati della invocazione del tool |

### 2.2 Gestione degli errori

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| E-01 | Invocazione di tool non disponibile | PW 26 | Scenario della batteria con errore indotto nell'invocazione del tool: il ciclo si ferma subito, il log mostra un messaggio di tool non disponibile, l'utente riceve un messaggio di tool non disponibile |
| E-02 | Tool fallito | PW 26 | Scenario della batteria con errore indotto nel tool: il ciclo si ferma subito, il log mostra un messaggio di esecuzione del tool fallita, l'utente riceve un messaggio di  esecuzione del tool fallita |
| E-03 | Tool invocato con parametri errati | PW 26 | Scenario della batteria con errore indotto nell'invocazione del tool con parametri errati: il ciclo si ferma subito, il log mostra un messaggio di parametri errati per il tool, l'utente riceve un messaggio di parametri errati per il tool |

### 2.3 Conferma delle scritture

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| C-01 | Il modello chiede di accedere a un tool di lettura | PW 26 | Il modello per adempiere ad una richiesta chiede di accedere ad un tool di lettura; l'utente garantisce l'accesso al tool con scelta statica |
| C-02 | Il modello chiede di accedere aun tool di scrittura | PW 26 | Il modello per adempiere ad una richiesta chiede di accedere ad un tool di scrittura; l'utente garantisce l'accesso al tool con scelta statica |
| C-03 | Il modello propone una modifica | PW 26 | Il modello scrive sul log di sistema del database la modifica, con la voce 'visualizzazione' FALSO e 'accettazione' FALSO. La modifica scritta è quindi solo una modifica proposta in attesa della valutazione dell'utente |
| C-04 | L'utente visualizza la modifica proposta | PW 26 | L'utente visualizza la modifica proposta e la voce 'visualizzazione' della proposta diventa VERO | 
| C-05 | La modifica proposta è accettata dall'utente | PW 26 | L'utente accetta la modifica con passaggio a VERO nella colonna 'accettazione' e la modifica viene applicata al sistema e viene scritto nella colonna 'data_accettazione' la data di accettazione |
| C-06 | La modifica proposta è rifiutata dall'utente | PW 26 | L'utente non accetta la modifica lasciando FALSO nella colonna 'accettazione' e la modifica non viene applicata al sistema |

## 3. Usabilità (U)

L'utente usa il sistema tramite un'interfaccia web minimale, divisa in viste. Le viste di consultazione sono in lettura e in scrittura: i dati di produzione cambiano solo per iniziativa dell'utente o quando l'utente accetta una proposta (C-05).

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| U-01 | Il sistema offre un'interfaccia web minimale e accessibile da browser | PW 26 | Dimostrazione tramite screenshot: avvio del sistema e apertura dell'interfaccia nel browser |
| U-02 | L'utente scrive la richiesta in linguaggio naturale nella vista di dialogo | PW 26 | Scenario della batteria: la richiesta inserita in screenshot |
| U-03 | L'utente legge la risposta del modello in linguaggio naturale nella vista di dialogo | PW 26 | Scenario della batteria: la risposta compaiono in screenshot |
| U-04 | In caso di errore (E-01, E-02, E-03) la vista di dialogo mostra all'utente il motivo dell'arresto; per E-03, anche i parametri errati | Progetto | Scenari della batteria con errore indotto: screenshot del messaggio |
| U-05 | La vista del programma mostra il programma di produzione; se ci sono proposte in attesa, mostra anche il programma di produzione a fianco | Progetto | Scenario della batteria con una proposta in attesa: screenshot del programma e del programma proposto |
| U-06 | Nella vista delle proposte l'utente apre una proposta e ne legge la motivazione e le modifiche, con il valore vecchio e quello nuovo di ogni casella; l'apertura segna la proposta come visualizzata (C-04) | Progetto | Scenario della batteria: screenshot della proposta aperta; nel database `visualizzazione` passa a VERO |
| U-07 | L'utente accetta o rifiuta una proposta con un comando dell'interfaccia, senza modificare direttamente il database (C-05, C-06) | Progetto | Scenari della batteria con accettazione e con rifiuto: screenshot e stato della proposta nel database |
| U-08 | La vista dell'anagrafica mostra gli articoli e le loro schede tecniche, in sola lettura | Progetto | Dimostrazione con screenshot |
| U-09 | Nelle impostazioni l'utente abilita o disabilita ogni tool con un interruttore (C-01, C-02) | Progetto | Scenario della batteria con un tool disabilitato: nel log non compare nessuna sua esecuzione; screenshot delle impostazioni |
| U-10 | L'utente può modificare manualamente il programma | Progetto | Scenario della batteria: il modello rileva le modifiche dal log di sistema | 

## 4. Affidabilità (R)

### 4.1 Iterazioni e condizioni di arresto

Un'iterazione è un giro del ciclo agentico: una richiesta al modello e l'esecuzione dei tool che quella richiesta invoca. Per ogni richiesta dell'utente il ciclo termina sempre per una delle condizioni elencate sotto, e il log ne registra il motivo.

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| R-01 | Il numero massimo di iterazioni compiute dal modello per ogni richiesta dell'utente è un parametro configurabile (6.2) | PW 26 | Ispezione: il valore si cambia nella configurazione senza modificare il codice 
| R-02 | Arresto per risposta finale: se il modello risponde con un testo senza invocare altri tool, il ciclo termina e l'utente legge la risposta | PW 26 | Scenario della batteria con una richiesta in sola lettura: l'ultima richiesta al modello nel log non ha invocazioni di tool; motivo dell'arresto: risposta finale |
| R-03 | Arresto per limite: raggiunto il numero massimo di iterazioni, il ciclo termina e l'utente riceve un messaggio che la richiesta non è stata completata | PW 26 | Scenario della batteria eseguito con un limite inferiore alle iterazioni necessarie: motivo dell'arresto nel log; screenshot del messaggio |
| R-04 | Arresto per errore: con gli errori (E-01, E-02, E-03) il ciclo termina subito (2.2) | Progetto | Scenari della batteria di E-01, E-02, E-03: motivo dell'arresto nel log |
| R-05 | Arresto per proposta registrata: dopo la scrittura di una proposta (C-03) il ciclo termina e l'utente è avvisato che c'è una proposta da valutare | Progetto | Scenario della batteria con una richiesta che produce una proposta: dopo la scrittura nel log non compaiono altre richieste al modello; motivo dell'arresto: proposta registrata |
| R-06 | Arresto per timeout: se il modello o un tool non risponde entro un tempo massimo configurabile (6.2), il ciclo termina e l'utente è avvisato | Progetto | Scenario della batteria con un ritardo indotto: motivo dell'arresto nel log |
| R-07 | A ogni arresto il log registra il motivo e il numero di iterazioni svolte | PW 26 | Ispezione del log di ogni scenario della batteria: l'ultima voce contiene il motivo e il numero di iterazioni |


### 4.2 Recupero

Le modifiche passano ai dati di produzione solo dal log, al momento dell'accettazione (aggiornamento differito). Ogni scrittura è atomica: avviene per intero oppure non avviene. Un'interruzione, per errore, timeout o arresto improvviso, non lascia quindi dati a metà.

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| R-08 | La scrittura di una proposta (la riga di Log_Sistema e tutte le sue caselle in Log_Modifica_Database) avviene in un'unica transazione: se si interrompe, nel log non resta niente della proposta | Progetto | Test unitario con errore indotto dopo alcune caselle: nel log non c'è né la riga né alcuna casella della proposta |
| R-09 | L'accettazione di una proposta (l'applicazione di tutte le caselle ai dati di produzione e l'aggiornamento di `accettazione` e `data_accettazione`) avviene in un'unica transazione: se si interrompe, i dati di produzione e lo stato della proposta restano come prima | Progetto | Test unitario con errore indotto durante l'accettazione: dati di produzione invariati, proposta ancora in attesa |
| R-10 | La modifica manuale del programma (U-10) e la sua registrazione in Log_Sistema avvengono in un'unica transazione | Progetto | Test unitario con errore indotto dopo l'applicazione della modifica: programma invariato, nessuna riga nel log |
| R-11 | Un arresto del ciclo agentico (R-03, R-04, R-06) non modifica i dati di produzione | Progetto | Scenari della batteria di arresto per limite, errore e timeout: i dati di produzione prima e dopo l'esecuzione coincidono |

## 5. Prestazioni (P)

<!-- La traccia non chiede valori. Eventuali: tempi di risposta, token per
     scenario (misurati nei test, usati nella stima dei costi di esercizio). -->

## 6. Supportabilità (S)

### 6.1 Sostituibilità del modello linguistico

<!-- Traccia: livello di astrazione che consenta di sostituire il modello
     linguistico senza modificare il resto del codice. -->

### 6.2 Configurabilità

<!-- Parametri modificabili senza toccare il codice. -->

## 7. Vincoli di implementazione (+)

<!-- Traccia: linguaggio orientato agli oggetti; ciclo agentico implementato dallo
     studente; ammessi gli SDK ufficiali MCP e le librerie client dei fornitori;
     esclusi i framework agentici (LangChain, LangGraph, CrewAI, AutoGen e simili);
     base dati relazionale popolata con dati sintetici. -->

## 8. Componenti open source (+)

<!-- Componenti di terze parti usati, con la loro licenza. -->

## 9. Interfacce (+)

### 9.1 Interfacce software

<!-- Traccia: server MCP; modello eseguito in locale (es. Ollama) o servizio con
     piano gratuito. Protocolli, trasporto, API del fornitore. -->

## 10. Esercizio (+)

<!-- Gestione del sistema in esercizio: avvio, arresto, conservazione dei log.
     Se non si applica, dirlo con il motivo. -->

## 11. Distribuzione (+)

<!-- Traccia: codice su repository Git con README di installazione ed esecuzione. -->

## 12. Aspetti legali (+)

<!-- Traccia: nessun dato personale reale né dato aziendale riservato.
     Licenza del repository. -->

## 13. Regole di dominio

<!-- Regole del dominio valide per più casi d'uso, oppure rimando a un artefatto
     separato. -->

## 14. Informazioni sui domini di interesse

<!-- Conoscenze del dominio utili a chi sviluppa. Facoltativa. -->