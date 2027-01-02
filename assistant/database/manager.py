"""Gestore del database per conto del programma

Non conosce il modello.
"""
import os

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row
from psycopg import sql

load_dotenv()


def _connect():
    try:
        return psycopg.connect(
            host=os.getenv("POSTGRES_HOST", "localhost"),
            port=os.getenv("POSTGRES_PORT", "5432"),
            user=os.environ["POSTGRES_USER"],
            password=os.environ["POSTGRES_PASSWORD"],
            dbname=os.environ["POSTGRES_DB"],
            row_factory=dict_row,
        )
    except psycopg.OperationalError:
        raise ValueError("La base dati non risponde")


def get_scenario() -> dict | None:
    """
    Restituisce lo scenario produttivo in vigore.

    Ritorna un dizionario con tutte le colonne di scenario_produttivo.
    I tempi (soglia, orizzonte, turno, lotto minimo) sono in minuti (int).
    None se nessuno scenario è in vigore.
    """
    with _connect() as connection:
        return connection.execute(
            "SELECT * FROM scenario_produttivo WHERE attivata"
        ).fetchone()

def get_righe_programma(connection) -> list[dict]:
    """restituisci il risultato della SELECT di adesso, eseguita su connection"""
    return connection.execute(
                """ 
                SELECT  p.posizione_programma, p.mq_da_produrre AS quantita_mq, p.codice_identificativo AS codice_programma,
                        p.codice_ordine, o.richiedente AS tipo_ordine, o.data_limite, o.mq_richiesti,
                        a.codice_identificativo AS codice_articolo, a.nome_serie, a.nome_colore,
                        f.larghezza_mm, f.lunghezza_mm, f.pezzi_min, f.codice_identificativo AS formato,
                        ps.tampone, ps.terra,
                        ss.tipo_engobbio, ss.tipo_smalto,
                        ss.applicazione_engobbio, ss.applicazione_smalto,
                        ss.scheda_digitale
                FROM programma_produzione p
                JOIN ordine o ON o.codice_identificativo = p.codice_ordine
                JOIN articolo a ON a.codice_identificativo = o.codice_articolo
                JOIN pressa_scheda ps ON ps.codice_identificativo = a.scheda_pressa
                JOIN tampone t ON t.codice_identificativo = ps.tampone
                JOIN formato f ON f.codice_identificativo = t.formato
                JOIN smalteria_scheda ss ON ss.codice_identificativo = a.scheda_smalteria
                JOIN applicazione a1 ON a1.codice_identificativo = ss.applicazione_engobbio
                JOIN applicazione a2 ON a2.codice_identificativo = ss.applicazione_smalto
                ORDER BY p.posizione_programma
                """
            ).fetchall()

def get_programma() -> list[dict]:
    """
    Restituisce il programma di produzione.
    
    Ritorna una lista di dizionari con un dizionario per riga.
    Se non ci sono ordini l'elenco è vuoto.
    pezzi_min è un Decimal
    Le voci data_limite e scheda_digitale possono essere None.
    """
    with _connect() as connection:
        return get_righe_programma(connection)

def get_tempi_standard() -> list[dict]:
    """
    Restituisce i tempi standard per ogni applicazione.
    
    Ritorna una lista di dizionari con un dizionario per riga.
    I minuti sono interi.
    """
    with _connect() as connection:
        return connection.execute(
            """
            SELECT * 
            FROM tempi_standard
            """
        ).fetchall()

