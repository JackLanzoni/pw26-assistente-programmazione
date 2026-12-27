DO $$
BEGIN
    EXECUTE format('ALTER DATABASE %I SET timezone TO %L', current_database(), 'Europe/Rome');
END;
$$;

CREATE TABLE Formato (
    codice_identificativo TEXT PRIMARY KEY NOT NULL CONSTRAINT g1_formato CHECK(codice_identificativo <> ''),
    lunghezza_mm INTEGER NOT NULL CONSTRAINT g4_lunghezza_mm CHECK(lunghezza_mm >= 1),
    larghezza_mm INTEGER NOT NULL CONSTRAINT g4_larghezza_mm CHECK(larghezza_mm >= 1),
    pezzi_min NUMERIC NOT NULL CONSTRAINT g4_pezzi_min CHECK(pezzi_min > 0)
);

CREATE TABLE Terra (
    codice_identificativo TEXT PRIMARY KEY NOT NULL CONSTRAINT g1_terra CHECK(codice_identificativo <> ''),
    colore TEXT NOT NULL
);

CREATE TABLE Smalto (
    codice_identificativo TEXT PRIMARY KEY NOT NULL CONSTRAINT g1_smalto CHECK(codice_identificativo <> ''),
    nome_smalto TEXT NOT NULL
);

CREATE TABLE Applicazione (
    codice_identificativo TEXT PRIMARY KEY NOT NULL CONSTRAINT g1_applicazione CHECK(codice_identificativo <> ''),
    nome_applicazione TEXT NOT NULL
);

CREATE TABLE Digitale (
    codice_identificativo TEXT PRIMARY KEY NOT NULL CONSTRAINT g1_digitale CHECK(codice_identificativo <> ''),
    nome_grafica TEXT NOT NULL,
    impostazioni_grafiche TEXT NOT NULL
);

CREATE TABLE Tampone (
    codice_identificativo TEXT PRIMARY KEY NOT NULL CONSTRAINT g1_tampone CHECK(codice_identificativo <> ''),
    nome TEXT NOT NULL,
    formato TEXT REFERENCES Formato NOT NULL
);

CREATE TABLE Pressa_Scheda (
    codice_identificativo TEXT PRIMARY KEY NOT NULL CONSTRAINT g1_pressa_scheda CHECK(codice_identificativo <> ''),
    spessore NUMERIC NOT NULL CONSTRAINT g4_spessore CHECK(spessore >= 1),
    impostazioni_pressa TEXT NOT NULL,
    tampone TEXT REFERENCES Tampone NOT NULL,
    terra TEXT REFERENCES Terra NOT NULL
);

CREATE TABLE Smalteria_Scheda (
    codice_identificativo TEXT PRIMARY KEY NOT NULL CONSTRAINT g1_smalteria_scheda CHECK(codice_identificativo <> ''),
    impostazioni_engobbio TEXT NOT NULL,
    impostazioni_smalto TEXT NOT NULL,
    tipo_engobbio TEXT REFERENCES Smalto NOT NULL,
    tipo_smalto TEXT REFERENCES Smalto NOT NULL,
    applicazione_engobbio TEXT REFERENCES Applicazione NOT NULL,
    applicazione_smalto TEXT REFERENCES Applicazione NOT NULL,
    scheda_digitale TEXT REFERENCES Digitale
);

CREATE TABLE Articolo (
    codice_identificativo TEXT PRIMARY KEY NOT NULL CONSTRAINT g1_articolo CHECK(codice_identificativo <> ''),
    nome_serie TEXT NOT NULL,
    nome_colore TEXT NOT NULL,
    scheda_pressa TEXT REFERENCES Pressa_Scheda NOT NULL,
    scheda_smalteria TEXT REFERENCES Smalteria_Scheda NOT NULL
);

CREATE TABLE Reparto (
    codice_identificativo TEXT PRIMARY KEY NOT NULL CONSTRAINT g1_reparto CHECK(codice_identificativo <> ''),
    descrizione TEXT NOT NULL
);

