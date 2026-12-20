SELECT
    normalize_string("Codice Univoco Submisura") AS codice_univoco_submisura,
    normalize_string("Descrizione Submisura") AS descrizione_submisura,
    normalize_string("Descrizione Procedura di Aggiudicazione") AS descrizione_procedura_aggiudicazione,
    normalize_string("CUP") AS cup,
    normalize_string("Codice Locale Progetto") AS codice_locale_progetto,
    normalize_string("CIG") AS cig,
    normalize_string("CIG Accordo Quadro") AS cig_accordo_quadro,
    normalize_string("Codice Procedura Utente") AS codice_procedura_utente,
    normalize_string("Modalità di Realizzazione") AS modalita_realizzazione,
    normalize_string("Codice Interno PDA") AS codice_interno_pda,
    normalize_string("Oggetto Principale del Contratto") AS oggetto_principale_contratto,
    normalize_string("Oggetto Gara") AS oggetto_gara,
    TRY_STRPTIME(normalize_string("Data Pubblicazione del CIG"), '%d/%m/%Y') AS data_pubblicazione_cig,
    normalize_string("Codice Motivo Assenza CIG") AS codice_motivo_assenza_cig,
    normalize_string("Descrizione Motivo Assenza CIG") AS descrizione_motivo_assenza_cig,
    normalize_italian_number("Importo Complessivo Gara") AS importo_complessivo_gara,
    normalize_italian_number("Importo Aggiudicazione") AS importo_aggiudicazione,
    TRY_STRPTIME(normalize_string("Data Aggiudicazione Definitiva"), '%d/%m/%Y') AS data_aggiudicazione_definitiva,
    TRY_STRPTIME(normalize_string("Data di Estrazione"), '%d/%m/%Y') AS data_estrazione,
    CAST({year} AS INTEGER) AS anno_estrazione
FROM raw_input
-- La fonte aggiornata (dic 2026) termina con una riga malformata senza CUP.
WHERE normalize_string("CUP") IS NOT NULL
