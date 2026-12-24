-- PW 26: verifica dei vincoli. Si esegue su una base dati con i dati dimostrativi e non lascia modifiche.
-- Ogni prova dichiara l'esito atteso: il nome del vincolo che deve rifiutare, oppure 'accettato'.
-- Non va nella cartella database/, altrimenti PostgreSQL la eseguirebbe al primo avvio.

CREATE FUNCTION pg_temp.prova(regola TEXT, descrizione TEXT, atteso TEXT, istruzione TEXT)
RETURNS TABLE (r TEXT, d TEXT, ottenuto TEXT, esito TEXT) AS $$
DECLARE
    vincolo TEXT;
    risultato TEXT;
BEGIN
    BEGIN
        EXECUTE istruzione;
        SET CONSTRAINTS ALL IMMEDIATE;             -- fa scattare subito i controlli di fine transazione
        RAISE EXCEPTION USING ERRCODE = 'PW001';   -- accettato: annulla la prova
    EXCEPTION
        WHEN SQLSTATE 'PW001' THEN
            risultato := 'accettato';
        WHEN OTHERS THEN
            GET STACKED DIAGNOSTICS vincolo = CONSTRAINT_NAME;
            risultato := COALESCE(NULLIF(vincolo, ''), SQLERRM);
    END;
    RETURN QUERY SELECT regola, descrizione, risultato,
        CASE WHEN risultato LIKE atteso || '%' THEN 'ok' ELSE 'PROBLEMA' END;
END;
$$ LANGUAGE plpgsql;

CREATE TEMP TABLE esiti (n SERIAL, regola TEXT, descrizione TEXT, ottenuto TEXT, esito TEXT);