def get_calendario() -> dict[str, list[dict]]:
    """
    Restituisce il calendario di attivtà della produzione.
    
    Il dizionario ha due chiavi:
    - 'lavorativi': giorno della settimana e numero di turni; un giorno assente vale 0 turni
    - 'festivi': date che fanno eccezione, con il loro numero di turni; una data assente è un giorno normale.
    La lista contiene il dizionario con il giorno e il numero di turni.
    """
    with _connect() as connection:
        lavorativi = connection.execute(
            """
            SELECT l.giorno_settimana, l.numero_turni
            FROM giorno_lavorativo l
            JOIN scenario_produttivo s ON s.codice_identificativo = l.codice_scenario_produttivo
            WHERE s.attivata
            """
        ).fetchall()
        festivi = connection.execute(
            """
            SELECT f.data_festivo, f.numero_turni
            FROM giorno_festivo f
            JOIN scenario_produttivo s ON s.codice_identificativo = f.codice_scenario_produttivo
            WHERE s.attivata
            """
        ).fetchall()
        return {"lavorativi": lavorativi, "festivi": festivi}

def get_articoli_by_name(parole: list[str]) -> list[dict]:
    """
    Restutuisce gli articoli il cui nome corrisponde al testo passato come parametro; se gli articoli sono più 
    d'uno o nessuno, il modello chiede chiarimenti al Supervisore.
    
    Ritorna una lista di dizionari con le chiavi "codice_articolo", "nome_serie", "nome_colore", 
    "lunghezza_mm", "larghezza_mm".
    """
    with _connect() as connection:
        return connection.execute(
            """
            SELECT  a.codice_identificativo AS codice_articolo, 
                    a.nome_serie, a.nome_colore, 
                    f.larghezza_mm, f.lunghezza_mm
            FROM articolo a 
            JOIN pressa_scheda ps ON ps.codice_identificativo = a.scheda_pressa
            JOIN tampone t ON t.codice_identificativo = ps.tampone
            JOIN formato f ON f.codice_identificativo = t.formato
            WHERE a.codice_identificativo <> '000'
            AND a.nome_serie || ' ' || a.nome_colore ILIKE ALL(%s)
            ORDER BY a.codice_identificativo
            """,
            ([f"%{parola}%" for parola in parole],)
        ).fetchall()

def get_articolo(codice: str) -> dict | None:
    """
    Restituisce la situazione giacenza di un articolo.
    
    Ritorna un dizionario con i seguenti campi: "codice_articolo", "nome_serie", "nome_colore",
     "lunghezza_mm", "larghezza_mm", "giacenza_mq", "giacenza_minima_mq", "ordini"
    """
    with _connect() as connection:
            return connection.execute(
                """
                SELECT  a.codice_identificativo AS codice_articolo,
                        a.nome_serie, a.nome_colore, 
                        f.larghezza_mm, f.lunghezza_mm, 
                        m.giacenza_mq, m.giacenza_minima_mq
                FROM articolo a 
                JOIN pressa_scheda ps ON ps.codice_identificativo = a.scheda_pressa
                JOIN tampone t ON t.codice_identificativo = ps.tampone
                JOIN formato f ON f.codice_identificativo = t.formato
                JOIN magazzino m ON m.codice_articolo = a.codice_identificativo
                WHERE a.codice_identificativo = %s
                """,
                (codice,)
            ).fetchone()

def get_formato(codice: str) -> dict | None:
    """
    Restituisce i parametri di un formato dato il codice dell'articolo di quel formato
    
    Ritorna un dizionario con i seguenti campi: "lunghezza_mm", "larghezza_mm", "pezzi_min"
    """
    with _connect() as connection:
        return connection.execute(
            """
            SELECT f.larghezza_mm, f.lunghezza_mm, f.pezzi_min
            FROM articolo a 
            JOIN pressa_scheda ps ON ps.codice_identificativo = a.scheda_pressa
            JOIN tampone t ON t.codice_identificativo = ps.tampone
            JOIN formato f ON f.codice_identificativo = t.formato
            WHERE a.codice_identificativo = %s
            """,
            (codice,)
        ).fetchone()

