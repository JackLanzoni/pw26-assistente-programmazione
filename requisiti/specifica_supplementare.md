# Specifica supplementare

Di seguito tutto ciò che non è espresso nei casi d'uso: funzionalità trasversali, requisiti di qualità e vincoli.

## 1. Introduzione

Il sistema assiste il Supervisore della programmazione di un'azienda ceramica fittizia. Il Supervisore scrive una richiesta in linguaggio naturale; l'agente legge giacenze e programma tramite un server MCP, fa calcolare ai tool che cosa produrre e registra una proposta. Il programma cambia solo dopo l'accettazione.

**Perimetro realizzato.** La richiesta di materiale (UC1), con la decisione sulla proposta (UC5). Del riassortimento (UC4) c'è la verifica del riempimento. Gli altri casi d'uso sono progettati ma non realizzati. Il sistema è una dimostrazione: un computer, un utente alla volta, senza accesso con password.

### Convenzioni

- **ID**: un requisito conserva il suo codice anche quando il testo cambia, perché lo citano il codice, le schede dei tool, il ciclo agentico e il glossario. Un codice che manca in una sezione è nella sezione 15.
- **Fonte**: PW 26 è la traccia; Progetto è una scelta dell'autore.
- **Verifica**: il test, lo scenario o il file da cui si controlla il requisito. I test sono in `tests/`. Gli scenari 1–12 sono nelle cartelle `docs/prove/modello_*`, i 13–17 in `docs/prove/terminale_2027-01-02`.
- La sezione 15 raccoglie i requisiti progettati e non realizzati.

## 2. Funzionalità (F)

### 2.1 Log e tracciamento

Il log di tracciamento è un file CSV per ogni esecuzione del programma, una riga per evento, con le colonne `timestamp`, `request`, `iteration`, `event`, `tool`, `content`, `input_tokens`, `output_tokens`.

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| F-00 | Il log è strutturato: ogni voce è un record con campi fissi, leggibile da un programma | PW 26 | `test_logger.py`; i CSV in `docs/prove` |
| F-01 | Log di ogni richiesta al modello, con la conversazione inviata e i tool offerti | PW 26 | Evento `model_request`; `test_6_log_con_un_tool` |
| F-02 | Log di ogni risposta del modello | Progetto | Evento `model_response` |
| F-03 | Log dei token in ingresso e in uscita, per ogni chiamata al modello e in totale per richiesta | PW 26 | Eventi `model_response` e `request_end` |
| F-04 | Log di ogni tool chiesto dal modello | PW 26 | Evento `tool_call`, colonna `tool` |
| F-05 | Log dei parametri passati al tool, come li ha scritti il modello | PW 26 | Evento `tool_call`, colonna `content` |
| F-06 | Log del risultato del tool. Se il tool fallisce, il motivo è nella voce di fine richiesta | PW 26 | Eventi `tool_result` e `request_end`; scenario 15 |
| F-07 | Per ogni richiesta dell'utente il log registra l'istante di inizio e di fine del ciclo | Business case, 4.3 | Eventi `user_request` e `request_end`: la durata *t* è la differenza tra i due istanti |
| F-24 | Il log registra la proposta mostrata, la decisione del Supervisore e l'esito dell'applicazione | Progetto | Eventi `waiting_proposal`, `proposal_accepted`, `proposal_rejected`, `database_adjusted`, `database_adjusted_error`; scenario 13 |

### 2.2 Gestione degli errori

In tutti e tre i casi il ciclo si ferma subito, il log registra il motivo, il Supervisore lo legge e la sessione si chiude.

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| F-08 | Invocazione di un tool non disponibile: l'harness la riconosce prima di eseguire qualunque tool | PW 26 | `test_4_tool_non_disponibile` |
| F-09 | Tool fallito, per esempio perché la base dati non risponde | PW 26 | `test_3_tool_fallito`; scenario 15 |
| F-10 | Tool invocato con parametri errati: l'harness riconosce quelli illeggibili, il server MCP quelli mancanti o di tipo sbagliato, la funzione quelli con un valore non ammesso | PW 26 | `test_4_parametri_errati`, `test_calcola_data_parametri_errati`, `test_scrivi_proposta_parametri_errati` |

Un parametro in più, non previsto dallo schema del tool, non è trattato come errore: il server lo ignora.