CREATE TABLE Tempi_Standard (
    tipo_reparto TEXT REFERENCES Reparto NOT NULL, 
    attributo TEXT NOT NULL CONSTRAINT t2_attributo CHECK(attributo IN('tampone', 'terra', 'tipo_engobbio', 'tipo_smalto', 'applicazione_engobbio', 'applicazione_smalto', 'scheda_digitale', 'formato')),
    tipo TEXT NOT NULL CONSTRAINT t1_tipo CHECK(tipo IN ('attiva', 'disattiva', 'cambio', 'accidentale')),
    minuti INTEGER NOT NULL CONSTRAINT g4_minuti CHECK(minuti >= 0),
    
    PRIMARY KEY (tipo_reparto, attributo, tipo),
    CONSTRAINT t3_tipo 
    CHECK (tipo <> 'disattiva' OR minuti = 0)
);

CREATE TABLE Magazzino (
    codice_articolo TEXT PRIMARY KEY REFERENCES Articolo NOT NULL, 
    giacenza_mq INTEGER NOT NULL CONSTRAINT g4_giacenza_mq CHECK(giacenza_mq >= 0),
    giacenza_minima_mq INTEGER NOT NULL CONSTRAINT g4_giacenza_minima_mq CHECK(giacenza_minima_mq >= 0),
    richiesta_annua_mq INTEGER NOT NULL CONSTRAINT g4_richiesta_annua_mq CHECK(richiesta_annua_mq >= 0)
);

CREATE TABLE Ordine (
    codice_identificativo TEXT PRIMARY KEY NOT NULL CONSTRAINT g1_ordine CHECK (codice_identificativo <> ''),
    mq_richiesti INTEGER  NOT NULL CONSTRAINT g4_mq_richiesti CHECK(mq_richiesti >= 1),
    data_limite DATE,
    non_prima_di TIMESTAMPTZ,
    codice_articolo TEXT REFERENCES Articolo NOT NULL,
    richiedente TEXT NOT NULL

    CONSTRAINT o2_data_limite
    CHECK ((data_limite IS NULL) = (richiedente IN ('ROTAZIONE', 'FERMO'))),
    CONSTRAINT o8_ordine_fermo
    CHECK ((codice_articolo = '000') = (richiedente = 'FERMO')),
    CONSTRAINT o1_richiedente
    CHECK(richiedente IN ('LOTTO', 'ROTAZIONE', 'FERMO'))
);

CREATE TABLE Programma_Produzione (
    codice_identificativo TEXT PRIMARY KEY NOT NULL CONSTRAINT g1_programma_produzione  CHECK (codice_identificativo <> ''),
    mq_da_produrre INTEGER NOT NULL CONSTRAINT g4_mq_da_produrre CHECK(mq_da_produrre >= 1),
    codice_ordine TEXT NOT NULL REFERENCES Ordine UNIQUE,
    posizione_programma  INTEGER NOT NULL
    
    CONSTRAINT o7_posizione_programma UNIQUE DEFERRABLE INITIALLY DEFERRED
);

CREATE TABLE Utente (
    codice_identificativo TEXT PRIMARY KEY NOT NULL CONSTRAINT g1_utente  CHECK (codice_identificativo <> ''),
    nome_utente TEXT NOT NULL UNIQUE,
    hash_password TEXT CONSTRAINT a2_hash_argon2id CHECK(hash_password LIKE '$argon2id$%'),
    ruolo TEXT NOT NULL CONSTRAINT a3_ruolo CHECK(ruolo IN ('SUPERVISORE', 'PRODUZIONE', 'MODELLO')),

    -- Solo il modello non ha una password: nessuno può accedere come modello
    CONSTRAINT a2_password_modello
    CHECK ((hash_password IS NULL) = (ruolo = 'MODELLO'))
);

CREATE TABLE Log_Sistema (
    codice_identificativo TEXT PRIMARY KEY NOT NULL CONSTRAINT g1_log_sistema  CHECK (codice_identificativo <> ''),
    utente TEXT NOT NULL REFERENCES Utente,
    causa TEXT NOT NULL,
    descrizione TEXT NOT NULL,
    visualizzazione BOOLEAN NOT NULL,
    accettazione BOOLEAN NOT NULL,
    data_modifica TIMESTAMPTZ NOT NULL,
    data_accettazione TIMESTAMPTZ

    CONSTRAINT l5_causa 
    CHECK(causa IN ('richiesta_materiale', 'problema_produzione', 'riordino', 'riassortimento', 'cambio_data_limite', 'cambio_scenario', 'modifica_manuale')),
    -- Se accettata, allora vista
    CONSTRAINT l1_accettata_vista
    CHECK (NOT accettazione OR visualizzazione),
    -- Se c'è la data della decisione, allora vista
    CONSTRAINT l8_decisa_vista
    CHECK (data_accettazione IS NULL OR visualizzazione),
    -- Se accettata, allora c'è la data della decisione
    CONSTRAINT l8_accettata_con_data
    CHECK (NOT accettazione OR data_accettazione IS NOT NULL),
    -- Se la modifica è manuale, allora nasce vista e accettata
    CONSTRAINT l9_modifica_manuale
    CHECK (causa NOT IN ('cambio_scenario', 'modifica_manuale') OR (visualizzazione AND accettazione))
);

