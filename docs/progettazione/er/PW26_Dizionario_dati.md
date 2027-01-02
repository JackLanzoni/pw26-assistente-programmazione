# PW 26 – Dizionario dei dati

Versione del 2 gennaio 2027, allineata a `database/01_schema.sql`.

## Convenzioni

Il dizionario descrive ogni colonna dello schema ER, cioè 20 tabelle più la tabella dei vincoli: significato, unità e vincoli che la riguardano. Le regole vere e proprie stanno nella tabella dei vincoli dello schema; qui compaiono solo i loro codici.

L'unità di una colonna si legge dal suffisso del suo nome:

| Suffisso o nome | Unità |
| --- | --- |
| `_mq` | metri quadrati, interi; un pacco vale 1 m² |
| `_mm` | millimetri |
| `_minuti` | minuti di lavoro, distribuiti sul calendario lavorativo dello scenario |
| `giorni_` | giorni di calendario; solo `giorni_copertura_obiettivo`, perché misura le vendite e non la linea |
| `pezzi_min` | pezzi al minuto |
| date e ore | tipi DATE, TIME e TIMESTAMPTZ, con il fuso Europe/Rome (G3) |

I tipi sono quelli logici dello schema ER. In PostgreSQL diventano:

| Nel dizionario | In PostgreSQL |
| --- | --- |
| CHAR, VARCHAR, TEXT | TEXT, senza un limite di lunghezza; CHAR indica un codice o una voce di un elenco, TEXT un testo lungo o un JSON |
| INT | INTEGER |
| DECIMAL | NUMERIC |
| BOOL | BOOLEAN, mai vuoto (G2) |
| DATE, TIME, TIMESTAMPTZ | gli stessi; lo schema ER indica con CHAR le colonne TIME e TIMESTAMPTZ |

Un tipo seguito da `?` ammette il valore vuoto (NULL). Tutte le chiavi primarie CHAR rispettano G1 (mai vuote), anche dove la colonna Vincoli non lo ripete.

Ogni tabella ha le colonne Attributo, Tipo, Unità, Significato e Vincoli. Nella colonna Vincoli PK, FK e UK sono quelle dello schema; gli altri codici rimandano alla tabella dei vincoli.

## Prodotto e schede tecniche

Un articolo ha una scheda di pressa e una di smalteria, e più articoli possono condividere la stessa scheda. Il tempo di cambio si calcola confrontando gli attributi delle schede, non i loro codici.

### Articolo

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice dell'articolo, inventato come tutti i dati | PK |
| nome\_serie | VARCHAR |  | Nome della serie, per esempio travertino |  |
| nome\_colore | VARCHAR |  | Nome del colore |  |
| scheda\_pressa | CHAR |  | Scheda di pressa dell'articolo | FK → Pressa\_Scheda |
| scheda\_smalteria | CHAR |  | Scheda di smalteria dell'articolo | FK → Smalteria\_Scheda |

### Formato

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice del formato | PK |
| lunghezza\_mm | INT | mm | Lunghezza del pezzo | G4 |
| larghezza\_mm | INT | mm | Larghezza del pezzo | G4 |
| pezzi\_min | DECIMAL | pezzi al minuto | Produttività della linea con questo formato | G4 |

### Pressa\_Scheda

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice della scheda di pressa | PK |
| spessore | DECIMAL | mm | Spessore del pezzo; descrittivo, non entra nei tempi di cambio | G4 |
| impostazioni\_pressa | TEXT |  | Impostazioni della pressa in JSON; descrittive, non entrano nei calcoli |  |
| tampone | CHAR |  | Tampone usato; voce di cambio in pressa | FK → Tampone |
| terra | CHAR |  | Impasto usato; voce di cambio in pressa | FK → Terra |

### Tampone

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice del tampone | PK |
| nome | VARCHAR |  | Nome del tampone |  |
| formato | CHAR |  | Formato che il tampone produce: da qui si ricava il formato dell'articolo | FK → Formato |

### Terra

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice dell'impasto | PK |
| colore | CHAR |  | Colore dell'impasto |  |