### 2.3 Conferma delle scritture

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| F-11 | I tool di lettura e di calcolo non modificano dati: il modello li usa senza conferma, se sono abilitati (U-09) | PW 26 | Annotazioni dei tool in `tool.py`; `test_catalogo` |
| F-12 | Il tool di scrittura è uno solo, `scrivi_proposta`, e registra soltanto proposte nel log di sistema | PW 26 | `test_2_i_dati_di_produzione_non_cambiano` |
| F-13 | Il modello propone una modifica: nel log di sistema la proposta nasce con `visualizzazione` FALSO e `accettazione` FALSO, in attesa del Supervisore | PW 26 | `test_1_riga_della_proposta`, `test_2_una_riga_per_casella` |
| F-14 | Il Supervisore visualizza la proposta e `visualizzazione` diventa VERO | PW 26 | `test_16_visualizza_proposta` |
| F-15 | Il Supervisore accetta la proposta: le modifiche passano ai dati di produzione, `accettazione` diventa VERO e `data_accettazione` riceve la data. Solo su una proposta già vista | PW 26 | `test_14_accetta_proposta`, `test_14_non_vista_non_cambia_niente`; scenari 16 e 17 |
| F-16 | Il Supervisore rifiuta la proposta: `accettazione` resta FALSO, `data_accettazione` riceve la data del rifiuto e i dati di produzione non cambiano. Solo su una proposta già vista | PW 26 | `test_17_rifiuta_proposta`, `test_17_non_vista_non_si_rifiuta`; scenario 13 |

**La conferma umana (human-in-the-loop).** La traccia chiede la conferma dell'utente prima dell'esecuzione dei tool con effetti di scrittura. In questo progetto la conferma è l'accettazione (F-15): `scrivi_proposta` registra la richiesta di conferma nelle tabelle del log, e i dati di produzione cambiano solo con la decisione del Supervisore, che nessun tool può prendere (F-21). Il rifiuto (F-16) è lo scenario "conferma negata".

La conferma arriva dopo la registrazione, e non prima, perché il Supervisore decide vedendo le modifiche già calcolate: il valore vecchio e quello nuovo di ogni casella, la fine prevista e il ritardo. Una conferma chiesta prima della proposta riguarderebbe un risultato ancora sconosciuto. Per una lettura letterale della traccia anche la scrittura della proposta nel log richiederebbe una conferma: è una scelta di progetto, dichiarata qui.

### 2.4 Ruoli e controllo

Gli attori sono quelli dei casi d'uso. Nel documento "utente" indica il Supervisore Programmazione, salvo dove è indicato un altro ruolo. Il sistema non ha un accesso con credenziali: chi usa il programma agisce come Supervisore. Il Commerciale e la Produzione non usano il sistema: comunicano con il Supervisore.

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| F-19 | Il Supervisore Programmazione scrive le richieste, decide sulle proposte e modifica la configurazione | Casi d'uso | Scenari 13–17 |
| F-21 | Il modello linguistico propone soltanto: non ha tool per visualizzare, accettare o rifiutare una proposta, né per modificare direttamente i dati di produzione | Progetto | `test_catalogo`: sette tool, nessuno di decisione |
| F-22 | In ogni riga di Log_Sistema il campo `utente` lo assegna il sistema: per le proposte è l'utente con ruolo MODELLO | Progetto | `insert_proposta` in `manager.py`; `test_1_riga_della_proposta` |
| F-23 | La base dati accetta le password solo in forma di hash Argon2id. Gli utenti di prova sono fittizi e oggi non servono per accedere | Progetto | Vincoli A2 in `01_schema.sql`; `prove_vincoli.sql` |

## 3. Usabilità (U)

