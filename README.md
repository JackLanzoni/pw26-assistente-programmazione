# Assistente alla programmazione della produzione

Project work PW 26, corso di laurea L-31 Informatica per le Aziende Digitali, Università Telematica Pegaso.
Autore: Giacomo Lanzoni.

Un agente AI che affianca il Supervisore della programmazione in un'azienda ceramica. Il Supervisore scrive in linguaggio naturale, per esempio "Servono 1000 mq di ART-004 per l'8 febbraio". L'agente legge giacenze e programma, calcola che cosa produrre e quando sarebbe pronto, e registra una **proposta**. Il programma cambia solo se il Supervisore la accetta.

L'azienda è inventata, come tutti i dati.

## Come è fatto
```text
pw26-assistente-programmazione/
├── assistant/                     # l'applicazione
│   ├── interface/
│   │   └── cli.py                 # interfaccia da terminale
│   ├── application/
│   │   └── controller.py          # collega interfaccia, harness e base dati
│   ├── harness/
│   │   ├── processor.py           # ciclo agentico
│   │   ├── client.py              # client MCP
│   │   ├── adapter.py             # interfaccia comune per i modelli
│   │   ├── adapter_ollama.py      # adattatore per Ollama
│   │   ├── configuration.py       # impostazioni
│   │   └── logger.py              # log delle esecuzioni
│   ├── mcp_server/
│   │   ├── tool.py                # tool esposti al modello
│   │   └── function.py            # letture e calcoli sul programma
│   └── database/
│       └── manager.py             # accesso a PostgreSQL
├── data/
│   └── config.json                # configurazione
├── database/
│   ├── 01_schema.sql              # tabelle e vincoli
│   ├── 02_dati_base.sql           # dati necessari all'avvio
│   ├── 03_dati_dimostrativi.sql   # articoli, magazzino e ordini inventati
│   └── prove_vincoli.sql          # verifica dei vincoli
├── requisiti/
│   ├── business_case.md
│   ├── specifica_supplementare.md
│   ├── glossario.md
│   └── deployment.md
├── docs/
│   ├── progettazione/
│   │   ├── casi_uso/              # diagramma e schede dei casi d'uso
│   │   ├── er/                    # schema ER e dizionario dei dati
│   │   ├── sequenza/              # diagrammi di sequenza e delle classi
│   │   ├── stati/                 # ciclo agentico e stati
│   │   └── tool/                  # catalogo, schede e tracciabilità dei tool
│   └── prove/
│       ├── prova_modello.py       # scenari automatici con il modello vero
│       ├── modello_<data>/        # log ed esito di ogni batteria
│       └── terminale_2027-01-02/  # scenari provati a mano
├── tests/                         # test automatici (pytest)
├── .env.example                   # modello per il file .env
├── docker-compose.yml             # PostgreSQL
├── Modelfile                      # configurazione del modello Ollama
├── avvia.sh                       # prepara l'ambiente di sviluppo
├── pytest.ini
├── requirements.txt
├── LICENSE
└── README.md
```
```
terminale ─ controller ─ harness ─ server MCP ─ funzioni di calcolo ─ gestione dei dati ─ PostgreSQL
                            │
                     modello (Ollama)
```

- **Harness:** il ciclo agentico, con un limite di iterazioni, le condizioni di arresto, la gestione degli errori e il log di ogni passo. È scritto senza framework agentici.
- **Server MCP:** sette tool, di cui uno solo scrive, e scrive soltanto proposte.
- **Base dati:** contiene anche le regole di integrità, sotto forma di vincoli e trigger.
- **Modello:** dietro un adattatore, così si può sostituire senza toccare il resto.

| Tool | Cosa fa |
| --- | --- |
| `leggi_programma` | elenca gli ordini in sequenza, con fine prevista e ritardo |
| `leggi_articolo` | giacenza e ordini di un articolo |
| `cerca_articoli_per_nome` | trova gli articoli per serie e colore |
| `calcola_riempimento` | dice se il programma dà abbastanza lavoro alla linea |
| `calcola_produzione_articolo` | decide come coprire una richiesta di materiale |
| `calcola_data` | fine prevista e ritardo di un lotto nuovo |
| `scrivi_proposta` | registra la proposta, in attesa della decisione |

## Installazione

Serve avere installati:

- [Python](https://www.python.org/downloads/) 3.12
- [Docker Desktop](https://www.docker.com/products/docker-desktop/), per la base dati
- [Ollama](https://ollama.com/download), per il modello; `gemma4:12b` occupa circa 7,6 GB
- Git

Il sistema è stato sviluppato e provato su macOS con Apple Silicon. I comandi sono per macOS e Linux; dove cambiano, è indicato quello per Windows (PowerShell).

**1. Scarica il progetto**

```bash
git clone https://github.com/JackLanzoni/pw26-assistente-programmazione.git
cd pw26-assistente-programmazione
```

**2. Prepara l'ambiente Python**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Su Windows: `py -3.12 -m venv .venv`, poi `.venv\Scripts\Activate.ps1`.

**3. Crea il file `.env`** con i parametri della base dati. I valori di esempio vanno bene così.

```bash
cp .env.example .env
```

**4. Avvia la base dati.** Docker Desktop deve essere aperto. Al primo avvio la base dati si crea da sola, con i dati dimostrativi.

```bash
docker compose up -d
```

**5. Prepara il modello.** Ollama deve essere aperto. La prima volta scarica il modello.

```bash
ollama create gemma4-pw -f Modelfile
```

## Uso

```bash
python -m assistant.interface.cli
```

Si scrive la richiesta dopo `>`. Un esempio, da una prova vera:

```
> Mi servono 200 metri quadri dell'articolo ART-002 per il 20 gennaio
Proposta LOG-001 registrata, in attesa della tua decisione. [...]
ART-002, giacenza_mq 1300->1100
Accetti la proposta? (sì/no) no
Proposta rifiutata: il programma non cambia.
```

Altre richieste da provare:

- `Quali ordini ci sono a programma?`
- `Il programma è abbastanza pieno?`
- `Quanto Marmo Blu abbiamo in magazzino?`
- `Servono 1000 mq di ART-004 per` seguito da una data futura: serve un lotto nuovo

`nuova` ricomincia la conversazione, `esci` chiude il programma. Se si chiude il terminale con una proposta in attesa, la si ritrova al riavvio.

**Le volte successive** bastano Docker e Ollama aperti, poi:

```bash
source .venv/bin/activate
docker compose up -d
python -m assistant.interface.cli
```

`avvia.sh` è lo script usato durante lo sviluppo: richiede macOS e un ambiente conda di nome `pw26`.

### Impostazioni

`data/config.json` contiene il modello, l'indirizzo di Ollama, il numero massimo di iterazioni, il tempo massimo e un interruttore per ogni tool. Un tool a `false` non viene mostrato al modello.

### Log

Ogni esecuzione scrive un file CSV in `data/logs`: richieste al modello, tool chiamati, parametri, risultati, token, motivo dell'arresto e decisione del Supervisore.

### Ripartire dai dati iniziali

Una proposta accettata cambia davvero i dati. Per tornare a quelli dimostrativi:

```bash
docker compose down -v
docker compose up -d
```

`-v` cancella tutta la base dati, comprese le proposte registrate. Le date limite degli ordini dimostrativi si contano dal giorno in cui la base dati viene creata: dopo qualche giorno conviene ricrearla.

## Test

```bash
pytest
```

Servono la base dati accesa e i dati iniziali. I test non usano il modello e non lasciano modifiche.

Le prove con il modello vero sono in `docs/prove`, con i log e gli esiti:

- `python docs/prove/prova_modello.py` ripete i dodici scenari automatici;
- `docs/prove/terminale_2027-01-02` contiene i cinque provati a mano, tra cui la conferma negata, un tool spento e un tool fallito.

## Documentazione

| Cartella | Contenuto |
| --- | --- |
| `requisiti` | business case, specifica supplementare, glossario, deployment |
| `docs/progettazione` | casi d'uso, schema ER, diagrammi di sequenza, delle classi e di stato, schede dei tool |
| `docs/prove` | prove con il modello |
| `database` | schema e dati in SQL |

## Limiti

- È una dimostrazione: gira su un solo computer, con un utente alla volta e senza accesso con password.
- È realizzata la richiesta di materiale (UC1). Del riassortimento (UC4) c'è solo la verifica del riempimento. Guasti, riordino e cambio di data sono progettati ma non realizzati.
- Dopo un rifiuto la richiesta si riscrive da capo.
- L'adattatore disponibile è uno solo, per Ollama.

## Uso di assistenti AI

Il progetto è stato ideato, progettato e sviluppato sotto la responsabilità dell'autore, con il supporto di Claude (Anthropic) come strumento di assistenza alla progettazione, alla programmazione e alla verifica.

L'interazione è avvenuta tramite chat, con accesso in sola lettura alla cartella del progetto. La selezione delle soluzioni, la loro integrazione e la verifica dei risultati sono rimaste sotto il controllo dell'autore, che ha gestito direttamente l'inserimento dei file.

**Metodo.** L'autore ha definito le scelte progettuali, elaborato le bozze e sviluppato le principali componenti applicative. Claude è stato utilizzato per verificare la coerenza della documentazione, confrontare soluzioni alternative, approfondire aspetti implementativi e individuare possibili errori.

Durante la programmazione, il supporto ha incluso spiegazioni, pseudocodice, suggerimenti di correzione e generazione di test. L'autore ha mantenuto il controllo delle scelte implementative, dell'integrazione delle componenti e della verifica del comportamento complessivo del sistema.

| Componente | Modalità di sviluppo e contributo AI |
| --- | --- |
| Casi d'uso, schema ER | Elaborazione dell'autore, con supporto alla revisione e alla verifica formale |
| Diagrammi di stato, di sequenza e delle classi | Elaborazione dell'autore; allineamento finale al codice eseguito da Claude, con verifica dell'autore |
| Schede dei tool | Prima stesura dell'autore; allineamento al codice ed esempi generati da Claude, con verifica dell'autore |
| Business case | Elaborazione congiunta, con integrazione e revisione dell'autore |
| Specifica supplementare, glossario, dizionario dei dati, deployment | Elaborazione congiunta; allineamento finale al codice eseguito da Claude, con verifica dell'autore |
| `database`: tabelle | Definizione dell'autore, con suggerimenti su alcuni vincoli |
| `database`: trigger, indici, dati, verifica dei vincoli | Implementazione prevalentemente affidata a Claude, con verifica dell'autore |
| `manager.py`, `function.py` | Sviluppo prevalentemente dell'autore, con supporto tramite pseudocodice, correzioni e generazione di alcune funzioni |
| `tool.py` | Sviluppo congiunto, con supporto AI soprattutto nella formulazione delle descrizioni dei tool |
| `processor.py`, il ciclo agentico | Ciclo agentico sviluppato dall'autore, con supporto AI per la struttura iniziale e il prompt di sistema |
| `client.py`, `controller.py`, `cli.py` | Implementazione dell'autore a partire da una struttura iniziale suggerita da Claude |
| `configuration.py`, `logger.py`, `adapter.py`, `adapter_ollama.py` | Codice prevalentemente generato da Claude, con integrazione e adattamenti dell'autore |
| Test e `prova_modello.py` | Test prevalentemente generati da Claude, con alcuni contributi diretti dell'autore |
| `docker-compose.yml`, `Modelfile`, `avvia.sh`, questo README | File predisposti con assistenza AI |

**Tracciabilità delle decisioni.** Durante lo sviluppo è stata mantenuta una registrazione delle scelte e delle proposte emerse nelle sessioni di lavoro, distinguendo tra iniziative dell'autore (J), suggerimenti di Claude successivamente rielaborati dall'autore (C→J) e suggerimenti di Claude recepiti senza modifiche sostanziali (C).

Alla mattina del 2 gennaio 2027 risultano 539 registrazioni, classificate rispettivamente nel 64%, 13% e 23% dei casi.

Questi valori descrivono l'origine delle proposte registrate, non il peso progettuale dei singoli interventi né una ripartizione della responsabilità sul progetto. La classificazione è stata prodotta da Claude nei riepiloghi delle sessioni e va considerata indicativa.

Le decisioni sull'adozione delle soluzioni e la responsabilità del risultato finale sono rimaste in capo all'autore.

Claude non fa parte del sistema: il modello dell'agente è `gemma4:12b`, in locale.

## Licenza e uso commerciale

Il progetto è distribuito con la licenza PolyForm Noncommercial 1.0.0, nel file `LICENSE`: studio, ricerca e prove sono liberi. Per l'uso commerciale serve una licenza separata dell'autore, da chiedere con una issue su questo repository.
