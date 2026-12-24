-- PW 26: dati dimostrativi (articoli, magazzino, ordini). Tutti i dati sono inventati.
-- Le date limite partono dal giorno in cui si crea la base dati, così il programma non nasce già in ritardo.

BEGIN;

INSERT INTO Formato (codice_identificativo, lunghezza_mm, larghezza_mm, pezzi_min) VALUES
    ('FOR-001', 500, 200, 20),  -- 20x50 cm: 2 m2 al minuto
    ('FOR-002', 500, 500, 20);  -- 50x50 cm: 5 m2 al minuto

INSERT INTO Terra (codice_identificativo, colore) VALUES
    ('TER-001', 'chiara'),
    ('TER-002', 'rossa');

INSERT INTO Smalto (codice_identificativo, nome_smalto) VALUES
    ('SMA-001', 'Engobbio neutro'),
    ('SMA-002', 'Engobbio bianco'),
    ('SMA-003', 'Lucido'),
    ('SMA-004', 'Matt');

INSERT INTO Applicazione (codice_identificativo, nome_applicazione) VALUES
    ('APP-001', 'Airless'),
    ('APP-002', 'Campana');

INSERT INTO Digitale (codice_identificativo, nome_grafica, impostazioni_grafiche) VALUES
    ('DIG-001', 'Travertino Giallo', '{}'),
    ('DIG-002', 'Travertino Rosso',  '{}'),
    ('DIG-003', 'Marmo Bianco',      '{}'),
    ('DIG-004', 'Marmo Blu',         '{}');

INSERT INTO Tampone (codice_identificativo, nome, formato) VALUES
    ('TAM-001', 'Travertino 20x50', 'FOR-001'),
    ('TAM-002', 'Liscio 20x50',     'FOR-001'),
    ('TAM-003', 'Ardesia 50x50',    'FOR-002');

INSERT INTO Pressa_Scheda (codice_identificativo, spessore, impostazioni_pressa, tampone, terra) VALUES
    ('PRE-001', 9,   '{}', 'TAM-001', 'TER-001'),
    ('PRE-002', 9,   '{}', 'TAM-001', 'TER-002'),
    ('PRE-003', 9,   '{}', 'TAM-002', 'TER-001'),
    ('PRE-004', 9.5, '{}', 'TAM-003', 'TER-002');

INSERT INTO Smalteria_Scheda (
    codice_identificativo, impostazioni_engobbio, impostazioni_smalto,
    tipo_engobbio, tipo_smalto, applicazione_engobbio, applicazione_smalto, scheda_digitale
) VALUES
    ('SME-001', '{}', '{}', 'SMA-001', 'SMA-003', 'APP-001', 'APP-002', 'DIG-001'),
    ('SME-002', '{}', '{}', 'SMA-001', 'SMA-003', 'APP-001', 'APP-002', 'DIG-002'),
    ('SME-003', '{}', '{}', 'SMA-002', 'SMA-003', 'APP-001', 'APP-002', 'DIG-003'),
    ('SME-004', '{}', '{}', 'SMA-002', 'SMA-004', 'APP-001', 'APP-002', 'DIG-004'),
    ('SME-005', '{}', '{}', 'SMA-001', 'SMA-004', 'APP-001', 'APP-001', NULL);

INSERT INTO Articolo (codice_identificativo, nome_serie, nome_colore, scheda_pressa, scheda_smalteria) VALUES
    ('ART-001', 'Travertino', 'Giallo', 'PRE-001', 'SME-001'),
    ('ART-002', 'Travertino', 'Rosso',  'PRE-002', 'SME-002'),
    ('ART-003', 'Marmo',      'Bianco', 'PRE-003', 'SME-003'),
    ('ART-004', 'Marmo',      'Blu',    'PRE-003', 'SME-004'),
    ('ART-005', 'Ardesia',    'Nera',   'PRE-004', 'SME-005');

INSERT INTO Magazzino (codice_articolo, giacenza_mq, giacenza_minima_mq, richiesta_annua_mq) VALUES
    ('ART-001', 1000, 1000, 36500),
    ('ART-002', 1300, 1000, 18250),
    ('ART-003', 1100, 1000, 73000),
    ('ART-004',  200, 1000, 18250),
    ('ART-005', 2000, 1500, 54750);