def get_schede(codice: str) -> dict | None:
    """
    Restituisce i dati di produzione di un articolo, presi dalle sue schede di pressa e smalteria.

    Ritorna un dizionario con le stesse chiavi di get_programma, senza quelle dell'ordine:
    "codice_articolo", "nome_serie", "nome_colore", "larghezza_mm", "lunghezza_mm", "pezzi_min",
    "formato", "tampone", "terra", "tipo_engobbio", "tipo_smalto", "applicazione_engobbio",
    "applicazione_smalto", "scheda_digitale".
    pezzi_min è un Decimal
    La voce scheda_digitale può essere None.
    None se l'articolo non esiste.
    """
    with _connect() as connection:
        return connection.execute(
        """
        SELECT  a.codice_identificativo AS codice_articolo, a.nome_serie, a.nome_colore,
                f.larghezza_mm, f.lunghezza_mm, f.pezzi_min, f.codice_identificativo AS formato,
                ps.tampone, ps.terra,
                ss.tipo_engobbio, ss.tipo_smalto,
                ss.applicazione_engobbio, ss.applicazione_smalto,
                ss.scheda_digitale
        FROM articolo a
        JOIN pressa_scheda ps ON ps.codice_identificativo = a.scheda_pressa
        JOIN tampone t ON t.codice_identificativo = ps.tampone
        JOIN formato f ON f.codice_identificativo = t.formato
        JOIN smalteria_scheda ss ON ss.codice_identificativo = a.scheda_smalteria
        JOIN applicazione a1 ON a1.codice_identificativo = ss.applicazione_engobbio
        JOIN applicazione a2 ON a2.codice_identificativo = ss.applicazione_smalto
        WHERE a.codice_identificativo = %s
        """,
        (codice,)
    ).fetchone()

def get_ultimi_numeri() -> dict:
    """
    Restituisce il numero più alto già usato nei codici di ogni tabella in cui scrive una proposta.

    Ritorna un dizionario con le chiavi "ordine", "programma_produzione", "log_sistema",
    "log_modifica_database". I valori sono interi, 0 se la tabella è vuota.
    """
    with _connect() as connection:
        return connection.execute(
            """
            SELECT  (SELECT COALESCE(MAX(substring(codice_identificativo FROM '[0-9]+$')::int), 0) FROM ordine) AS ordine,
                    (SELECT COALESCE(MAX(substring(codice_identificativo FROM '[0-9]+$')::int), 0) FROM programma_produzione) AS programma_produzione,
                    (SELECT COALESCE(MAX(substring(codice_identificativo FROM '[0-9]+$')::int), 0) FROM log_sistema) AS log_sistema,
                    (SELECT COALESCE(MAX(substring(codice_identificativo FROM '[0-9]+$')::int), 0) FROM log_modifica_database) AS log_modifica_database
            """
        ).fetchone()

def insert_proposta(causa: str, azione: str, caselle: list[dict]):
    """
    Registra una proposta in attesa della decisione del Supervisore. Non cambia i dati di produzione.

    Ritorna un dizionario con le chiavi "codice_proposta", "causa", "data_modifica".
    """
    numeri = get_ultimi_numeri()
    codice_proposta = f"LOG-{numeri['log_sistema'] + 1:03d}"
    try:
        with _connect() as connection:
            proposta = connection.execute(
                """
                INSERT INTO log_sistema(codice_identificativo,
                                        utente,
                                        causa,
                                        descrizione,
                                        visualizzazione,
                                        accettazione,
                                        data_modifica
                )
                VALUES ( %s,
                        (SELECT codice_identificativo FROM utente WHERE ruolo = 'MODELLO'), 
                        %s, 
                        %s, 
                        FALSE, 
                        FALSE, 
                        now()
                )
                RETURNING codice_identificativo AS codice_proposta, causa, data_modifica
                """,
                (codice_proposta, causa, azione)
            ).fetchone()
            for numero, casella in enumerate(caselle, start=numeri['log_modifica_database'] + 1):
                connection.execute(
                    """
                    INSERT INTO log_modifica_database (
                        codice_identificativo, 
                        record, 
                        tabella,
                        colonna,
                        valore_vecchio,
                        valore_nuovo,
                        codice_id_log
                    )
                    VALUES (
                        %s, 
                        %s,
                        %s,
                        %s,
                        %s,
                        %s,
                        %s
                    )
                    """,
                    (f"MOD-{numero:03d}",
                    casella['record'],
                    casella['tabella'],
                    casella['colonna'],
                    casella['valore_vecchio'],
                    casella['valore_nuovo'],
                    codice_proposta
                    )
                )
            return proposta
    except psycopg.errors.UniqueViolation as errore:
        raise ValueError("C'è già una proposta in attesa: va accettata o rifiutata prima di registrarne un'altra") from errore

