# PW 26 – Dizionario dei dati

Nov 29, 2026 · @Jack

## Convenzioni

Il dizionario descrive ogni colonna dello schema ER del 29/11, cioè 19 tabelle più la tabella dei vincoli: significato, unità e vincoli che la riguardano. Le regole vere e proprie stanno nella tabella dei vincoli dello schema; qui compaiono solo i loro codici.

L'unità di una colonna si legge dal suffisso del suo nome:

| Suffisso o nome | Unità |
| --- | --- |
| `_mq` | metri quadrati, interi; un pacco vale 1 m² |
| `_mm` | millimetri |
| `_minuti` | minuti di lavoro, distribuiti sul calendario lavorativo dello scenario |
| `giorni_` | giorni di calendario; solo `giorni_copertura_obiettivo`, perché misura le vendite e non la linea |
| `pezzi_min` | pezzi al minuto |
| date e ore | testo ISO 8601, sempre nello stesso fuso (G3) |

Tipi in SQLite: CHAR, VARCHAR e TEXT sono testo e la lunghezza non viene controllata; TEXT è testo lungo o JSON; DATE è testo ISO 8601; BOOL è un intero 0 o 1 (G2). Un tipo seguito da `?` ammette il valore vuoto (NULL). Tutte le chiavi primarie CHAR rispettano G1 (mai vuote), anche dove la colonna Vincoli non lo ripete.

Ogni tabella ha le colonne Attributo, Tipo, Unità, Significato e Vincoli. Nella colonna Vincoli PK, FK e UK sono quelle dello schema; gli altri codici rimandano alla tabella dei vincoli.

## Prodotto e schede tecniche

Un articolo ha una scheda di pressa e una di smalteria, e più articoli possono condividere la stessa scheda. Il tempo di cambio si calcola confrontando gli attributi delle schede, non i loro codici.

### Articolo

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice dell'articolo, con uno schema diverso da quello aziendale | PK |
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
| spessore | INT | mm (da confermare) | Spessore del pezzo; descrittivo, non entra nei tempi di cambio | G4 |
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
| colore | CHAR |  | Colore dell'impasto (da confermare) |  |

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

Le righe di tipo accidentale non scattano dal confronto tra due articoli: le usa il guasto (da confermare).

### Reparto

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice del reparto: pressa o smalteria | PK |
| descrizione | CHAR |  | Nome del reparto |  |

## Magazzino

Ogni articolo ha al massimo una riga. Un articolo senza riga non ha né giacenza né richiesta annua, quindi resta escluso dal riassortimento.

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_articolo | CHAR |  | Articolo a cui si riferisce la riga | PK, FK → Articolo |
| giacenza\_mq | INT | m² | Quantità disponibile a magazzino | G4 |
| giacenza\_minima\_mq | INT | m² | Soglia sotto la quale si crea o si corregge una ROTAZIONE (primo caso d'uso); è un dato del catalogo, non si calcola | G4 |
| richiesta\_annua\_mq | INT | m² all'anno | Quantità venduta in un anno; serve a calcolare la copertura di magazzino (quarto caso d'uso) | G4 |

## Ordini e programma

Ordine contiene ciò che occupa la linea: gli ordini del Commerciale non coperti dalla giacenza, le ROTAZIONI e i FERMI, cioè guasti bloccanti e manutenzioni programmate. Gli ordini coperti dalla giacenza non entrano né in Ordine né nel programma.

### Ordine

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice dell'ordine | PK |
| mq\_richiesti | INT | m² | Quantità che evade l'ordine; 0 per un FERMO | G4, O6, O10 |
| data\_limite | DATE? | data | Data entro cui la produzione deve finire; vuota per una ROTAZIONE e per un FERMO | G3, O2 |
| non\_prima\_di | CHAR? | data e ora | Data di rilascio: l'ordine non può partire prima, per esempio per un guasto parziale o un semilavorato mancante | G3 |
| codice\_articolo | CHAR? |  | Articolo da produrre; vuoto per un FERMO | FK → Articolo, O3, O8 |
| richiedente | CHAR |  | Tipo di ordine: ordine del Commerciale, ROTAZIONE o FERMO | O1, O2, O3, O8, O9, O10 |
| inizio\_fermo | CHAR? | data e ora | Inizio del fermo, agganciato all'orario; solo per un FERMO | G3, O9 |
| fine\_fermo | CHAR? | data e ora | Ripresa della linea dopo il fermo; solo per un FERMO | G3, O9 |

