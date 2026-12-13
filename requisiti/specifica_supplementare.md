# Specifica supplementare

Di seguito tutto ciò che non è espresso nei casi d'uso: funzionalità trasversali, requisiti di qualità e vincoli.

## 1. Introduzione

"Le imprese stanno iniziando a integrare nei propri processi gli AI agent: sistemi in cui un modello linguistico di grandi dimensioni (LLM), anziché limitarsi a generare testo, pianifica ed esegue azioni invocando strumenti (tool) messi a disposizione dai sistemi aziendali. Il Model Context Protocol (MCP) è uno standard aperto che definisce in modo uniforme come un sistema espone tool e dati agli agenti, in modo analogo a quanto le API REST fanno per le applicazioni web e mobile. Il modello linguistico, da solo, non è sufficiente: l’affidabilità di un agente dipende in larga misura dal suo harness, ovvero lo strato software che circonda il modello e ne governa l’esecuzione: il ciclo di interazione tra modello e tool, la gestione degli errori, le condizioni di arresto, i controlli sulle azioni con effetti sui dati, il tracciamento delle operazioni." (dal titolo del PROJECT WORK 26). 
Nello specifico, si è selezionato il sistema di programmazione degli ordini in produzione di un'industria ceramica, con lo scopo di rendere accessibili le funzionalità del relativo sistema informativo tramite un server MCP, e di sviluppare un harness agentico che utilizzi tali funzionalità per svolgere compiti espressi in linguaggio naturale.

### Convenzioni

## 2. Funzionalità (F)

### 2.1 Log e tracciamento
| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| F-00 | Il log è strutturato: ogni voce è un record con campi fissi, leggibile da un programma | PW 26 | Uno script legge i log della batteria e ne ricava i token per scenario (P-02) |
| F-01 | Log di richieste al modello | PW 26 | Ispezione del log di ogni scenario della batteria: ogni richiesta al modello ha una voce con la richiesta effettuata al modello |
| F-02 | Log di risposta del modello | PW 26 | Ispezione del log di ogni scenario della batteria: ogni richiesta al modello ha una voce con la risposta del modello alla richiesta effettuata |
| F-03 | Log di token utilizzati | PW 26 | Ispezione del log di ogni scenario della batteria: ogni richiesta al modello ha una voce con i token consumati |
| F-04 | Log di invocazione tool | PW 26 | Ispezione del log di ogni scenario della batteria: ogni tool invocato dal modello ha una voce specifica con il nome del tool |
| F-05 | Log di parametri passati al tool | PW 26 | Ispezione del log di ogni scenario della batteria: ogni tool invocato dal modello ha una voce specifica con i parametri passati al tool |
| F-06 | Log di risultato | PW 26 |  Ispezione del log di ogni scenario della batteria: ogni tool invocato dal modello ha una voce specifica con i risultati della invocazione del tool |
| F-07 | Per ogni richiesta dell'utente il log registra l'istante di inizio e di fine del ciclo | Business case, 4.3 | Ispezione del log di ogni scenario della batteria: la durata *t* si ricava come differenza tra i due istanti |

### 2.2 Gestione degli errori

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| F-08 | Invocazione di tool non disponibile | PW 26 | Scenario della batteria con errore indotto nell'invocazione del tool: il ciclo si ferma subito, il log mostra un messaggio di tool non disponibile, l'utente riceve un messaggio di tool non disponibile |
| F-09 | Tool fallito | PW 26 | Scenario della batteria con errore indotto nel tool: il ciclo si ferma subito, il log mostra un messaggio di esecuzione del tool fallita, l'utente riceve un messaggio di  esecuzione del tool fallita |
| F-10 | Tool invocato con parametri errati | PW 26 | Scenario della batteria con errore indotto nell'invocazione del tool con parametri errati: il ciclo si ferma subito, il log mostra un messaggio di parametri errati per il tool, l'utente riceve un messaggio di parametri errati per il tool |