def get_proposta_in_attesa() -> dict | None:
    """
    Restituisce la proposta in attesa della decisione del Supervisore, con le sue caselle.

    Ritorna un dizionario con le chiavi "codice_proposta", "causa", "azione", "data_modifica",
    "visualizzazione", "modifica_database".
    modifica_database è una lista di dizionari con le chiavi "record", "tabella", "colonna",
    "valore_vecchio", "valore_nuovo"; i valori sono testo o None.
    None se nessuna proposta è in attesa.
    """
    with _connect() as connection:
        proposta = connection.execute(
            """
            SELECT  codice_identificativo AS codice_proposta,
                    causa, 
                    descrizione AS azione, 
                    data_modifica,
                    visualizzazione
            FROM log_sistema
            WHERE data_accettazione IS NULL
            """
        ).fetchone()
        if proposta is None:
            return None
        proposta['modifica_database'] = connection.execute(
            """
            SELECT  record, 
                    tabella, 
                    colonna, 
                    valore_vecchio, 
                    valore_nuovo
            FROM log_modifica_database
            WHERE codice_id_log = %s
            ORDER BY codice_identificativo
            """,
            (proposta['codice_proposta'],)
        ).fetchall()
    return proposta

def set_proposta_visualizzata(codice_proposta: str) -> None:
    """
    Segna una proposta come vista dal Supervisore. La proposta resta in attesa della decisione.

    Va chiamata prima di accettare o rifiutare: la base dati non accetta una decisione
    su una proposta non vista (L8).
    """
    with _connect() as connection:
        connection.execute(
            """
            UPDATE log_sistema
            SET visualizzazione = TRUE
            WHERE codice_identificativo = %s
            """,
            (codice_proposta,)
        )

def raggruppa_caselle(caselle: list[dict]) -> dict:
    """
    Raggruppa le caselle per riga da modificare. Non legge e non scrive niente.

    Ritorna un dizionario: la chiave è la tupla (tabella, record), il valore la lista delle sue caselle.
    L'ordine dei gruppi è quello in cui le righe compaiono nell'elenco.
    """
    gruppi = {}
    for casella in caselle:
        chiave = (casella['tabella'], casella['record'])
        if chiave not in gruppi:
            gruppi[chiave] = []
        gruppi[chiave].append(casella)
    return gruppi

def trova_chiave(tabella: str) -> str:
    """Restituisce il nome della colonna che fa da chiave primaria nella tabella."""
    if tabella == 'magazzino':
        return 'codice_articolo'
    return 'codice_identificativo'

def get_riga(connection, tabella: str, record: str) -> dict | None:
    """
    Restituisce una riga di una tabella, com'è adesso nella transazione della connessione ricevuta.

    Ritorna un dizionario con tutte le colonne della tabella. None se la riga non esiste.
    """
    chiave = trova_chiave(tabella)
    query = sql.SQL("SELECT * FROM {} WHERE {} = %s").format(sql.Identifier(tabella), 
                                                              sql.Identifier(chiave))
    return connection.execute(query, (record,)).fetchone()