L'interfaccia è una riga di comando, una delle due forme ammesse dalla traccia.

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| U-01 | Il sistema si usa da riga di comando, con `python -m assistant.interface.cli` | PW 26 | Scenari 13–17, screenshot in `docs/prove/terminale_2027-01-02` |
| U-02 | Il Supervisore scrive la richiesta in linguaggio naturale | PW 26 | Tutti gli scenari |
| U-03 | Il Supervisore legge la risposta del modello in linguaggio naturale | PW 26 | Scenario 17 |
| U-04 | In caso di arresto il Supervisore legge il motivo. Se la base dati non risponde, il programma lo dice e si chiude senza altri errori | Progetto | `test_7_base_dati_spenta`; scenario 15 |
| U-05 | Di ogni ordine nuovo la proposta mostra la posizione nel programma, la fine prevista e i giorni di ritardo | Progetto | `test_6_mostra_proposta`; scenario 16 |
| U-06 | Della proposta il Supervisore legge il codice, la motivazione e le modifiche, con il valore vecchio e quello nuovo di ogni casella. Mostrarla la segna come visualizzata (F-14) | Progetto | `test_6_mostra_proposta`, `test_16_visualizza_proposta` |
| U-07 | Il Supervisore accetta o rifiuta rispondendo "sì" o "no"; con un'altra risposta la domanda si ripete | Progetto | `test_5_decisione`, `test_5_ripete_la_domanda` |
| U-09 | Ogni tool si abilita o si disabilita con un interruttore in `data/config.json`; al modello si offrono solo i tool abilitati | Progetto | `test_5_catalogo_senza_i_tool_spenti`; scenario 14 |
| U-12 | `nuova` apre una sessione nuova, `esci` chiude il programma | Progetto | `test_2_nuova`, `test_2_esci` |
| U-13 | Una proposta rimasta in attesa si ritrova al riavvio, prima di poter scrivere altre richieste | Progetto | `test_6_proposta_rimasta_dal_riavvio`; scenario 16 |

## 4. Affidabilità (R)

### 4.1 Iterazioni e condizioni di arresto

Un'iterazione è un giro del ciclo agentico: una richiesta al modello e l'esecuzione dei tool che quella richiesta invoca. Per ogni richiesta dell'utente il ciclo termina sempre per una delle condizioni elencate sotto, e il log ne registra il motivo.

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| R-01 | Per evitare cicli infiniti, il numero massimo di iterazioni per ogni richiesta dell'utente è un parametro configurabile (6.2) | PW 26 | `max_iterations` in `data/config.json` |
| R-02 | Arresto per risposta finale: se il modello risponde con un testo senza invocare tool, il ciclo termina e l'utente legge la risposta. La sessione resta aperta | PW 26 | `test_1_risposta_di_testo`, `test_1_ricorda_la_conversazione`; scenario 10 |
| R-03 | Arresto per limite: raggiunto il numero massimo di iterazioni, il ciclo termina, l'utente lo legge e la sessione si chiude | PW 26 | `test_4_limite_di_iterazioni`, `test_6_log_del_limite` |
| R-04 | Arresto per errore: con gli errori F-08, F-09 e F-10 il ciclo termina subito (2.2) | Progetto | Come F-08, F-09 e F-10 |
| R-05 | Arresto per proposta registrata: dopo la scrittura di una proposta (F-13) il ciclo termina e la proposta passa al Supervisore | Progetto | `test_7_la_proposta_chiude_il_ciclo`; scenari 1–5 |
| R-06 | Arresto per timeout: se il modello o un tool non risponde entro un tempo massimo configurabile (6.2), il ciclo termina e l'utente è avvisato | Progetto | Modello: `test_tempo_scaduto`. Tool: ispezione di `client.py` |
| R-07 | A ogni arresto il log registra il motivo e il numero di iterazioni svolte | PW 26 | Evento `request_end`; `test_6_log_di_un_arresto` |

### 4.2 Recupero

Le modifiche passano ai dati di produzione solo dal log di sistema, al momento dell'accettazione, con un aggiornamento differito. Ogni scrittura è atomica: avviene per intero oppure non avviene.

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| R-08 | La scrittura di una proposta (la riga di Log_Sistema e tutte le sue caselle in Log_Modifica_Database) avviene in un'unica transazione: se si interrompe, nel log non resta niente della proposta | Progetto | `test_2_o_tutto_o_niente` |
| R-09 | L'accettazione (l'applicazione di tutte le caselle e l'aggiornamento di `accettazione` e `data_accettazione`) avviene in un'unica transazione: se non riesce, i dati di produzione restano come prima e la proposta è ancora in attesa | Progetto | `test_14_valore_cambiato_nel_frattempo`, `test_18_accettazione_non_riuscita`, `test_5_applicazione_non_riuscita` |
| R-11 | Un arresto del ciclo agentico (R-03, R-04, R-06) non modifica i dati di produzione | Progetto | Conseguenza di F-12 e F-21: nessun tool modifica i dati di produzione |
| R-12 | Prima di applicare una casella il sistema controlla che il valore vecchio sia ancora quello registrato; se è cambiato, l'accettazione non riesce | Progetto | `test_10_valore_cambiato`, `test_13_giacenza_cambiata_nel_frattempo` |