### Smalteria\_Scheda

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice della scheda di smalteria | PK |
| impostazioni\_engobbio | TEXT |  | Impostazioni dell'applicazione in posizione engobbio, in JSON; descrittive |  |
| impostazioni\_smalto | TEXT |  | Impostazioni dell'applicazione in posizione smalto, in JSON; descrittive |  |
| tipo\_engobbio | CHAR |  | Smalto usato in posizione engobbio; voce di cambio | FK → Smalto |
| tipo\_smalto | CHAR |  | Smalto usato in posizione smalto; voce di cambio | FK → Smalto |
| applicazione\_engobbio | CHAR |  | Tipo di applicazione in posizione engobbio; voce di cambio | FK → Applicazione |
| applicazione\_smalto | CHAR |  | Tipo di applicazione in posizione smalto; voce di cambio | FK → Applicazione |
| scheda\_digitale | CHAR? |  | Grafica digitale, se l'articolo ne ha una; voce di cambio nei casi attiva, disattiva e cambio | FK → Digitale |

### Applicazione

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice del tipo di applicazione | PK |
| nome\_applicazione | CHAR |  | Nome del tipo di applicazione |  |

### Smalto

Un solo catalogo: lo stesso smalto può fare da engobbio o da smalto.

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice dello smalto | PK |
| nome\_smalto | VARCHAR |  | Nome dello smalto |  |

### Digitale

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice della grafica | PK |
| nome\_grafica | CHAR |  | Nome della grafica |  |
| impostazioni\_grafiche | TEXT |  | Impostazioni della stampa digitale in JSON; descrittive |  |

## Tempi di cambio

Il tempo di un cambio si ottiene confrontando gli attributi di due articoli consecutivi con le righe di Tempi\_Standard; la formula è nei dati derivati.

### Tempi\_Standard

Chiave composta: reparto, attributo, tipo.

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| tipo\_reparto | CHAR |  | Reparto in cui avviene il cambio | PK, FK → Reparto |
| attributo | CHAR |  | Nome della colonna da confrontare, per esempio tampone o tipo\_smalto | PK, T2 |
| tipo | CHAR |  | Caso di cambio: attiva, disattiva, cambio, accidentale | PK, T1, T3 |
| minuti | INT | minuti di lavoro | Tempo standard del cambio, con la squadra standard | G4, T3 |

Il formato si confronta in tutti e due i reparti. Il tipo accidentale è ammesso dallo schema per i guasti, ma nessuna riga e nessun calcolo lo usano.

### Reparto

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice del reparto: PRESSA o SMALTERIA | PK |
| descrizione | CHAR |  | Nome del reparto |  |

## Magazzino

Ogni articolo ha al massimo una riga. Un articolo senza riga non ha né giacenza né richiesta annua, quindi resta escluso dal riassortimento.

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_articolo | CHAR |  | Articolo a cui si riferisce la riga | PK, FK → Articolo |
| giacenza\_mq | INT | m² | Quantità disponibile a magazzino | G4 |
| giacenza\_minima\_mq | INT | m² | Soglia sotto la quale si crea o si corregge una ROTAZIONE (UC1); è un dato del catalogo, non si calcola | G4 |
| richiesta\_annua\_mq | INT | m² all'anno | Quantità venduta in un anno; serve a calcolare la copertura di magazzino (UC4) | G4 |

## Ordini e programma

Ordine contiene ciò che occupa la linea: i LOTTI, cioè le richieste di materiale non coperte dalla giacenza, le ROTAZIONI e i FERMI. Le richieste coperte dalla giacenza non entrano né in Ordine né nel programma.

### Ordine

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice dell'ordine | PK |
| mq\_richiesti | INT | m² | Quantità che evade l'ordine, almeno 1; per un FERMO corrisponde ai minuti di fermo | G4, O6 |
| data\_limite | DATE? | data | Data entro cui la produzione deve finire; vuota per una ROTAZIONE e per un FERMO | G3, O2 |
| non\_prima\_di | TIMESTAMPTZ? | data e ora | Data di rilascio: l'ordine non può partire prima, per esempio per un guasto parziale o un semilavorato mancante. Prevista per UC2: i calcoli attuali non la usano | G3 |
| codice\_articolo | CHAR |  | Articolo da produrre; 000 per un FERMO | FK → Articolo, O3, O8 |
| richiedente | CHAR |  | Tipo di ordine: LOTTO, ROTAZIONE o FERMO | O1, O2, O3, O8 |

### Programma\_Produzione

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice della riga di programma | PK |
| mq\_da\_produrre | INT | m² | Quantità da produrre, almeno 1; non minore di mq\_richiesti, per il lotto minimo | G4, O6 |
| codice\_ordine | CHAR |  | Ordine a cui corrisponde la riga | FK → Ordine, UK, O4, O5 |
| posizione\_programma | INT |  | Posizione dell'ordine nella sequenza del programma | UK, O7 |

