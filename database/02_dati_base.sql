-- PW 26: dati di base, necessari anche con la base dati vuota (cold start)
-- Tutti i dati sono inventati.

BEGIN;

-- Utenti di prova. Password: anna = supervisore-prova, bruno = produzione-prova
INSERT INTO Utente (codice_identificativo, nome_utente, hash_password, ruolo) VALUES
    ('UTE-001', 'anna',    '$argon2id$v=19$m=65536,t=3,p=4$ptV1TmCaQJ5iu/btzIPheA$W13QRrJa1U9aO0eqTDv4UGPxKIBuJkRfWs5L4wTOoy4', 'SUPERVISORE'),
    ('UTE-002', 'bruno',   '$argon2id$v=19$m=65536,t=3,p=4$V7WW5R+/K5VJ8Rw5TZM0iQ$V9Pws7XOQwhzn8j/mp7V4QjRnkC+97WAu142EuIjnLo', 'PRODUZIONE'),
    ('UTE-003', 'modello', NULL, 'MODELLO');

INSERT INTO Reparto (codice_identificativo, descrizione) VALUES
    ('PRESSA',    'Pressa'),
    ('SMALTERIA', 'Smalteria');

INSERT INTO Tempi_Standard (tipo_reparto, attributo, tipo, minuti) VALUES
    ('PRESSA',    'tampone',               'cambio',    30),
    ('PRESSA',    'terra',                 'cambio',    15),
    ('SMALTERIA', 'tipo_engobbio',         'cambio',    60),
    ('SMALTERIA', 'tipo_smalto',           'cambio',    45),
    ('SMALTERIA', 'applicazione_engobbio', 'cambio',    90),
    ('SMALTERIA', 'applicazione_smalto',   'cambio',    75),
    ('SMALTERIA', 'scheda_digitale',       'cambio',    15),
    ('SMALTERIA', 'scheda_digitale',       'attiva',    15),
    ('SMALTERIA', 'scheda_digitale',       'disattiva',  0),
    ('PRESSA',    'formato', 'cambio', 240),
    ('SMALTERIA', 'formato', 'cambio', 60);

-- Articolo 000: il guasto bloccante. Pezzo da 1 m2, 1 pezzo al minuto: i m2 sono i minuti di fermo.
INSERT INTO Formato VALUES ('FOR-000', 1000, 1000, 1);
INSERT INTO Terra VALUES ('TER-000', 'fittizia');
INSERT INTO Smalto VALUES ('SMA-000', 'Fittizio');
INSERT INTO Applicazione VALUES ('APP-000', 'Fittizia');
INSERT INTO Tampone VALUES ('TAM-000', 'Fittizio', 'FOR-000');
INSERT INTO Pressa_Scheda VALUES ('PRE-000', 1, '{}', 'TAM-000', 'TER-000');
INSERT INTO Smalteria_Scheda VALUES ('SME-000', '{}', '{}', 'SMA-000', 'SMA-000', 'APP-000', 'APP-000', NULL);
INSERT INTO Articolo VALUES ('000', 'Fermo', 'Fermo', 'PRE-000', 'SME-000');

-- Scenario normale: 17 turni da 8 ore a settimana. La domenica manca, quindi vale zero turni.
INSERT INTO Scenario_produttivo (
    codice_identificativo, produzione_lotto_minimo_minuti, orizzonte_congelato_minuti, durata_turno_minuti,
    soglia_riempimento_programma_minuti, ora_inizio_primo_turno, data_creazione, nome_condizione, attivata, giorni_copertura_obiettivo
) VALUES
    ('SCE-001', 360, 2880, 480, 4800, '06:00', CURRENT_DATE, 'Normale', TRUE, 30);

INSERT INTO Giorno_lavorativo (codice_identificativo, giorno_settimana, numero_turni, codice_scenario_produttivo) VALUES
    ('GLA-001', 'Lunedì',    3, 'SCE-001'),
    ('GLA-002', 'Martedì',   3, 'SCE-001'),
    ('GLA-003', 'Mercoledì', 3, 'SCE-001'),
    ('GLA-004', 'Giovedì',   3, 'SCE-001'),
    ('GLA-005', 'Venerdì',   3, 'SCE-001'),
    ('GLA-006', 'Sabato',    2, 'SCE-001');

INSERT INTO Giorno_festivo (codice_identificativo, data_festivo, numero_turni, codice_scenario_produttivo) VALUES
    ('GFE-001', '2026-12-25', 0, 'SCE-001'),
    ('GFE-002', '2026-12-26', 0, 'SCE-001'),
    ('GFE-003', '2027-01-01', 0, 'SCE-001'),
    ('GFE-004', '2027-01-06', 0, 'SCE-001'),
    ('GFE-005', '2027-03-29', 0, 'SCE-001');

COMMIT;