### Programma\_Produzione

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice della riga di programma | PK |
| mq\_da\_produrre | INT | m² | Quantità da produrre; non minore di mq\_richiesti, per il lotto minimo e per la resa; 0 per un FERMO | G4, O6, O10 |
| codice\_ordine | CHAR |  | Ordine a cui corrisponde la riga | FK → Ordine, UK, O4, O5 |
| posizione\_programma | INT |  | Posizione dell'ordine nella sequenza del programma; per un FERMO la calcola il tool dal suo orario | O7 |

Inizio, fine prevista e ritardo di un ordine non si memorizzano: li calcola il tool al momento della lettura.

Un FERMO occupa la linea da inizio\_fermo a fine\_fermo, e il riordino non lo sposta. Un ordine a cavallo di un fermo si interrompe all'inizio del fermo e riprende alla fine: nei calcoli il fermo vale come tempo non lavorato, come i turni non lavorati e i festivi.

## Log

Le proposte si scrivono solo nel log, e il database cambia quando il Supervisore le accetta (aggiornamento differito). Log\_Sistema ha una riga per operazione, Log\_Modifica\_Database una riga per ogni casella modificata. La traccia richiesta dalla consegna (richieste al modello, tool, parametri, risultati, token) sta in un altro log, fuori da questo schema.

### Log\_Sistema

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice dell'operazione | PK |
| utente | CHAR |  | Chi ha fatto l'operazione; nomi provvisori MODELLO, PROAD, PRODUZIONE | L4, L5, L9 |
| causa | CHAR |  | Tipo di operazione | L5 |
| descrizione | TEXT |  | Motivazione delle modifiche |  |
| visualizzazione | BOOL? |  | Il Supervisore ha visto la riga; vuoto per le segnalazioni, che non hanno caselle | G2, L1, L2, L3, L4, L8, L9 |
| accettazione | BOOL? |  | Il Supervisore ha accettato; vuoto per le segnalazioni | G2, L1, L2, L3, L4, L8, L9 |
| data\_modifica | CHAR | data e ora | Momento in cui la riga è stata scritta | G3 |
| data\_accettazione | CHAR? | data e ora | Momento della decisione del Supervisore, sia accettazione sia rifiuto | G3, L4, L8 |

I due BOOL e la data della decisione descrivono lo stato della riga:

| Stato | visualizzazione | accettazione | data\_accettazione |
| --- | --- | --- | --- |
| Segnalazione | vuoto | vuoto | vuota |
| In attesa, non vista | FALSE | FALSE | vuota |
| Vista, non ancora decisa | TRUE | FALSE | vuota |
| Rifiutata | TRUE | FALSE | valorizzata |
| Accettata, compresa la modifica diretta del Supervisore | TRUE | TRUE | valorizzata |

### Log\_Modifica\_Database

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice della casella modificata | PK |
| record | CHAR |  | Codice della riga modificata; per un inserimento in attesa la riga non esiste ancora | L7 |
| tabella | CHAR |  | Nome della tabella | L6 |
| colonna | CHAR |  | Nome della colonna | L6 |
| valore\_vecchio | CHAR? |  | Valore prima della modifica; vuoto per un inserimento |  |
| valore\_nuovo | CHAR? |  | Valore dopo la modifica; può essere vuoto, per esempio la data limite di una ROTAZIONE |  |
| codice\_id\_log | CHAR |  | Operazione a cui appartiene la casella | FK → Log\_Sistema |

## Scenario e calendario

Lo scenario raccoglie i parametri di produzione e il calendario, e ne è in vigore uno solo. Rappresenta anche ferie, scioperi, calamità e fermi coatti, a giorni interi; i fermi di qualche ora, come i guasti bloccanti e le manutenzioni, sono ordini di tipo FERMO. Lo modifica solo il Supervisore.

