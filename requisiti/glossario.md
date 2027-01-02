# Glossario

Il glossario definisce i termini usati negli artefatti dei requisiti e della progettazione: business case, specifica supplementare, casi d'uso, dizionario dei dati. Per il vocabolario fa fede il glossario: dove un altro documento usa un alias, va corretto.

## Convenzioni

- **Termine**: la forma da usare. I tipi di ordine si scrivono in maiuscolo.
- **Produzione**: con la maiuscola indica la funzione aziendale e il ruolo nel sistema; con la minuscola, l'attività di produrre (per esempio in "durata di produzione").
- **Definizione**: che cosa significa il termine. Formato, unità e formula di tabelle, colonne e dati derivati stanno nel dizionario dei dati, a cui rimanda la colonna Riferimenti.
- **Alias da non usare**: altre forme trovate negli artefatti per lo stesso concetto. Un alias si evita solo quando indica il concetto della riga: altrove resta una parola comune.
- **Riferimenti**: dove il termine è definito o dove una regola dipende da lui, non ogni occorrenza. BC = business case (punto); SS = specifica supplementare (sezione o ID del requisito); UC = caso d'uso (passo o estensione tra parentesi); DD = dizionario dei dati (tabella, colonna o dati derivati); DS1 = diagramma di stato dell'harness (stato); DS2 = diagramma di stato per la proposta nel log.
- I simboli delle formule (*p*, *t*, N, H e gli altri) restano nel business case, punto 4.
- Alcuni termini appartengono a funzioni progettate e non ancora realizzate: la definizione lo dice, e l'elenco è nella specifica supplementare, sezione 15.
- Ordine alfabetico dentro ogni sezione.

## 1. Dominio