CREATE TABLE Log_Modifica_Database (
    codice_identificativo TEXT PRIMARY KEY NOT NULL CONSTRAINT g1_log_modifica_database  CHECK (codice_identificativo <> ''),
    record TEXT  NOT NULL,
    tabella TEXT NOT NULL,
    colonna TEXT NOT NULL,
    valore_vecchio TEXT,
    valore_nuovo TEXT,
    codice_id_log TEXT REFERENCES Log_Sistema NOT NULL
);

CREATE TABLE Scenario_produttivo (
    codice_identificativo TEXT PRIMARY KEY CONSTRAINT g1_scenario_produttivo CHECK (codice_identificativo <> ''),
    produzione_lotto_minimo_minuti INTEGER NOT NULL CONSTRAINT g4_scenario_lotto_minimo CHECK (produzione_lotto_minimo_minuti >= 0),
    orizzonte_congelato_minuti INTEGER NOT NULL CONSTRAINT g4_scenario_orizzonte CHECK (orizzonte_congelato_minuti >= 0),
    durata_turno_minuti INTEGER NOT NULL CONSTRAINT g4_scenario_durata_turno CHECK (durata_turno_minuti >= 1), -- S6: trigger
    soglia_riempimento_programma_minuti INTEGER NOT NULL CONSTRAINT g4_scenario_soglia CHECK (soglia_riempimento_programma_minuti >= 0),
    ora_inizio_primo_turno TIME NOT NULL,
    data_creazione TIMESTAMPTZ NOT NULL DEFAULT now(),
    nome_condizione TEXT NOT NULL,
    attivata BOOLEAN NOT NULL DEFAULT TRUE, -- S1: indice unico parziale e trigger
    giorni_copertura_obiettivo INTEGER NOT NULL CONSTRAINT g4_scenario_giorni_copertura CHECK (giorni_copertura_obiettivo >= 0),

    CONSTRAINT s8_scenario_soglia
    CHECK (soglia_riempimento_programma_minuti > orizzonte_congelato_minuti)
);

CREATE TABLE Giorno_lavorativo (
    codice_identificativo TEXT PRIMARY KEY NOT NULL CONSTRAINT g1_giorno_lavorativo  CHECK (codice_identificativo <> ''),
    giorno_settimana TEXT NOT NULL,
    numero_turni INTEGER NOT NULL CONSTRAINT g4_numero_turni CHECK (numero_turni >= 0),
    codice_scenario_produttivo TEXT NOT NULL REFERENCES Scenario_produttivo

    CONSTRAINT s5_giorno_settimana
    CHECK (giorno_settimana IN('Lunedì', 'Martedì', 'Mercoledì', 'Giovedì', 'Venerdì', 'Sabato', 'Domenica')),
    UNIQUE (codice_scenario_produttivo, giorno_settimana)
);

CREATE TABLE Giorno_festivo (
    codice_identificativo TEXT PRIMARY KEY NOT NULL CONSTRAINT g1_giorno_festivo CHECK (codice_identificativo <> ''),
    data_festivo DATE NOT NULL,
    numero_turni INTEGER NOT NULL CONSTRAINT g4_numero_turni CHECK (numero_turni >= 0),
    codice_scenario_produttivo TEXT  NOT NULL REFERENCES Scenario_produttivo,
    UNIQUE (codice_scenario_produttivo, data_festivo)
);

CREATE UNIQUE INDEX o3_ordine
    ON Ordine (codice_articolo)
    WHERE richiedente = 'ROTAZIONE';

CREATE UNIQUE INDEX l4_log_sistema
    ON Log_Sistema (utente)
    WHERE data_accettazione IS NULL;