INSERT INTO esiti (regola, descrizione, ottenuto, esito)
SELECT p.* FROM (VALUES
  ('G1', 'Codice vuoto', 'g1_terra', $q$INSERT INTO Terra VALUES ('', 'grigia')$q$),
  ('G3', 'Data impossibile', 'date/time field value', $q$UPDATE Ordine SET data_limite = '2026-13-45'$q$),
  ('G4', 'Giacenza negativa', 'g4_giacenza_mq', $q$UPDATE Magazzino SET giacenza_mq = -1$q$),
  ('G4', 'Zero pezzi al minuto', 'g4_pezzi_min', $q$UPDATE Formato SET pezzi_min = 0$q$),
  ('T1', 'Tipo di cambio inventato', 't1_tipo', $q$INSERT INTO Tempi_Standard VALUES ('PRESSA', 'terra', 'boh', 5)$q$),
  ('T2', 'Attributo che non è una colonna di confronto', 't2_attributo', $q$INSERT INTO Tempi_Standard VALUES ('PRESSA', 'spessore', 'cambio', 5)$q$),
  ('T3', 'Disattivazione da 30 minuti', 't3_tipo', $q$UPDATE Tempi_Standard SET minuti = 30 WHERE tipo = 'disattiva'$q$),
  ('O1', 'Richiedente GUASTO', 'o1_richiedente', $q$INSERT INTO Ordine VALUES ('X', 100, CURRENT_DATE, NULL, 'ART-001', 'GUASTO')$q$),
  ('O2', 'LOTTO senza data limite', 'o2_data_limite', $q$UPDATE Ordine SET data_limite = NULL WHERE codice_identificativo = 'ORD-001'$q$),
  ('O2', 'ROTAZIONE con data limite', 'o2_data_limite', $q$UPDATE Ordine SET data_limite = CURRENT_DATE WHERE codice_identificativo = 'ORD-010'$q$),
  ('O3', 'Seconda ROTAZIONE dello stesso articolo', 'o3_ordine', $q$INSERT INTO Ordine VALUES ('X', 720, NULL, NULL, 'ART-004', 'ROTAZIONE')$q$),
  ('O4', 'Stesso ordine due volte a programma', 'programma_produzione_codice_ordine_key', $q$INSERT INTO Programma_Produzione VALUES ('X', 5000, 'ORD-001', 99)$q$),
  ('O5', 'Ordine senza riga di programma', 'o5:', $q$INSERT INTO Ordine VALUES ('X', 100, CURRENT_DATE, NULL, 'ART-001', 'LOTTO')$q$),
  ('O5', 'Riga di programma tolta senza togliere l''ordine', 'o5:', $q$DELETE FROM Programma_Produzione WHERE codice_ordine = 'ORD-001'$q$),
  ('O6', 'Da produrre meno del richiesto', 'o6:', $q$UPDATE Programma_Produzione SET mq_da_produrre = 100 WHERE codice_ordine = 'ORD-001'$q$),
  ('O6', 'Richiesto più del programmato', 'o6:', $q$UPDATE Ordine SET mq_richiesti = 9000 WHERE codice_identificativo = 'ORD-001'$q$),
  ('O7', 'Due ordini nella stessa posizione', 'o7_posizione_programma', $q$UPDATE Programma_Produzione SET posizione_programma = 1 WHERE codice_ordine = 'ORD-002'$q$),
  ('O7', 'Scambio di due posizioni', 'accettato', $q$UPDATE Programma_Produzione SET posizione_programma = 3 - posizione_programma WHERE posizione_programma IN (1, 2)$q$),
  ('O8', 'FERMO su un articolo vero', 'o8_ordine_fermo', $q$INSERT INTO Ordine VALUES ('X', 120, NULL, NULL, 'ART-001', 'FERMO')$q$),
  ('O8', 'LOTTO dell''articolo 000', 'o8_ordine_fermo', $q$INSERT INTO Ordine VALUES ('X', 120, CURRENT_DATE, NULL, '000', 'LOTTO')$q$),
  ('O8', 'Guasto in testa al programma', 'accettato', $q$
      INSERT INTO Ordine VALUES ('X', 120, NULL, NULL, '000', 'FERMO');
      UPDATE Programma_Produzione SET posizione_programma = posizione_programma + 1;
      INSERT INTO Programma_Produzione VALUES ('X', 120, 'X', 1)$q$),
  ('L1', 'Accettata senza essere vista', 'l1_accettata_vista', $q$INSERT INTO Log_Sistema VALUES ('X', 'UTE-003', 'riordino', '', FALSE, TRUE, now(), NULL)$q$),
  ('L4', 'Due proposte in attesa del modello', 'l4_log_sistema', $q$INSERT INTO Log_Sistema VALUES ('X', 'UTE-003', 'riordino', '', FALSE, FALSE, now(), NULL), ('Y', 'UTE-003', 'riordino', '', FALSE, FALSE, now(), NULL)$q$),
  ('L5', 'Causa inventata', 'l5_causa', $q$INSERT INTO Log_Sistema VALUES ('X', 'UTE-003', 'boh', '', FALSE, FALSE, now(), NULL)$q$),
  ('L5', 'Utente inesistente', 'log_sistema_utente_fkey', $q$INSERT INTO Log_Sistema VALUES ('X', 'UTE-999', 'riordino', '', FALSE, FALSE, now(), NULL)$q$),
  ('L6', 'Colonna inventata', 'l6:', $q$
      INSERT INTO Log_Sistema VALUES ('X', 'UTE-003', 'riordino', '', FALSE, FALSE, now(), NULL);
      INSERT INTO Log_Modifica_Database VALUES ('X', 'ORD-001', 'ordine', 'quantita', '1', '2', 'X')$q$),
  ('L6', 'Proposta che cambia il ruolo di un utente', 'l6:', $q$
      INSERT INTO Log_Sistema VALUES ('X', 'UTE-003', 'riordino', '', FALSE, FALSE, now(), NULL);
      INSERT INTO Log_Modifica_Database VALUES ('X', 'UTE-002', 'utente', 'ruolo', 'PRODUZIONE', 'SUPERVISORE', 'X')$q$),
  ('L6', 'Proposta valida', 'accettato', $q$
      INSERT INTO Log_Sistema VALUES ('X', 'UTE-003', 'riordino', '', FALSE, FALSE, now(), NULL);
      INSERT INTO Log_Modifica_Database VALUES ('X', 'PRG-001', 'programma_produzione', 'posizione_programma', '1', '2', 'X')$q$),
  ('L8', 'Decisa senza essere vista', 'l8_decisa_vista', $q$INSERT INTO Log_Sistema VALUES ('X', 'UTE-003', 'riordino', '', FALSE, FALSE, now(), now())$q$),
  ('L8', 'Accettata senza data', 'l8_accettata_con_data', $q$INSERT INTO Log_Sistema VALUES ('X', 'UTE-003', 'riordino', '', TRUE, TRUE, now(), NULL)$q$),
  ('L9', 'Modifica manuale non accettata', 'l9_modifica_manuale', $q$INSERT INTO Log_Sistema VALUES ('X', 'UTE-001', 'modifica_manuale', '', TRUE, FALSE, now(), now())$q$),
  ('S1', 'Attivare uno scenario spegne l''altro', 'accettato', $q$
      UPDATE Scenario_produttivo SET attivata = TRUE WHERE codice_identificativo = 'SCE-002';
      DO $d$ BEGIN
          IF (SELECT string_agg(codice_identificativo, ',') FROM Scenario_produttivo WHERE attivata) <> 'SCE-002'
          THEN RAISE EXCEPTION 'scenari attivi sbagliati'; END IF;
      END $d$$q$),
  ('S3', 'Due lunedì nello stesso scenario', 'giorno_lavorativo_codice_scenario', $q$INSERT INTO Giorno_lavorativo VALUES ('X', 'Lunedì', 3, 'SCE-001')$q$),
  ('S4', 'Stessa data festiva due volte', 'giorno_festivo_codice_scenario', $q$INSERT INTO Giorno_festivo VALUES ('X', '2026-12-25', 0, 'SCE-001')$q$),
  ('S5', 'Giorno scritto male', 's5_giorno_settimana', $q$INSERT INTO Giorno_lavorativo VALUES ('X', 'domenica', 1, 'SCE-001')$q$),
  ('S6', 'Quattro turni da 8 ore in un giorno', 's6:', $q$UPDATE Giorno_lavorativo SET numero_turni = 4 WHERE codice_identificativo = 'GLA-001'$q$),
  ('S8', 'Soglia sotto l''orizzonte congelato', 's8_scenario_soglia', $q$UPDATE Scenario_produttivo SET soglia_riempimento_programma_minuti = 100 WHERE codice_identificativo = 'SCE-001'$q$),
  ('A1', 'Nome utente già usato', 'utente_nome_utente_key', $q$INSERT INTO Utente VALUES ('X', 'anna', '$argon2id$x', 'PRODUZIONE')$q$),
  ('A2', 'Password in chiaro', 'a2_hash_argon2id', $q$UPDATE Utente SET hash_password = 'ceramica123' WHERE nome_utente = 'anna'$q$),
  ('A2', 'Password al modello', 'a2_password_modello', $q$UPDATE Utente SET hash_password = '$argon2id$x' WHERE nome_utente = 'modello'$q$),
  ('A3', 'Ruolo inventato', 'a3_ruolo', $q$UPDATE Utente SET ruolo = 'PIPPO' WHERE nome_utente = 'bruno'$q$)
) AS casi (regola, descrizione, atteso, istruzione)
CROSS JOIN LATERAL pg_temp.prova(regola, descrizione, atteso, istruzione) AS p;

SELECT regola, descrizione, ottenuto, esito FROM esiti ORDER BY n;
SELECT count(*) FILTER (WHERE esito = 'ok') AS ok, count(*) FILTER (WHERE esito <> 'ok') AS problemi FROM esiti;