## 5. Prestazioni (P)

Per la durata dell'esecuzione la soglia viene dal business case (punto 4.1): il ciclo ideale è realizzabile se `5/p + t ≤ 12` minuti per richiesta, dove *p* è la quota di proposte corrette al primo tentativo e *t* la durata dell'esecuzione dell'agente. Le misure valgono per la macchina e il modello usati nelle prove.

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| P-01 | Per le richieste che producono una proposta, la durata media *t* e la quota *p* di proposte corrette al primo tentativo soddisfano `5/p + t ≤ 12` minuti | Business case, 4.1 | Calcolo nell'analisi critica dell'elaborato, riportato anche se la disuguaglianza non è soddisfatta |
| P-02 | Per ogni scenario si ricavano dal log i token consumati in ingresso e in uscita | PW 26; business case, 4.3 | Evento `request_end` dei log in `docs/prove` |
| P-03 | Si misura *q_ag*, la quota di proposte che non rispettano le date | Business case, 4.2 | Calcolo nell'analisi critica |

Il modello gira in locale, quindi il costo di esercizio dipende dalla potenza assorbita durante l'inferenza (*P* nel business case, 4.3). Si misura fuori dal sistema: è una misura delle prove, non un requisito del software.

## 6. Supportabilità (S)

### 6.1 Sostituibilità del modello linguistico

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| S-01 | Il ciclo agentico parla con il modello attraverso un'interfaccia astratta, `Adapter`, e non conosce il fornitore. Tra i modelli di Ollama si cambia dalla configurazione. Un fornitore diverso richiede un nuovo adattatore e la sua registrazione in `configuration.py` e `controller.py`: ciclo agentico, tool e log non cambiano | PW 26 | `adapter.py`; i test di `test_processor.py` usano un adattatore finto al posto di quello di Ollama |
| S-02 | All'inizio di ogni esecuzione il log registra il back-end e il nome del modello usati | Progetto | Evento `session_start` |

L'adattatore realizzato è uno solo, per Ollama.

### 6.2 Configurabilità

I parametri seguenti si modificano in `data/config.json`, senza modificare il codice. Un file mancante o con un valore non valido blocca l'avvio con un messaggio (`test_configuration.py`).

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| S-03 | Numero massimo di iterazioni per richiesta (R-01) | PW 26 | Voce `max_iterations` |
| S-04 | Tempo massimo di risposta del modello e dei tool (R-06) | Progetto | Voce `timeout_seconds` |
| S-05 | Back-end, indirizzo e nome del modello (S-01) | PW 26 | Voci `backend`, `base_url`, `model` |
| S-06 | Abilitazione di ogni tool (U-09) | Progetto | Voce `tools`; scenario 14 |

## 7. Vincoli di implementazione (+)

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| I-01 | Il sistema (server MCP, harness, interfaccia) è scritto in Python, linguaggio orientato agli oggetti | PW 26 | Cartella `assistant` |
| I-02 | Il ciclo agentico è implementato dall'autore. Sono ammessi solo l'SDK ufficiale MCP e le librerie client dei fornitori di modelli; sono esclusi i framework agentici (LangChain, LangGraph, CrewAI, AutoGen e simili) | PW 26 | `processor.py`; `requirements.txt` |
| I-03 | La base dati è relazionale (PostgreSQL) e popolata con dati sintetici | PW 26 | `01_schema.sql`, `02_dati_base.sql`, `03_dati_dimostrativi.sql` |

## 8. Componenti di terze parti (+)

Le versioni delle librerie Python sono fissate in `requirements.txt`.