### 2.3 Conferma delle scritture

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| F-11 | Il modello chiede di accedere a un tool di lettura | PW 26 | Il modello per adempiere ad una richiesta chiede di accedere ad un tool di lettura; l'utente garantisce l'accesso al tool con scelta statica |
| F-12 | Il modello chiede di accedere a un tool di scrittura | PW 26 | Il modello per adempiere ad una richiesta chiede di accedere ad un tool di scrittura; l'utente garantisce l'accesso al tool con scelta statica |
| F-13 | Il modello propone una modifica | PW 26 | Il modello scrive sul log di sistema del database la modifica, con la voce 'visualizzazione' FALSO e 'accettazione' FALSO. La modifica scritta è quindi solo una modifica proposta in attesa della valutazione dell'utente |
| F-14 | L'utente visualizza la modifica proposta tramite visualizzaProposta(proposta) | PW 26 | L'utente visualizza la modifica proposta e la voce 'visualizzazione' della proposta diventa VERO | 
| F-15 | La modifica proposta è accettata dall'utente | PW 26 | L'utente accetta la modifica con cambiamento a VERO nella colonna 'accettazione' e la modifica viene applicata al sistema e viene scritto nella colonna 'data_accettazione' la data di accettazione. Solo su una proposta già vista |
| F-16 | La modifica proposta è rifiutata dall'utente | PW 26 | L'utente rifiuta la proposta: accettazione resta FALSO, data_accettazione riceve la data del rifiuto e la modifica non viene applicata. Solo su una proposta già vista |

L'accettazione (F-15) è la conferma human-in-the-loop richiesta dalla traccia: il modello scrive solo proposte in attesa, e i dati di produzione cambiano solo dopo l'accettazione. Il rifiuto (F-16) corrisponde allo scenario "conferma negata".

### 2.4 Ruoli e controllo accessi

Gli attori sono quelli dei casi d'uso. Nel documento "utente" indica il Supervisore Programmazione, salvo dove è indicato un altro ruolo. Il Commerciale non usa il sistema: interagisce solo con il Supervisore.

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| F-18 | Ogni persona accede con credenziali proprie, associate a un ruolo (Supervisore Programmazione o Produzione); il sistema concede solo le funzioni del ruolo | Progetto | Scenario: accesso come Produzione, la modifica e la decisione sulle proposte non sono disponibili; accesso come Supervisore, sono disponibili tutte le funzioni |
| F-19 | Il Supervisore Programmazione usa tutte le funzioni: richieste al modello, decisione sulle proposte, modifica manuale, configurazione | Casi d'uso | Scenari della batteria |
| F-20 | La Produzione consulta il programma in sola lettura (UC9) e non invia richieste al modello | Casi d'uso | Scenario con accesso come Produzione: vista di dialogo e comandi di modifica non disponibili |
| F-21 | Il modello linguistico propone soltanto: non ha tool per accettare, rifiutare o modificare direttamente i dati di produzione. Il modello linguistico non può visualizzare una proposta | Progetto | Ispezione dell'elenco dei tool esposti al modello (IF-02): nessun tool di accettazione |
| F-22 | In ogni riga di Log_Sistema il campo `utente` lo assegna il sistema: il ruolo con cui si è effettuato l'accesso, oppure il modello per le proposte dell'agente | Progetto | Ispezione del log dopo gli scenari: ogni riga riporta il ruolo che l'ha prodotta |
| F-23 | Le password sono conservate solo in forma di hash; gli utenti di prova sono fittizi e creati dallo script della base dati (O-05) | Progetto | Ispezione della base dati: nessuna password in chiaro |

## 3. Usabilità (U)