Inizio, fine prevista e ritardo di un ordine non si memorizzano: si calcolano al momento della lettura.

Un FERMO è un ordine dell'articolo fittizio 000, che ha un pezzo da 1 m² e una velocità di un pezzo al minuto: la quantità in metri quadrati è la durata del fermo in minuti. Occupa il suo posto nella sequenza come gli altri ordini, e non genera tempi di cambio né prima né dopo. L'inserimento di un FERMO fa parte di UC2, che non è realizzato.

## Log

Le proposte si scrivono solo nel log, e il database cambia quando il Supervisore le accetta (aggiornamento differito). Log\_Sistema ha una riga per operazione, Log\_Modifica\_Database una riga per ogni casella modificata. Il log di tracciamento del ciclo agentico (richieste al modello, tool, parametri, risultati, token) sta in file CSV, fuori da questo schema.

### Utente

Il sistema non ha un accesso con password: gli utenti servono a indicare chi ha scritto una riga del log.

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice dell'utente | PK |
| nome\_utente | VARCHAR |  | Nome dell'utente | UK, A1 |
| hash\_password | VARCHAR? |  | Hash Argon2id della password; vuoto solo per il modello | A2 |
| ruolo | CHAR |  | SUPERVISORE, PRODUZIONE o MODELLO | A2, A3 |

### Log\_Sistema

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice dell'operazione | PK |
| utente | CHAR |  | Chi ha scritto la riga; per una proposta è l'utente con ruolo MODELLO | FK → Utente, L4 |
| causa | CHAR |  | Tipo di operazione: richiesta\_materiale, problema\_produzione, riordino, riassortimento, cambio\_data\_limite, cambio\_scenario, modifica\_manuale. Oggi si usa solo la prima | L5, L9 |
| descrizione | TEXT |  | Motivazione delle modifiche |  |
| visualizzazione | BOOL |  | Il Supervisore ha visto la proposta | G2, L1, L8, L9 |
| accettazione | BOOL |  | Il Supervisore ha accettato la proposta | G2, L1, L8, L9 |
| data\_modifica | TIMESTAMPTZ | data e ora | Momento in cui la riga è stata scritta | G3 |
| data\_accettazione | TIMESTAMPTZ? | data e ora | Momento della decisione del Supervisore, sia accettazione sia rifiuto | G3, L4, L8 |

I due BOOL e la data della decisione descrivono lo stato della riga:

| Stato | visualizzazione | accettazione | data\_accettazione |
| --- | --- | --- | --- |
| In attesa, non vista | FALSE | FALSE | vuota |
| Vista, non ancora decisa | TRUE | FALSE | vuota |
| Rifiutata | TRUE | FALSE | valorizzata |
| Accettata, compresa una modifica manuale (progettata) | TRUE | TRUE | valorizzata |

### Log\_Modifica\_Database

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice della casella modificata | PK |
| record | CHAR |  | Codice della riga modificata; per un inserimento in attesa la riga non esiste ancora | L7 |
| tabella | CHAR |  | Nome della tabella, in minuscolo; mai Utente o una tabella del log | L6 |
| colonna | CHAR |  | Nome della colonna, in minuscolo | L6 |
| valore\_vecchio | CHAR? |  | Valore prima della modifica; vuoto per un inserimento |  |
| valore\_nuovo | CHAR? |  | Valore dopo la modifica; può essere vuoto, per esempio la data limite di una ROTAZIONE |  |
| codice\_id\_log | CHAR |  | Operazione a cui appartiene la casella | FK → Log\_Sistema |

## Scenario e calendario

Lo scenario raccoglie i parametri di produzione e il calendario, e ne è in vigore uno solo. Rappresenta anche ferie, scioperi, calamità e fermi coatti, a giorni interi; i fermi di qualche ora sono ordini di tipo FERMO, oppure turni in meno in un giorno festivo. Il cambio di scenario (UC7) è progettato e non realizzato.