INSERT INTO Ordine (codice_identificativo, mq_richiesti, data_limite, non_prima_di, codice_articolo, richiedente) VALUES
    ('ORD-001', 1440, CURRENT_DATE +  9, NULL, 'ART-002', 'LOTTO'),
    ('ORD-002', 1000, CURRENT_DATE + 14, NULL, 'ART-001', 'LOTTO'),
    ('ORD-003', 2000, CURRENT_DATE + 11, NULL, 'ART-003', 'LOTTO'),
    ('ORD-004', 1500, CURRENT_DATE + 18, NULL, 'ART-004', 'LOTTO'),
    ('ORD-005', 3000, CURRENT_DATE + 15, NULL, 'ART-005', 'LOTTO'),
    ('ORD-006',  900, CURRENT_DATE + 22, NULL, 'ART-002', 'LOTTO'),
    ('ORD-007',  800, CURRENT_DATE + 16, NULL, 'ART-003', 'LOTTO'),
    ('ORD-008',  500, CURRENT_DATE + 20, NULL, 'ART-001', 'LOTTO'),
    ('ORD-009', 2000, CURRENT_DATE + 19, NULL, 'ART-005', 'LOTTO'),
    ('ORD-010', 2400, NULL,              NULL, 'ART-004', 'ROTAZIONE');

-- ORD-008: 500 m2 richiesti, 720 da produrre per il lotto minimo
INSERT INTO Programma_Produzione (codice_identificativo, mq_da_produrre, codice_ordine, posizione_programma) VALUES
    ('PRG-001', 1440, 'ORD-001',  1),
    ('PRG-002', 1000, 'ORD-002',  2),
    ('PRG-003', 2000, 'ORD-003',  3),
    ('PRG-004', 1500, 'ORD-004',  4),
    ('PRG-005', 3000, 'ORD-005',  5),
    ('PRG-006',  900, 'ORD-006',  6),
    ('PRG-007',  800, 'ORD-007',  7),
    ('PRG-008',  720, 'ORD-008',  8),
    ('PRG-009', 2000, 'ORD-009',  9),
    ('PRG-010', 2400, 'ORD-010', 10);

-- Manutenzione programmata: un turno in meno del normale
INSERT INTO Giorno_festivo (codice_identificativo, data_festivo, numero_turni, codice_scenario_produttivo) VALUES
    ('GFE-006', '2027-01-13', 2, 'SCE-001');

-- Due scenari spenti, uguali al normale tranne la soglia: attivandoli si provano gli altri rami di UC4
INSERT INTO Scenario_produttivo (
    codice_identificativo, produzione_lotto_minimo_minuti, orizzonte_congelato_minuti, durata_turno_minuti,
    soglia_riempimento_programma_minuti, ora_inizio_primo_turno, data_creazione, nome_condizione, attivata, giorni_copertura_obiettivo
) VALUES
    ('SCE-002', 360, 2880, 480, 10080, '06:00', CURRENT_DATE, 'Soglia di 21 turni', FALSE, 30),
    ('SCE-003', 360, 2880, 480, 32640, '06:00', CURRENT_DATE, 'Soglia di 68 turni', FALSE, 30);

INSERT INTO Giorno_lavorativo (codice_identificativo, giorno_settimana, numero_turni, codice_scenario_produttivo) VALUES
    ('GLA-007', 'Lunedì', 3, 'SCE-002'),
    ('GLA-008', 'Martedì', 3, 'SCE-002'),
    ('GLA-009', 'Mercoledì', 3, 'SCE-002'),
    ('GLA-010', 'Giovedì', 3, 'SCE-002'),
    ('GLA-011', 'Venerdì', 3, 'SCE-002'),
    ('GLA-012', 'Sabato', 2, 'SCE-002'),
    ('GLA-013', 'Lunedì', 3, 'SCE-003'),
    ('GLA-014', 'Martedì', 3, 'SCE-003'),
    ('GLA-015', 'Mercoledì', 3, 'SCE-003'),
    ('GLA-016', 'Giovedì', 3, 'SCE-003'),
    ('GLA-017', 'Venerdì', 3, 'SCE-003'),
    ('GLA-018', 'Sabato', 2, 'SCE-003');

COMMIT;