| Termine | Definizione | Alias da non usare | Riferimenti |
| --- | --- | --- | --- |
| Allestimento | Configurazione necessaria al reparto produttivo per la produzione di un articolo | | BC 1; DD Tempi_Standard |
| Applicazione | Passaggio della linea produttiva che applica un semilavorato sulla piastrella | | DD Applicazione, Smalteria_Scheda |
| Articolo | Tipo di piastrella caratterizzato da un certo aspetto conseguente alla combinazione e applicazione dei diversi semilavorati e dal formato | | DD Articolo |
| Cambio | Operazioni di modifica all'allestimento della linea produttiva | | UC3; DD Tempi_Standard |
| Commerciale | Abbreviazione di addetto alla funzione Commerciale, cioè la figura di interfaccia con il cliente finale | | UC1, UC6 (innesco); SS 2.4; BC 1 |
| Copertura di magazzino | Per quanti giorni la giacenza basta alle vendite | | UC4 (4); DD dati derivati |
| Data di rilascio | Data prima della quale un ordine non può iniziare, perché una risorsa che usa non è disponibile: per esempio un tampone da riparare (guasto parziale) o uno smalto che manca (semilavorato mancante). Il resto della linea continua a produrre | | UC2 (6a); DD Ordine (`non_prima_di`) |
| Data limite | Data ultima di disponibilità del materiale dalla produzione alle successive lavorazioni | "data di consegna", "data di evasione" | UC1 (3, 6), UC6; DD Ordine (`data_limite`) |
| Digitale | File e impostazioni necessari alla macchina a stampa digitale, di fatto decorazione standard nella ceramica moderna | | DD Digitale, Smalteria_Scheda |
| Durata di produzione | Intervallo di tempo necessario alla produzione per produrre una certa quantità di materiale | | DD dati derivati |
| Engobbio | Applicazione iniziale che serve a preparare la piastrella ad essere decorata | | DD Smalteria_Scheda |
| Essiccatoio | Macchinario preposto all'asciugamento del materiale pressato che porta l'umidità della piastrella a un valore accettabile | | SS 14 |
| FERMO | Interruzione di tutta la linea per qualche ora, con una durata in minuti, inserita nel programma come voce a sé: guasto bloccante o manutenzione programmata. L'inserimento è progettato con UC2 e non realizzato | | UC2; DD Ordine, Programma_Produzione |
| Fermo coatto | Interruzione obbligata e non programmata di tutta la linea per giorni interi, per esempio per problemi logistici o per un semilavorato che manca a tutti gli articoli | | UC7; DD Scenario_produttivo |
| Fine prevista | Data calcolata di disponibilità del materiale dalla produzione alle successive lavorazioni | | UC1 (6), UC6 (4); DD dati derivati |
| Formato | Dimensione della piastrella | | DD Formato, Tampone |
| Giacenza | Quantità di materiale disponibile in magazzino | | UC1 (4, 5); DD Magazzino |
| Giacenza minima | Quantità di materiale che dovrebbe sempre essere disponibile in magazzino | | UC1 (5a, 5b); DD Magazzino |
| Giorni di copertura obiettivo | Copertura di magazzino che una ROTAZIONE di riassortimento deve raggiungere | | UC4 (4); DD Scenario_produttivo |
| Guasto bloccante | Guasto che azzera la capacità produttiva di tutta la linea | | UC2 (1, 6a); DD Ordine (FERMO) |
| Guasto parziale | Guasto che inibisce la produzione degli articoli che usano la risorsa guasta | | UC2 (1, 6a); DD Ordine (`non_prima_di`) |
| Linea produttiva | Sequenza di macchinari e trasporti per realizzare le piastrelle decorate | | SS 14; DD dati derivati |
| LOTTO | Ordine per una richiesta di materiale che la giacenza non copre; ha la data limite della richiesta e una quantità da produrre non minore di quella richiesta | "ordine del Commerciale" | UC1 (5, 5c); DD Ordine (`richiedente`) |
| Lotto minimo | Quantità minima da produrre per un LOTTO o una ROTAZIONE | | UC4 (4); DD Scenario_produttivo, dati derivati |
| Manutenzione programmata | Attività di manutenzione pianificata. Nei dati dimostrativi è un giorno con meno turni del normale | | DD Giorno_festivo, Ordine (FERMO) |
| Minuti di cambio | Somma dei tempi di cambio lungo il programma: è la grandezza che UC3 riduce e che UC5 mostra | | UC3 (4, 6), UC5 (1) |
| Minuti di lavoro | Minuti in cui la linea lavora secondo lo scenario produttivo; non contano i turni non lavorati e i giorni festivi | | DD Convenzioni |
| Ordine | Voce del programma di produzione che occupa la linea: LOTTO, ROTAZIONE o FERMO | | UC6; DD Ordine |
| Ordine in ritardo | Ordine la cui fine prevista supera la data limite | | UC2 (6), UC3 (7a), UC5 (2a1) |
| Orizzonte congelato | Intervallo di tempo entro cui non viene modificato o cambiato il programma di produzione senza autorizzazione del Supervisore | | UC2 (5, 5a), UC3; SS RD-04; BC 3.3; DD Scenario_produttivo |
| Pressa | Macchina formatrice del supporto da decorare | | SS 14; DD Pressa_Scheda, Reparto |
| Produzione | Funzione aziendale che esegue il programma sulla linea. Comunica al Supervisore, fuori dal sistema, i problemi della linea. È anche un ruolo della base dati, per la consultazione del programma in sola lettura, progettata e non realizzata | | UC2, UC9; SS 2.4, 15 (F-20); BC 1 |
| Programma di produzione | Sequenza ordinata di ordini, ciascuno con la quantità da produrre | | UC9; DD Programma_Produzione |
| Programma in vigore | Programma di produzione con le sole modifiche accettate dal Supervisore e attualmente in esecuzione | | UC9 |
| Reparto | Divisione dell'impianto produttivo specializzata in una fase specifica della lavorazione | | DD Reparto, Tempi_Standard |
| Richiesta annua | Quantità di materiale statisticamente richiesta in un anno | | UC4 (4); DD Magazzino |
| Richiesta di materiale | Domanda del Commerciale al Supervisore di una quantità di un articolo entro una data limite | "richiesta" | UC1; BC 3.1 |
| Riempimento del programma | Quantità di lavoro che gli ordini a programma danno alla linea | | UC4 (3); DD dati derivati |
| Riordino | Cambio della sequenza degli ordini oltre l'orizzonte congelato, per rispettare le date limite con meno minuti di cambio | | UC3 |
| Risorsa | Elemento della linea o della scheda tecnica che serve alla produzione: una macchina, un tampone, un semilavorato. Un guasto o una mancanza lo rendono non disponibile | | UC2 (3, 4) |
| Ritardo | Tempo di cui la fine prevista di un ordine supera la data limite | | UC6 (4a); DD dati derivati |
| Ritardo totale | Somma dei ritardi degli ordini in ritardo: è il criterio che il Supervisore può chiedere dopo il rifiuto di una proposta, al posto del numero di ordini in ritardo | | UC2, UC5 (2a1) |
| ROTAZIONE | Ordine per il magazzino, non legato a una richiesta di materiale e senza data limite; al massimo una a programma per articolo | | UC1 (5b, 5c), UC4 (4), UC6 (2d); DD Ordine |
| ROTAZIONE di riassortimento | ROTAZIONE che il sistema propone quando il riempimento del programma è insufficiente, per un articolo che non ne ha una a programma; porta la giacenza ai giorni di copertura obiettivo | | UC4 (4); DD dati derivati |
| ROTAZIONE di ripristino | ROTAZIONE creata o corretta quando una richiesta di materiale fa scendere la giacenza sotto la giacenza minima; riporta la giacenza almeno alla minima | | UC1 (5b); DD dati derivati |
| Scenario produttivo | Organizzazione delle giornate lavorative e delle giornate di chiusura | | UC7; DD Scenario_produttivo |
| Scheda tecnica | Scheda descrittiva dei semilavorati e delle lavorazioni di un articolo | | UC2 (4), UC3 (2); DD Pressa_Scheda, Smalteria_Scheda |
| Semilavorato mancante | Semilavorato non disponibile, per esempio uno smalto: si fermano solo gli ordini che lo usano. Se manca a tutti gli articoli per giorni interi, è un fermo coatto | | UC2 (1, 6a) |
| Smalteria | Reparto produttivo dedicato alla decorazione del supporto pressato | | SS 14; DD Smalteria_Scheda, Reparto |
| Smalto | Semilavorato per decorare una piastrella | | DD Smalto, Smalteria_Scheda |
| Soglia di riempimento | Riempimento del programma sotto il quale il sistema segnala che il programma è insufficiente | "soglia" | UC4 (3); DD Scenario_produttivo |
| Supervisore Programmazione | Responsabile della programmazione: riceve le richieste del Commerciale e i problemi della Produzione, decide sulle proposte del sistema ed è l'unico che fa entrare modifiche nei dati di produzione | "PROAD", "addetto alla programmazione" (forma breve ammessa: "Supervisore") | UC1–UC9; SS 2.4; BC 1 |
| Tampone | Struttura utilizzata per imprimere una certa forma a un materiale | | DD Tampone, Pressa_Scheda |
| Tempo di cambio | Fermo della linea tra due articoli consecutivi, ricavato dai tempi standard di cambio dei due reparti | | DD Tempi_Standard, dati derivati |
| Tempo standard di cambio | Tempo necessario a variare un parametro dell'allestimento | | UC3 (2); SS 14; DD Tempi_Standard |
| Terra | Impasto atomizzato per la pressatura | | DD Terra, Pressa_Scheda |
| Turno | Unità di organizzazione temporale del lavoro | | UC7; DD Giorno_lavorativo, Scenario_produttivo |
| Velocità della linea | Quantità che la linea produce nell'unità di tempo con il formato di un articolo, senza perdite (efficienza al 100%) | | DD dati derivati |