L'utente utilizza il sistema tramite un'interfaccia web minimale, divisa in viste. Le viste di consultazione sono in lettura; per la scrittura, invece, i dati di produzione possono cambiare solo per iniziativa dell'utente così come se l'utente accetta una proposta (F-15). La scrittura dei dati in tabella avviene solo tramite il log di sistema.

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| U-01 | Il sistema mostra un'interfaccia web per browser | PW 26 | Dimostrazione tramite screenshot: avvio del sistema e apertura dell'interfaccia nel browser |
| U-02 | L'utente scrive la richiesta in linguaggio naturale nella vista di dialogo | PW 26 | Scenario della batteria: la richiesta inserita in screenshot |
| U-03 | L'utente legge la risposta del modello in linguaggio naturale nella vista di dialogo | PW 26 | Scenario della batteria: la risposta compare in screenshot |
| U-04 | In caso di errore (F-08, F-09, F-10) la vista di dialogo mostra all'utente il motivo dell'arresto; per F-10, anche i parametri errati | Progetto | Scenari della batteria con errore indotto: screenshot del messaggio |
| U-05 | La vista del programma mostra il programma di produzione; se ci sono proposte in attesa, mostra anche il programma proposto a fianco | Progetto | Scenario della batteria con una proposta in attesa: screenshot del programma e del programma proposto |
| U-06 | Nella vista delle proposte l'utente apre una proposta e ne legge la motivazione e le modifiche, con il valore vecchio e quello nuovo di ogni casella; l'apertura segna la proposta come visualizzata (F-14). La visualizzazione può avvenire anche dalla vista di dialogo e dalla tabella del log | Progetto | Scenario della batteria: screenshot della proposta aperta; nel database `visualizzazione` passa a VERO |
| U-07 | L'utente accetta o rifiuta una proposta con un comando dell'interfaccia (F-15, F-16) | Progetto | Scenari della batteria con accettazione e con rifiuto: screenshot e stato della proposta nel database |
| U-08 | La vista dell'anagrafica mostra gli articoli e le loro schede tecniche, in sola lettura | Progetto | Dimostrazione con screenshot |
| U-09 | Nelle impostazioni l'utente abilita o disabilita ogni tool con un interruttore (F-11, F-12) | Progetto | Scenario della batteria con un tool disabilitato: nel log non compare nessuna sua esecuzione; screenshot delle impostazioni |
| U-10 | L'utente può modificare manualmente il programma | Progetto | Scenario della batteria: la modifica è applicata e registrata in Log_Sistema con visualizzazione e accettazione a VERO e data_accettazione uguale a data_modifica | 
 |U-11 | L'utente accede con le proprie credenziali prima di qualsiasi altra vista | Progetto | Dimostrazione tramite screenshot: avvio del sistema e apertura dell'interfaccia nel browser e inserimento delle credenziali |

## 4. Affidabilità (R)

### 4.1 Iterazioni e condizioni di arresto

Un'iterazione è un giro del ciclo agentico: una richiesta al modello e l'esecuzione dei tool che quella richiesta invoca. Per ogni richiesta dell'utente il ciclo termina sempre per una delle condizioni elencate sotto, e il log ne registra il motivo.

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| R-01 | Per evitare cicli infiniti, il numero massimo di iterazioni compiute dal modello per ogni richiesta dell'utente è un parametro configurabile (6.2) | PW 26 | Ispezione: il valore si cambia nella configurazione senza modificare il codice |
| R-02 | Arresto per risposta finale: se il modello risponde con un testo senza invocare altri tool, il ciclo termina e l'utente legge la risposta | PW 26 | Scenario della batteria con una richiesta in sola lettura: l'ultima richiesta al modello nel log non ha invocazioni di tool; motivo dell'arresto: risposta finale |
| R-03 | Arresto per limite: raggiunto il numero massimo di iterazioni, il ciclo termina e l'utente riceve un messaggio che la richiesta non è stata completata | PW 26 | Scenario della batteria eseguito con un limite inferiore alle iterazioni necessarie: motivo dell'arresto nel log; screenshot del messaggio |
| R-04 | Arresto per errore: con gli errori (F-08, F-09, F-10) il ciclo termina subito (2.2) | Progetto | Scenari della batteria di F-08, F-09, F-10: motivo dell'arresto nel log |
| R-05 | Arresto per proposta registrata: dopo la scrittura di una proposta (F-13) il ciclo termina e l'utente è avvisato che c'è una proposta da valutare | Progetto | Scenario della batteria con una richiesta che produce una proposta: dopo la scrittura nel log non compaiono altre richieste al modello; motivo dell'arresto: proposta registrata |
| R-06 | Arresto per timeout: se il modello o un tool non risponde entro un tempo massimo configurabile (6.2), il ciclo termina e l'utente è avvisato | Progetto | Scenario della batteria con un ritardo indotto: motivo dell'arresto nel log |
| R-07 | A ogni arresto il log registra il motivo e il numero di iterazioni svolte | PW 26 | Ispezione del log di ogni scenario della batteria: l'ultima voce contiene il motivo e il numero di iterazioni |