| Componente | Uso nel progetto | Licenza |
| --- | --- | --- |
| Python 3.12 | Linguaggio del sistema (I-01) | PSF License |
| SDK MCP per Python (`mcp`) | Server MCP e client MCP dell'harness (I-02) | MIT |
| PostgreSQL 16 | Base dati relazionale (I-03) | PostgreSQL License |
| `psycopg` | Accesso a PostgreSQL | LGPL 3.0 |
| `python-dotenv` | Lettura del file `.env` | BSD-3-Clause |
| `openai` | Client per l'endpoint di Ollama compatibile con OpenAI | Apache 2.0 |
| `pytest` | Test automatici | MIT |
| Ollama | Esecuzione locale del modello (S-01) | MIT |
| Gemma 4 (`gemma4:12b`) | Modello linguistico | Apache 2.0 |
| Docker Desktop | Container della base dati (O-01) | Condizioni proprie di Docker, non open source |

## 9. Interfacce (+)

### 9.1 Interfacce software

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| IF-01 | L'harness e il server MCP comunicano con il protocollo MCP (messaggi JSON-RPC 2.0) sul trasporto stdio: l'harness avvia il server come sottoprocesso, uno per sessione | Progetto | `client.py`; eventi `tool_call` e `tool_result` nel log |
| IF-02 | Il server dichiara ogni tool con nome, descrizione e schema JSON dei parametri; l'harness ottiene l'elenco dal server e si ferma se non coincide con quello della configurazione | PW 26 | `test_catalogo`, `test_5_configurazione_diversa_dal_server` |
| IF-03 | Back-end Ollama: API HTTP locale, tramite l'endpoint compatibile con OpenAI | Progetto | `adapter_ollama.py`, `test_adapter_ollama.py` |
| IF-06 | Base dati: PostgreSQL su `127.0.0.1:5432`, raggiunto con `psycopg`. Il codice SQL dell'applicazione sta solo in `manager.py`; i parametri di accesso stanno nel file `.env`, escluso dal repository | Progetto | `manager.py`, `docker-compose.yml`, `.env.example` |

## 10. Esercizio (+)

Il sistema è dimostrativo: gira su una sola macchina, con un solo utente per volta.

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| O-01 | La base dati gira in un container Docker. L'applicazione gira in un ambiente Python della macchina e il modello in Ollama | Progetto | `docker-compose.yml`; `requisiti/deployment.md` |
| O-02 | `docker compose up -d` avvia la base dati e un comando avvia l'applicazione; l'harness avvia da sé il server MCP (IF-01) | Progetto | Istruzioni del README |
| O-04 | I log di tracciamento si conservano in `data/logs`, uno per esecuzione, fuori dal repository; quelli delle prove si salvano in `docs/prove` | Progetto | `.gitignore`; cartella `docs/prove` |
| O-05 | Gli script SQL ricreano da zero la base dati con i dati sintetici. Le date limite degli ordini si contano dal giorno della creazione | Progetto | `docker compose down -v` e `docker compose up -d`, come nel README |

Non si applicano: monitoraggio, backup periodici, accesso di più utenti contemporanei, alta disponibilità. Il sistema serve a dimostrare il funzionamento dell'agente, non a sostenere un esercizio reale.

## 11. Distribuzione e prove (+)

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| D-01 | Il codice di back-end, server MCP e harness sta in un repository Git pubblico | PW 26 | Link al repository nell'elaborato |
| D-02 | Il README contiene le istruzioni di installazione ed esecuzione | PW 26 | Installazione seguendo solo il README |
| D-03 | Il repository contiene i file per avviare la base dati e preparare il modello | Progetto | `docker-compose.yml`, `Modelfile` |
| D-04 | Le dipendenze Python sono dichiarate in un file del progetto, con le versioni fissate | Progetto | `requirements.txt` |
| D-05 | Il README dichiara l'uso di assistenti AI e il metodo di lavoro, con la convenzione J / C→J / C | PW 26 | README, sezione "Uso di assistenti AI" |
| D-06 | Il sistema è provato su almeno dieci scenari, ciascuno con richiesta, esito atteso ed esito ottenuto | PW 26 | 17 scenari in `docs/prove` |
| D-07 | Gli scenari comprendono una richiesta ambigua o fuori ambito, l'errore di un tool e la conferma negata | PW 26 | Scenari 8, 11, 15 e 13 |
| D-08 | Ogni tool ha una scheda con nome, descrizione, parametri, risultato, effetti sui dati ed esempio | PW 26 | `docs/progettazione/tool` |