## 2. Sistema

| Termine | Definizione | Alias da non usare | Riferimenti |
| --- | --- | --- | --- |
| Accettazione | Decisione con cui il Supervisore approva una proposta già visualizzata: tutte le sue modifiche passano ai dati di produzione in un'unica transazione (aggiornamento differito). È la conferma umana delle scritture richiesta dalla traccia | "conferma" (salvo nelle citazioni della traccia) | UC1 (9); SS 2.3 (F-15), R-09, RD-03; DD Log_Sistema |
| Agente | Sistema in cui il modello linguistico, invece di limitarsi a generare testo, svolge una richiesta invocando i tool. Qui: modello linguistico, harness e server MCP | | SS 1; BC 1 |
| Aggiornamento differito | Modo di scrittura del sistema: le modifiche si registrano prima nel log di sistema e passano ai dati di produzione solo con l'accettazione | | SS 4.2; DD Log |
| Back-end del modello | Servizio che esegue il modello linguistico: oggi Ollama, in locale. Il ciclo agentico non lo conosce, perché gli parla attraverso un adattatore | | SS S-01, S-02, S-05, IF-03 |
| Ciclo agentico | Sequenza di iterazioni con cui l'harness svolge una richiesta dell'utente, fino a una condizione di arresto. Lo implementa l'autore, senza framework agentici | | SS 4.1, I-02 |
| Condizione di arresto | Evento che termina il ciclo agentico: risposta finale, limite di iterazioni, errore, proposta registrata, timeout. Il log di tracciamento ne registra il motivo | | SS R-02–R-07 |
| Controllo del programma | Verifica che il sistema esegue a ogni nuova riga del log di sistema; può generare una notifica. Progettato e non realizzato | | UC3 (innesco), UC7, UC8 |
| Dati di produzione | Le tabelle della base dati esclusi i log: anagrafica, magazzino, ordini, programma, scenario. Cambiano solo con un'accettazione | | SS RD-01, R-11 |
| Harness | Strato software che circonda il modello linguistico e ne governa l'esecuzione: ciclo agentico, gestione degli errori, condizioni di arresto, controllo delle scritture, tracciamento | | SS 1, 2, 4 |
| Interruttore del tool | Voce della configurazione con cui il Supervisore abilita o disabilita un tool; l'harness offre al modello solo i tool abilitati | | SS U-09, S-06 |
| Iterazione | Un giro del ciclo agentico: una richiesta al modello e l'esecuzione dei tool che quella richiesta invoca | | SS 4.1, R-01, R-07 |
| Limite di iterazioni | Numero massimo di iterazioni per una richiesta dell'utente; parametro di configurazione | | SS R-01, R-03, S-03 |
| Log di sistema | Registro, nella base dati, delle operazioni sui dati di produzione: proposte del modello e decisioni del Supervisore. Log_Sistema ha una riga per operazione, Log_Modifica_Database una riga per casella modificata | "log" (da solo) | SS 2.3, 4.2; DD Log_Sistema, Log_Modifica_Database |
| Log di tracciamento | File CSV locale, uno per esecuzione, che registra il ciclo agentico: richieste al modello e risposte, token, tool con parametri e risultati, inizio e fine di ogni richiesta dell'utente, motivo dell'arresto, decisione sulla proposta | "log" (da solo) | SS 2.1, R-07, O-04 |
| MCP | Model Context Protocol: standard aperto che stabilisce come un sistema espone tool e dati agli agenti | | SS 1, IF-01 |
| Modello linguistico | Modello di linguaggio di grandi dimensioni (LLM) che interpreta la richiesta dell'utente e sceglie i tool da invocare. È esterno al sistema e sostituibile: attore secondario dei casi d'uso | "LLM" (forma breve ammessa: modello) | UC1–UC4, UC6; SS F-21, 6.1 |
| Modifica manuale | Modifica dei dati di produzione fatta dal Supervisore senza il modello: programma (UC8) o scenario produttivo (UC7); nel log di sistema nasce già accettata. Progettata e non realizzata | "modifica diretta" | UC7, UC8; SS 15 (U-10, R-10) |
| Notifica | Avviso del sistema al Supervisore dopo il controllo del programma: riempimento insufficiente, scenario cambiato, date non più rispettate. Non avvia nessuna elaborazione. Progettata e non realizzata | | UC3 (innesco), UC4, UC6 (7a), UC7 |
| Proposta | Insieme di modifiche ai dati di produzione, con la motivazione, che il modello scrive nel log di sistema in attesa della decisione del Supervisore. Stati: in attesa, visualizzata, accettata, rifiutata | | UC1 (7), UC5; SS F-13–F-16, RD-02, RD-03; DD Log_Sistema |
| Revisione con indicazioni | Richiesta del Supervisore di rifare una proposta secondo sue indicazioni dopo un rifiuto; la nuova proposta è una nuova revisione nel senso del business case. Oggi il rifiuto chiude la sessione, quindi le indicazioni si scrivono in una richiesta nuova e completa | | UC5 (2a1); SS RD-03; BC 3 |
| Richiesta al modello | Chiamata dell'harness al back-end del modello, una per iterazione | | SS F-01–F-03, 4.1 |
| Richiesta dell'utente | Messaggio in linguaggio naturale che il Supervisore scrive nella riga di comando, per affidare un compito al sistema o per dargli un chiarimento. Ogni messaggio avvia un ciclo agentico | | UC1 (2); SS U-02, F-07, 4.1 |
| Riga di comando | Interfaccia del sistema: il Supervisore scrive le richieste nel terminale, legge le risposte e decide sulle proposte | "vista" | SS 3 |
| Rifiuto | Decisione con cui il Supervisore respinge una proposta già visualizzata: i dati di produzione restano invariati e la decisione resta nel log di sistema. È lo scenario "conferma negata" della traccia | | UC1 (9a), UC5 (2a); SS F-16 |
| Ruolo | Profilo di un utente nella base dati: SUPERVISORE, PRODUZIONE o MODELLO. Oggi distingue chi ha scritto una riga del log di sistema; le funzioni diverse per ruolo sono progettate e non realizzate | | SS 2.4 (F-22), 15 (F-18, F-20); DD Utente |
| Segnalazione | Evento che non modifica dati, per esempio un problema comunicato dalla Produzione. Non è registrato nel log di sistema | | DD Log_Sistema |
| Server MCP | Processo che espone come tool le funzioni del sistema, con il protocollo MCP; l'harness lo avvia come sottoprocesso e comunica con lui su stdio | | SS IF-01, IF-02 |
| Sessione | Scambio tra il Supervisore e il modello linguistico, con la cronologia dei messaggi, chiarimenti compresi. Resta aperta dopo una risposta di solo testo. Si chiude con la decisione su una proposta, con un arresto del ciclo agentico o con il comando `nuova`; poi se ne apre un'altra, senza la cronologia | | DS1 (Chiusura della sessione); UC1 (9a); SS U-12, RD-03 |
| Timeout | Tempo massimo di risposta del modello o di un tool; superato, il ciclo agentico si arresta. Parametro di configurazione | | SS R-06, S-04 |
| Tool | Funzione esposta dal server MCP, con nome, descrizione e schema JSON dei parametri, che il modello può invocare. Un tool di lettura non modifica dati; un tool di scrittura registra una proposta | "strumento" | SS IF-02, F-11, F-12, F-21 |
| Utente | Nei documenti, il Supervisore Programmazione, salvo dove è indicato un altro ruolo. In Log_Sistema, chi ha prodotto la riga: una persona oppure il modello | | SS 2.4, F-22; DD Utente, Log_Sistema |
| Visualizzazione | Esame di una proposta da parte del Supervisore: motivazione e modifiche, con il valore vecchio e quello nuovo di ogni casella. Avviene nella riga di comando, che mostra la proposta e la segna come visualizzata. Accettazione e rifiuto sono possibili solo dopo | | UC1 (8); SS F-14, F-15, F-16, U-06; DD Log_Sistema; DS2 |