def controlla_caselle(riga: dict | None, gruppo: list[dict]) -> None:
    """
    Controlla che i valori vecchi delle caselle siano ancora quelli della riga. Non scrive niente.

    riga è None se nella base dati la riga non esiste.
    Solleva ValueError alla prima differenza: la proposta non si può più applicare (UC1 10a).
    """
    for casella in gruppo:
        attuale = None
        if riga and riga[casella['colonna']] is not None:
            attuale = str(riga[casella['colonna']])
        if attuale != casella['valore_vecchio']:
            raise ValueError(f"La proposta non si può più applicare: {casella['colonna']} di {casella['record']} "
                 f"era {casella['valore_vecchio']}, ora è {attuale}")

def update_riga(connection, tabella: str, record: str, gruppo: list[dict]) -> None:
    """
    Scrive i valori nuovi delle caselle in una riga che esiste già.

    Lavora nella transazione della connessione ricevuta: non conferma le modifiche.
    """
    chiave = trova_chiave(tabella)
    for casella in gruppo:
        query = sql.SQL("UPDATE {} SET {} = %s WHERE {} = %s").format(sql.Identifier(tabella),
                                                                sql.Identifier(casella['colonna']),
                                                                sql.Identifier(chiave)
                                                                )
        connection.execute(query, (casella['valore_nuovo'], record))

def insert_riga(connection, tabella: str, record: str, gruppo: list[dict]) -> None:
    """Inserisce una riga nuova con tutte le sue colonne in una sola istruzione. Non conferma le modifiche."""
    nomi = [sql.Identifier(trova_chiave(tabella))]
    valori = [record]
    for casella in gruppo:
        nomi.append(sql.Identifier(casella['colonna']))
        valori.append(casella['valore_nuovo'])
    segnaposto = [sql.Placeholder()] * len(nomi) 
    query = sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(sql.Identifier(tabella),
                                                              sql.SQL(', ').join(nomi),
                                                              sql.SQL(', ').join(segnaposto))
    connection.execute(query, valori)

def applica_caselle(connection, caselle: list[dict]) -> None:
    """
    Applica le caselle di una proposta: per ogni riga controlla i valori vecchi, poi inserisce o aggiorna.

    Lavora nella transazione della connessione ricevuta: non conferma le modifiche.
    """
    for (tabella, record), gruppo in raggruppa_caselle(caselle).items():
        riga = get_riga(connection, tabella, record)
        controlla_caselle(riga, gruppo)
        if riga is None:
            insert_riga(connection, tabella, record, gruppo)
        else:
            update_riga(connection, tabella, record, gruppo)
    connection.execute("SET CONSTRAINTS ALL IMMEDIATE")

def accetta_proposta(codice_proposta: str) -> None:
    proposta = get_proposta_in_attesa()
    if proposta is None or proposta['codice_proposta'] != codice_proposta:
        raise ValueError(f"La proposta {codice_proposta} non è in attesa di una decisione")
    with _connect() as connection:
        applica_caselle(connection, proposta['modifica_database'])
        connection.execute(
            """
            UPDATE log_sistema
            SET accettazione = TRUE, data_accettazione = now()
            WHERE codice_identificativo = %s
            """,
            ((codice_proposta,))
        )

def get_programma_proposto(caselle: list[dict]) -> list[dict]:
    """
    Restituisce il programma come diventerebbe applicando le caselle, con le stesse chiavi di get_programma.

    Applica, legge e annulla: nella base dati non resta niente.
    """
    with _connect() as connection:
        with connection.transaction(force_rollback=True):
            applica_caselle(connection, caselle)
            return get_righe_programma(connection)

def rifiuta_proposta(codice_proposta: str) -> None:
    """Segna la proposta come rifiutata. Il programma non cambia."""
    proposta = get_proposta_in_attesa()
    if proposta is None or proposta['codice_proposta'] != codice_proposta:
        raise ValueError(f"La proposta {codice_proposta} non è in attesa di una decisione")
    with _connect() as connection:
        connection.execute(
            """
            UPDATE log_sistema
            SET data_accettazione = now()
            WHERE codice_identificativo = %s
            """,
            ((codice_proposta,))
        )