### 4.2 Recupero

Le modifiche passano ai dati di produzione solo dal log, al momento dell'accettazione con un aggiornamento differito. Ogni scrittura è atomica: avviene per intero oppure non avviene. Un'interruzione, per errore, timeout o arresto improvviso, non deve lasciare modifiche ai dati a metà.

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| R-08 | La scrittura di una proposta (la riga di Log_Sistema e tutte le sue caselle in Log_Modifica_Database) avviene in un'unica transazione: se si interrompe, nel log non resta niente della proposta | Progetto | Test unitario con errore indotto dopo alcune caselle: nel log non c'è né la riga né alcuna casella della proposta |
| R-09 | L'accettazione di una proposta (l'applicazione di tutte le caselle ai dati di produzione e l'aggiornamento di `accettazione` e `data_accettazione`) avviene in un'unica transazione: se si interrompe, i dati di produzione e lo stato della proposta restano come prima | Progetto | Test unitario con errore indotto durante l'accettazione: dati di produzione invariati, proposta ancora in attesa |
| R-10 | La modifica manuale del programma (U-10) e la sua registrazione in Log_Sistema avvengono in un'unica transazione | Progetto | Test unitario con errore indotto dopo l'applicazione della modifica: programma invariato, nessuna riga nel log |
| R-11 | Un arresto del ciclo agentico (R-03, R-04, R-06) non modifica i dati di produzione | Progetto | Scenari della batteria di arresto per limite, errore e timeout: i dati di produzione prima e dopo l'esecuzione coincidono |

## 5. Prestazioni (P)

Per la durata dell'esecuzione la soglia viene dal business case (punto 4.1): il ciclo ideale è realizzabile se `5/p + t ≤ 12` minuti per richiesta, dove *p* è la quota di proposte corrette al primo tentativo e *t* la durata dell'esecuzione dell'agente. Le misure valgono per la macchina e il modello usati nei test, che il resoconto dei test indica.
Le grandezze si misurano con la batteria di test. 

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| P-01 | Per le richieste che producono una proposta, la durata media *t* e la quota *p* di proposte corrette al primo tentativo soddisfano `5/p + t ≤ 12` minuti | Business case, 4.1 | Batteria di test: *t* dal log (F-07), *p* dagli esiti degli scenari; il calcolo è riportato nell'analisi critica, anche se la disuguaglianza non è soddisfatta |
| P-02 | Per ogni scenario si ricavano dal log i token consumati in ingresso e in uscita, sommando le voci di F-03 | PW 26; business case, 4.3 | Batteria di test: tabella dei token per scenario, usata nella stima del costo di esercizio |

Se il modello gira in locale, la potenza assorbita durante l'inferenza (*P* nel business case, 4.3) si misura fuori dal sistema, con un wattmetro o con gli strumenti del sistema operativo: è una misura dei test, non un requisito del software.