## 3. Business case

| Termine | Definizione | Alias da non usare | Riferimenti |
| --- | --- | --- | --- |
| Attrito | Scostamento del processo reale dal processo ideale | | BC 3.3, 4.2 |
| Blocco di richieste | Gruppo di richieste di materiale che nel processo reale si raccolgono e si inseriscono insieme in coda al programma | | BC 3.3 |
| Controemendamento | Modifica del Supervisore dopo un emendamento, per tornare a rispettare le date limite | | BC 3.2, 3.3 |
| Emendamento | Modifica del programma chiesta dalla Produzione per ridurre i cambi di allestimento | | BC 3.2 |
| Interazione | Una comunicazione tra persone | | BC 3, 3.2 |
| Processo ideale | Modello in cui ogni richiesta viene gestita da sola, con il ciclo completo di revisioni e interazioni | | BC 3.2, 4.1 |
| Processo reale | Il processo di oggi: le richieste si raccolgono in blocchi e si inseriscono in coda in ordine di arrivo, poi il Supervisore ottimizza la sequenza e il programma viene controemendato | | BC 3.3, 4.2 |
| Revisione | Una versione del programma che il Supervisore deve valutare, chiunque l'abbia prodotta | | BC 3, 3.2 |
| Variazione | Un evento che richiede di modificare il programma; qui, una richiesta di materiale del Commerciale | | BC 3 |