## 12. Aspetti legali (+)

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| LG-01 | Nessun dato personale reale né dato aziendale riservato: valori, codici, schede e nomenclature sono inventati | PW 26 | Ispezione degli script SQL e della storia del repository |
| LG-02 | Nessun segreto (chiavi di accesso, credenziali) nel repository né nella sua storia | Progetto | `.gitignore`; ispezione della storia del repository |
| LG-03 | Il repository è distribuito con la licenza PolyForm Noncommercial 1.0.0: studio, ricerca e prove sono liberi; l'uso commerciale richiede una licenza separata dall'autore | Progetto | `LICENSE`; README, sezione "Licenza e uso commerciale" |
| LG-05 | Il modello si usa secondo la sua licenza (sezione 8). Il repository non ne contiene i pesi: li scarica Ollama | Progetto | `Modelfile` |

## 13. Regole di dominio

Le regole di integrità dei dati sono nella tabella dei vincoli dello schema ER. Qui si raccolgono le regole di dominio che valgono per più casi d'uso.

| ID | Requisito | Fonte | Verifica |
| --- | --- | --- | --- |
| RD-01 | Solo il Supervisore fa entrare modifiche nei dati di produzione, accettando una proposta del modello (F-15) | Progetto | `test_2_i_dati_di_produzione_non_cambiano`, `test_14_accetta_proposta` |
| RD-02 | Una proposta alla volta: mentre una proposta è in attesa, il sistema non accetta richieste e non chiama il modello. Così ogni proposta parte dai dati accettati | Progetto | `test_3_una_sola_proposta_in_attesa`, `test_6_proposta_rimasta_dal_riavvio` |
| RD-03 | Una proposta si accetta o si rifiuta per intero, e dopo la decisione la sessione si chiude. Per cambiarla il Supervisore la rifiuta e scrive una richiesta nuova e completa | Progetto | `test_6_dopo_la_decisione_si_chiude`, `test_17_dopo_un_rifiuto_si_puo_proporre_di_nuovo` |
| RD-04 | L'orizzonte congelato non si modifica senza l'autorizzazione del Supervisore. Una richiesta di materiale non tocca gli ordini congelati: il LOTTO nuovo va dopo di loro e una ROTAZIONE congelata resta invariata | Business case, 3.3 | `test_calcola_congelato`, `test_inserisci_lotto`, `test_accorpa_rotazione`, `test_riduci_rotazione` |

## 14. Informazioni sui domini di interesse

Il dominio è la programmazione della produzione in un'industria ceramica fittizia: una linea produttiva (pressa, essiccatoio, smalteria), un programma di produzione con un orizzonte congelato, cambi di allestimento con tempi standard di cambio per reparto. Il contesto e il processo attuale sono descritti nel business case (punti 1 e 3); i termini del dominio sono definiti nel glossario.

## 15. Progettato e non realizzato

Nessuna di queste funzioni è disponibile nella versione attuale.

| ID | Requisito | Situazione attuale |
| --- | --- | --- |
| F-18 | Accesso con credenziali e funzioni diverse per ruolo | Nessun accesso con password. La base dati ha già la tabella Utente con i ruoli |
| F-20 | La Produzione consulta il programma in sola lettura | La consultazione passa dal Supervisore, che chiede il programma al modello |
| U-08 | Consultazione dell'anagrafica degli articoli, senza il modello | Giacenza e ordini di un articolo si chiedono al modello |
| U-10 | Modifica manuale del programma | Non disponibile |
| U-11 | Inserimento delle credenziali all'avvio | Come F-18 |
| R-10 | La modifica manuale e la sua registrazione nel log avvengono in un'unica transazione | Dipende da U-10 |
| IF-04 | Back-end llama.cpp | Servirebbe un adattatore, o una variante di quello attuale (S-01) |
| IF-05 | Modello in un servizio cloud, con la chiave di accesso nel file `.env` | Come IF-04 |
| O-03 | Procedura guidata di configurazione al primo avvio | Si copia `.env.example` e si modifica `data/config.json` |
| LG-04 | Uso dei servizi cloud secondo i termini del fornitore | Dipende da IF-05 |
| UC2, UC3, UC6 | Problema della Produzione, riordino del programma, cambio di data limite | Casi d'uso e schede progettati |
| UC4 | ROTAZIONE di riassortimento quando il riempimento è insufficiente | Realizzata solo la verifica del riempimento |
| UC7, UC8, UC9 | Cambio dello scenario, modifica manuale, consultazione senza il modello | Casi d'uso progettati |