## 6. Supportabilità (S)

### 6.1 Sostituibilità del modello linguistico

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| S-01 | Il back-end del modello (Ollama, llama.cpp o un servizio cloud con piano gratuito), il suo indirizzo e il nome del modello si scelgono nella configurazione (6.2), senza modificare il resto del codice | PW 26 | La stessa batteria di test, o un suo sottoinsieme, viene eseguita su almeno due back-end partendo dallo stesso commit e cambiando solo la configurazione; il log di ogni esecuzione riporta il back-end e il modello usati (S-02) |
| S-02 | All'inizio di ogni esecuzione il log registra il back-end (Ollama, llama.cpp o servizio cloud) e il nome del modello usati | PW 26 | Ispezione del log di ogni scenario della batteria: la prima voce riporta il back-end e il modello |

### 6.2 Configurabilità

I parametri seguenti si modificano nella configurazione, senza modificare il codice.

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| S-03 | Numero massimo di iterazioni per richiesta (R-01) | PW 26 | Scenario di R-03 eseguito dallo stesso commit con un limite diverso: cambia solo la configurazione |
| S-04 | Tempo massimo di risposta del modello e dei tool (R-06) | Progetto | Scenario di R-06 eseguito con un timeout ridotto: cambia solo la configurazione |
| S-05 | Back-end, indirizzo e nome del modello (S-01) | PW 26 | Come S-01 |
| S-06 | Abilitazione di ogni tool (U-09) | Progetto | Scenario di U-09: il tool si disabilita dalle impostazioni, senza modificare il codice |

## 7. Vincoli di implementazione (+)

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| I-01 | Il sistema (server MCP, harness, interfaccia) è scritto in Python, linguaggio orientato agli oggetti | PW 26 | Ispezione del repository |
| I-02 | Il ciclo agentico è implementato dall'autore. Sono ammessi solo l'SDK ufficiale MCP e le librerie client dei fornitori di modelli; sono esclusi i framework agentici (LangChain, LangGraph, CrewAI, AutoGen e simili) | PW 26 | Ispezione delle dipendenze del progetto (nessun framework agentico) e del codice del ciclo nel repository |
| I-03 | La base dati è relazionale (SQLite) e popolata con dati sintetici | PW 26 | Ispezione dello schema e dello script che genera i dati |

## 8. Componenti open source (+)

Componenti di terze parti usati dal sistema. L'elenco corrisponde alle dipendenze dichiarate nel progetto, dove sono fissate anche le versioni.

| Componente | Uso nel progetto | Licenza |
| --- | --- | --- |
| Python | Linguaggio del sistema (I-01) | PSF License |
| SDK MCP per Python (`mcp`) | Server MCP e client MCP dell'harness (I-02) | MIT |
| SQLite | Base dati relazionale (I-03) | Pubblico dominio |
| Ollama | Back-end locale del modello (S-01) | MIT |
| llama.cpp (`llama-server`) | Back-end locale del modello (S-01) | MIT |
| `openai` | Client per gli endpoint compatibili con OpenAI (adattatore del modello) | Apache 2.0 |
| `ollama` | Client per l'API nativa di Ollama (adattatore del modello) | MIT |
| Gradio | Vista di dialogo (U-02, U-03) | Apache 2.0 |
| Flask | Viste del programma, delle proposte e dell'anagrafica (U-05–U-10) | BSD-3-Clause |
| Bootstrap | Aspetto grafico delle viste Flask | MIT |
| pytest | Test unitari (R-08–R-10) | MIT |
| Modelli linguistici | Scelti con la batteria di test | Da indicare per ciascun modello: i pesi hanno licenze proprie, non sempre open source |

Il servizio cloud non è un componente open source ed è descritto nella sezione 9.

## 9. Interfacce (+)