### Scenario\_produttivo

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice dello scenario | PK |
| produzione\_lotto\_minimo\_minuti | INT | minuti di lavoro | Durata di produzione che definisce il lotto minimo; 360 corrisponde a 6 ore | G4 |
| orizzonte\_congelato\_minuti | INT | minuti di lavoro | Durata dell'orizzonte congelato | G4, S8 |
| durata\_turno\_minuti | INT | minuti | Durata di un turno | G4, S6 |
| soglia\_riempimento\_programma\_minuti | INT | minuti di lavoro | Riempimento sotto il quale il sistema notifica il Supervisore | G4, S8 |
| ora\_inizio\_primo\_turno | CHAR | ora del giorno | Inizio del primo turno; serve a passare dal tempo di fabbrica (minuti da mezzanotte) al tempo civile | G3 |
| data\_creazione | CHAR | data e ora | Momento di creazione dello scenario | G3, S1 |
| nome\_condizione | CHAR |  | Nome dello scenario, per esempio ferie o sciopero |  |
| attivata | BOOL |  | Lo scenario è in vigore; un nuovo scenario nasce attivo | G2, S1, S2 |
| giorni\_copertura\_obiettivo | INT | giorni di calendario | Copertura a cui un riassortimento porta la giacenza (quarto caso d'uso); unica eccezione ai minuti di lavoro | G4 |

### Giorno\_lavorativo

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice della riga | PK |
| giorno\_settimana | CHAR |  | Giorno della settimana | S3, S5 |
| numero\_turni | INT | turni | Turni lavorati in quel giorno | G4, S6 |
| codice\_scenario\_produttivo | CHAR |  | Scenario a cui appartiene la riga | FK → Scenario\_produttivo, S3, S7 |

Un giorno della settimana che manca vale zero turni (S7).

### Giorno\_festivo

| Attributo | Tipo | Unità | Significato | Vincoli |
| --- | --- | --- | --- | --- |
| codice\_identificativo | CHAR |  | Codice della riga | PK |
| data\_festivo | DATE | data | Giorno di fabbrica non lavorato, per intero | G3, S4 |
| codice\_scenario\_produttivo | CHAR |  | Scenario a cui appartiene la riga | FK → Scenario\_produttivo, S4 |

## Dati derivati

Questi dati non hanno una colonna: li calcolano i tool partendo da quelle sopra. Sono qui perché anche loro hanno un'unità, e gli esiti attesi dei test dipendono dalle loro formule.

| Dato | Unità | Come si calcola | Dove serve |
| --- | --- | --- | --- |
| Area del pezzo | m² | lunghezza\_mm × larghezza\_mm / 1.000.000 | Velocità della linea |
| Velocità della linea | m² al minuto | pezzi\_min × area del pezzo, per il formato dell'articolo | Durate, lotto minimo |
| Lotto minimo | m² | produzione\_lotto\_minimo\_minuti × velocità; arrotondamento da decidere | Quantità delle ROTAZIONI, mq\_da\_produrre |
| Durata di produzione | minuti di lavoro | mq\_da\_produrre / velocità, arrotondata per eccesso | Inizio e fine degli ordini |
| Tempo di cambio | minuti di lavoro | Per ogni reparto, il massimo tra le righe di Tempi\_Standard che scattano; poi pressa + smalteria | Durate, riordino (C) |
| Fine prevista | data e ora | Durate e cambi sommati lungo la sequenza, sul calendario dello scenario, dal momento della lettura; i FERMI valgono come tempo non lavorato, e un ordine non parte prima di non\_prima\_di | Ritardi, confronto con le date limite |
| Ritardo di un ordine | tempo di calendario | Fine prevista − data limite, se positivo | D, versione con ritardi |
| Riempimento del programma | minuti di lavoro | Durate di produzione e cambi degli ordini a programma, FERMI esclusi (da confermare) | Notifica, quarto caso d'uso |
| Copertura di magazzino | giorni di calendario | giacenza\_mq / (richiesta\_annua\_mq / 365) | Quarto caso d'uso |
| ROTAZIONE di ripristino | m² | Il maggiore tra la quantità che riporta la giacenza alla minima e il lotto minimo | Primo caso d'uso |
| ROTAZIONE di riassortimento | m² | Il maggiore tra (richiesta\_annua\_mq / 365 × giorni\_copertura\_obiettivo − giacenza\_mq) e il lotto minimo | Quarto caso d'uso |

## Punti da confermare

Scrivendo il dizionario e aggiungendo i FERMI sono emersi dieci punti; nessuno blocca lo schema.

- [ ] Unità di `spessore` in Pressa\_Scheda: millimetri?
- [ ] `colore` di Terra è il colore dell'impasto?
- [ ] Riempimento del programma: conta durate di produzione e cambi? Anche le ROTAZIONI? I FERMI si escludono? Da quale istante?
- [ ] Arrotondamento del lotto minimo in m²: per eccesso garantisce almeno la durata dello scenario (punto 6 del 25/11).
- [ ] La ROTAZIONE nuova del primo caso d'uso segue la stessa regola di quella corretta (punto 10 del 22/11)?
- [ ] Ritardo: in giorni o in ore? La seconda scheda parla di giorni di ritardo.
- [ ] Nel log `utente` vale PROAD, nei casi d'uso l'attore è Supervisore Programmazione: serve un nome solo.
- [ ] Cambio dopo un FERMO: si calcola dall'articolo che lo precede, come se fossero consecutivi, oppure vale un riavvio completo?
- [ ] Chi inserisce le manutenzioni programmate: la modifica manuale (UC8) o un caso d'uso nuovo?
- [ ] Valori di `richiedente`: FERMO, oppure GUASTO e MANUTENZIONE distinti (O1)?