### Scenario\_produttivo

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice dello scenario | PK |
| produzione\_lotto\_minimo\_minuti | INT | minuti di lavoro | Durata di produzione che definisce il lotto minimo; 360 corrisponde a 6 ore | G4 |
| orizzonte\_congelato\_minuti | INT | minuti di lavoro | Durata dell'orizzonte congelato | G4, S8 |
| durata\_turno\_minuti | INT | minuti | Durata di un turno | G4, S6 |
| soglia\_riempimento\_programma\_minuti | INT | minuti di lavoro | Riempimento sotto il quale il programma è insufficiente | G4, S8 |
| ora\_inizio\_primo\_turno | TIME | ora del giorno | Inizio del primo turno: da qui partono i turni di ogni giorno di fabbrica | G3 |
| data\_creazione | TIMESTAMPTZ | data e ora | Momento di creazione dello scenario | G3 |
| nome\_condizione | CHAR |  | Nome dello scenario, per esempio ferie o sciopero |  |
| attivata | BOOL |  | Lo scenario è in vigore; un nuovo scenario nasce attivo | G2, S1, S2 |
| giorni\_copertura\_obiettivo | INT | giorni di calendario | Copertura a cui un riassortimento porta la giacenza (UC4); unica eccezione ai minuti di lavoro | G4 |

### Giorno\_lavorativo

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice della riga | PK |
| giorno\_settimana | CHAR |  | Giorno della settimana, da Lunedì a Domenica | S3, S5 |
| numero\_turni | INT | turni | Turni lavorati in quel giorno | G4, S6 |
| codice\_scenario\_produttivo | CHAR |  | Scenario a cui appartiene la riga | FK → Scenario\_produttivo, S3, S7 |

Un giorno della settimana che manca vale zero turni (S7). Per una data presente in Giorno\_festivo contano i turni indicati lì.

### Giorno\_festivo

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice della riga | PK |
| data\_festivo | DATE | data | Giorno di fabbrica con un orario diverso dal normale | G3, S4 |
| numero\_turni | INT | turni | Turni lavorati in quel giorno: 0 per una chiusura, un numero minore del normale per una manutenzione programmata | G4, S6 |
| codice\_scenario\_produttivo | CHAR |  | Scenario a cui appartiene la riga | FK → Scenario\_produttivo, S4 |

## Dati derivati

Questi dati non hanno una colonna: li calcola `function.py` partendo da quelle sopra. Sono qui perché anche loro hanno un'unità, e gli esiti attesi dei test dipendono dalle loro formule.

| Dato | Unità | Come si calcola | Dove serve |
| --- | --- | --- | --- |
| Area del pezzo | m² | lunghezza\_mm × larghezza\_mm / 1.000.000 | Velocità della linea |
| Velocità della linea | m² al minuto | pezzi\_min × area del pezzo, per il formato dell'articolo | Durate, lotto minimo |
| Lotto minimo | m² | produzione\_lotto\_minimo\_minuti × velocità, arrotondato per eccesso | Quantità delle ROTAZIONI, mq\_da\_produrre |
| Durata di produzione | minuti di lavoro | mq\_da\_produrre / velocità, arrotondata per eccesso | Inizio e fine degli ordini |
| Tempo di cambio | minuti di lavoro | Per ogni reparto, il massimo tra le righe di Tempi\_Standard che scattano; poi pressa + smalteria. Vale 0 se uno dei due ordini è un FERMO | Fine prevista |
| Fine prevista | data e ora | Durate e cambi sommati lungo la sequenza, sul calendario dello scenario, dal momento della lettura | Ritardi, confronto con le date limite |
| Ordine congelato | vero o falso | Vero se l'ordine comincia prima della fine dell'orizzonte congelato, contato in minuti di lavoro dal momento della lettura | Posizione di un LOTTO nuovo, modifica delle ROTAZIONI |
| Ritardo di un ordine | giorni di calendario | Giorno della fine prevista − data limite; 0 se è in orario, vuoto se l'ordine non ha una data limite | Proposta, lettura del programma |
| Riempimento del programma | minuti di lavoro | Somma delle durate di produzione degli ordini a programma, ROTAZIONI comprese, FERMI e cambi esclusi. È sufficiente se non è minore della soglia; il messaggio lo esprime in turni interi | UC4 |
| Copertura di magazzino | giorni di calendario | giacenza\_mq / (richiesta\_annua\_mq / 365) | UC4, progettata e non realizzata |
| ROTAZIONE di ripristino | m² | Il maggiore tra la quantità che riporta la giacenza alla minima e il lotto minimo. Se a programma c'è già una ROTAZIONE più piccola e non congelata, la sua quantità sale a questo valore | UC1 |
| ROTAZIONE di riassortimento | m² | Il maggiore tra (richiesta\_annua\_mq / 365 × giorni\_copertura\_obiettivo − giacenza\_mq) e il lotto minimo | UC4, progettata e non realizzata |