### 9.1 Interfacce software

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| IF-01 | L'harness e il server MCP comunicano con il protocollo MCP (messaggi JSON-RPC 2.0) sul trasporto stdio: l'harness avvia il server come sottoprocesso | Progetto | Ispezione del codice; le invocazioni dei tool compaiono nel log (F-04–F-06) |
| IF-02 | Il server dichiara ogni tool con nome, descrizione e schema JSON dei parametri; l'harness ottiene l'elenco dei tool dal server, senza conoscerli in anticipo | PW 26 | Ispezione con MCP Inspector: elenco dei tool e relativi schemi |
| IF-03 | Back-end Ollama: API HTTP locale, tramite l'endpoint compatibile con OpenAI oppure l'API nativa | Progetto | Batteria eseguita su Ollama (S-01) |
| IF-04 | Back-end llama.cpp: `llama-server` locale con API HTTP compatibile con OpenAI, avviato con l'opzione `--jinja` che abilita la chiamata ai tool | Progetto | Batteria eseguita su llama.cpp (S-01) |
| IF-05 | Servizio cloud con piano gratuito: API HTTPS del fornitore. La chiave di accesso sta in un file `.env` escluso dal repository | PW 26 | Ispezione: la chiave non compare nel repository né nella sua storia; batteria eseguita sul servizio cloud (S-01) |
| IF-06 | Base dati: file SQLite letto e scritto solo dal back-end, con il modulo `sqlite3` della libreria standard, in modalità WAL per l'accesso dai due processi (Gradio e Flask) | Progetto | Ispezione della connessione; scenario con la vista di dialogo e le viste Flask usate insieme |

## 10. Esercizio (+)

Il sistema è dimostrativo: gira su una sola macchina, con un solo utente per volta.

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| O-01 | Il sistema (Gradio, Flask, back-end e server MCP) gira in un container Docker. Il modello resta fuori dal container: back-end locale sull'host oppure servizio cloud, che è la scelta predefinita (S-01) | Progetto | Dimostrazione: avvio su una macchina con il solo Docker installato, seguendo il README; screenshot delle due interfacce |
| O-02 | Un solo comando avvia il sistema e uno lo arresta; l'harness avvia da sé il server MCP (IF-01) | Progetto | Dimostrazione con i comandi del README |
| O-03 | Al primo avvio una procedura guidata configura il back-end del modello (servizio, indirizzo, modello, chiave): scrive la configurazione (6.2) e salva la chiave nel file `.env` (IF-05) | Progetto | Dimostrazione: configurazione completata con la procedura guidata, senza modificare file a mano; la chiave non compare nel repository |
| O-04 | I log di tracciamento si conservano in file locali, uno per esecuzione; i log della batteria di test si salvano nel repository | Progetto | Ispezione della cartella dei log e del repository |
| O-05 | Uno script ricrea da zero la base dati con i dati sintetici, usando un seme fisso: ogni esecuzione produce gli stessi dati | Progetto | Test: due esecuzioni successive dello script producono basi dati con lo stesso contenuto |

Non si applicano: monitoraggio, backup periodici, accesso di più utenti contemporanei, alta disponibilità. Il sistema serve a dimostrare il funzionamento dell'agente, non a sostenere un esercizio reale.

**Estensione, dopo il project work.** Una beta con tester esterni, per raccogliere formulazioni reali delle richieste. Il tester esporta il proprio log dall'interfaccia e lo invia di sua iniziativa, dopo aver accettato un modulo di consenso conforme al GDPR. I dati sono pseudonimizzati, e il modulo indica che le richieste passano dal fornitore del servizio cloud.