CREATE UNIQUE INDEX s1_scenario_produttivo
    ON Scenario_produttivo (attivata)
    WHERE attivata;

-- ============================================================
-- Trigger
-- ============================================================

-- S1: attivare uno scenario spegne quello in vigore.
CREATE FUNCTION spegni_altri_scenari() RETURNS trigger AS $$
BEGIN
    UPDATE Scenario_produttivo
    SET attivata = FALSE
    WHERE attivata AND codice_identificativo <> NEW.codice_identificativo;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER s1_spegni_altri_scenari
    BEFORE INSERT OR UPDATE ON Scenario_produttivo
    FOR EACH ROW WHEN (NEW.attivata)
    EXECUTE FUNCTION spegni_altri_scenari();


-- O5: ogni ordine ha la sua riga di programma.
CREATE FUNCTION controlla_ordine_a_programma() RETURNS trigger AS $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM Ordine o
        WHERE NOT EXISTS (
            SELECT 1
            FROM Programma_Produzione p
            WHERE p.codice_ordine = o.codice_identificativo
        )
    ) THEN
        RAISE EXCEPTION 'o5: un ordine non ha la sua riga di programma';
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE CONSTRAINT TRIGGER o5_ordine
    AFTER INSERT ON Ordine
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION controlla_ordine_a_programma();

CREATE CONSTRAINT TRIGGER o5_programma_produzione
    AFTER UPDATE OR DELETE ON Programma_Produzione
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION controlla_ordine_a_programma();


-- O6: la quantità da produrre non è minore di quella richiesta.
CREATE FUNCTION controlla_quantita_da_produrre() RETURNS trigger AS $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM Programma_Produzione p
        JOIN Ordine o ON o.codice_identificativo = p.codice_ordine
        WHERE p.mq_da_produrre < o.mq_richiesti
    ) THEN
        RAISE EXCEPTION 'o6: mq_da_produrre minore di mq_richiesti';
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE CONSTRAINT TRIGGER o6_programma_produzione
    AFTER INSERT OR UPDATE ON Programma_Produzione
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION controlla_quantita_da_produrre();

CREATE CONSTRAINT TRIGGER o6_ordine
    AFTER UPDATE ON Ordine
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION controlla_quantita_da_produrre();


-- S6: i turni di un giorno non superano le 24 ore (1440 minuti).
CREATE FUNCTION controlla_minuti_al_giorno() RETURNS trigger AS $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM (
            SELECT codice_scenario_produttivo, numero_turni FROM Giorno_lavorativo
            UNION ALL
            SELECT codice_scenario_produttivo, numero_turni FROM Giorno_festivo
        ) g
        JOIN Scenario_produttivo s ON s.codice_identificativo = g.codice_scenario_produttivo
        WHERE g.numero_turni * s.durata_turno_minuti > 1440
    ) THEN
        RAISE EXCEPTION 's6: i turni di un giorno superano le 24 ore';
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE CONSTRAINT TRIGGER s6_giorno_lavorativo
    AFTER INSERT OR UPDATE ON Giorno_lavorativo
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION controlla_minuti_al_giorno();

CREATE CONSTRAINT TRIGGER s6_giorno_festivo
    AFTER INSERT OR UPDATE ON Giorno_festivo
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION controlla_minuti_al_giorno();

CREATE CONSTRAINT TRIGGER s6_scenario_produttivo
    AFTER UPDATE ON Scenario_produttivo
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION controlla_minuti_al_giorno();


-- L6: tabella e colonna sono nomi dello schema, in minuscolo.
CREATE FUNCTION controlla_tabella_e_colonna() RETURNS trigger AS $$
BEGIN
    IF NEW.tabella IN ('utente', 'log_sistema', 'log_modifica_database') THEN
        RAISE EXCEPTION 'l6: la tabella % non si modifica dal log', NEW.tabella;
    END IF;
    IF NOT EXISTS (
        SELECT 1
        FROM information_schema.columns
        WHERE table_schema = 'public'
          AND table_name = NEW.tabella
          AND column_name = NEW.colonna
    ) THEN
        RAISE EXCEPTION 'l6: la colonna %.% non esiste', NEW.tabella, NEW.colonna;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER l6_log_modifica_database
    BEFORE INSERT OR UPDATE ON Log_Modifica_Database
    FOR EACH ROW EXECUTE FUNCTION controlla_tabella_e_colonna();