## 11. Distribuzione (+)

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| D-01 | Il codice di back-end, server MCP e harness sta in un repository Git, privato durante lo sviluppo e pubblico dal caricamento dell'elaborato | PW 26 | Link al repository nell'elaborato |
| D-02 | Il README contiene le istruzioni di installazione ed esecuzione | PW 26 | Dimostrazione: installazione su una macchina pulita seguendo solo il README |
| D-03 | Il repository contiene i file per costruire e avviare il container (O-01) | Progetto | Ispezione del repository; dimostrazione di O-01 |
| D-04 | Le dipendenze (sezione 8) sono dichiarate in un file del progetto, con le versioni fissate | Progetto | Ispezione del file delle dipendenze; installazione da zero (D-02) |
| D-05 | Il README dichiara l'uso di assistenti AI e il metodo di lavoro, con la convenzione J / C→J / C | PW 26 | Ispezione del README |

## 12. Aspetti legali (+)

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| LG-01 | Nessun dato personale reale né dato aziendale riservato: valori, codici, schede e nomenclature sono inventati | PW 26 | Ispezione del generatore dei dati; verifica di riservatezza dell'intera storia del repository prima di renderlo pubblico |
| LG-02 | Nessun segreto (chiavi di accesso, credenziali) nel repository né nella sua storia | Progetto | Ispezione della storia del repository prima della pubblicazione |
| LG-03 | Il repository è distribuito con la licenza PolyForm Noncommercial 1.0.0, compatibile con quelle dei componenti (sezione 8): studio, ricerca e prove sono liberi; l'uso commerciale richiede una licenza separata dall'autore. Il README ha una sezione "Licenza e uso commerciale" con un contatto | Progetto | Ispezione del file `LICENSE` e del README prima che il repository diventi pubblico |
| LG-04 | I servizi cloud si usano secondo i termini del fornitore; ai servizi gratuiti non si inviano dati personali o riservati | Progetto | Ispezione: la batteria usa solo dati sintetici |
| LG-05 | I pesi dei modelli usati nei test si usano secondo le rispettive licenze (sezione 8) | Progetto | Ispezione delle licenze dei modelli usati |

## 13. Regole di dominio

Le regole di integrità dei dati sono nella tabella dei vincoli dello schema ER. Qui si raccolgono le regole di dominio che valgono per più casi d'uso.

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| RD-01 | Solo il Supervisore fa entrare modifiche nei dati di produzione: direttamente (U-10) oppure accettando una proposta del modello (F-15) | Progetto | Scenari della batteria: nessuna modifica dei dati di produzione senza una riga di Log_Sistema accettata |
| RD-02 | Una proposta alla volta: mentre una proposta è in attesa, il sistema non accetta testi del Supervisore e non chiama il modello. Si può inserire una nuova richiesta dell'utente solo dopo l'accettazione o il rifiuto, così ogni proposta parte dai dati accettati | Progetto | Scenario della batteria con una proposta in attesa: il testo inserito non viene accettato e nel log di tracciamento non compare nessuna richiesta al modello; dopo la decisione, una nuova richiesta viene accettata e la proposta che ne nasce parte dai dati aggiornati |
| RD-03 | Una proposta si accetta o si rifiuta per intero. Per tenerne solo una parte, o per cambiarla, il Supervisore la rifiuta e scrive le sue indicazioni nella stessa sessione; il modello prepara una proposta nuova | Progetto | Scenario della batteria con un rifiuto seguito da una nuova richiesta con indicazioni (per esempio escludere un articolo in UC4): nel log di sistema la prima proposta risulta rifiutata e la seconda è una riga nuova che rispetta le indicazioni |
| RD-04 | L'orizzonte congelato non si modifica senza l'autorizzazione del Supervisore | Business case, 3.3 | Scenari della batteria: nelle proposte non autorizzate le voci dell'orizzonte congelato restano invariate |

## 14. Informazioni sui domini di interesse

Il dominio è la programmazione della produzione in un'industria ceramica fittizia: una linea produttiva (pressa, essiccatoio, smalteria), un programma di produzione con un orizzonte congelato, cambi di allestimento con tempi standard di cambio per reparto. Il contesto e il processo attuale sono descritti nel business case (punti 1 e 3); i termini del dominio sono definiti nel glossario.