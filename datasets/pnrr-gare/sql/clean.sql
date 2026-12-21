WITH parsed AS (
    SELECT
        normalize_string("Codice Univoco Submisura") AS codice_univoco_submisura,
        normalize_string("Descrizione Submisura") AS descrizione_submisura,
        normalize_string("Descrizione Procedura di Aggiudicazione") AS descrizione_procedura_aggiudicazione,
        normalize_string("CUP") AS cup,
        normalize_string("Codice Locale Progetto") AS codice_locale_progetto,
        normalize_string("CIG") AS raw_cig,
        normalize_string("CIG Accordo Quadro") AS cig_accordo_quadro,
        normalize_string("Codice Procedura Utente") AS codice_procedura_utente,
        normalize_string("Modalità di Realizzazione") AS modalita_realizzazione,
        normalize_string("Codice Interno PDA") AS codice_interno_pda,
        normalize_string("Oggetto Principale del Contratto") AS oggetto_principale_contratto,
        normalize_string("Oggetto Gara") AS oggetto_gara,
        normalize_string("Importo Complessivo Gara") AS raw_importo_complessivo,
        normalize_string("Importo Aggiudicazione") AS raw_importo_aggiudicazione,
        TRY_STRPTIME(normalize_string("Data Pubblicazione del CIG"), '%d/%m/%Y') AS raw_pub_date,
        normalize_string("Codice Motivo Assenza CIG") AS codice_motivo_assenza_cig,
        normalize_string("Descrizione Motivo Assenza CIG") AS descrizione_motivo_assenza_cig,
        TRY_STRPTIME(normalize_string("Data Aggiudicazione Definitiva"), '%d/%m/%Y') AS raw_agg_date,
        TRY_STRPTIME(normalize_string("Data di Estrazione"), '%d/%m/%Y') AS raw_estrazione_date,
        CAST({year} AS INTEGER) AS anno_estrazione
    FROM raw_input
    -- La fonte aggiornata (dic 2026) termina con una riga malformata senza CUP.
    WHERE normalize_string("CUP") IS NOT NULL
)
SELECT
    codice_univoco_submisura,
    descrizione_submisura,
    descrizione_procedura_aggiudicazione,
    cup,
    codice_locale_progetto,
    -- La fonte di dic 2026 contiene CIG in notazione scientifica (3.727 righe,
    -- es. '9,17E+12'): sono corrotti, non recuperabili e fanno collidere CIG
    -- diversi. Il valore non entra in `cig` (NULL) ma resta tracciato in
    -- `cig_stato` per distinguerlo dall'assenza CIG per legge.
    CASE
        WHEN raw_cig IS NOT NULL AND REGEXP_MATCHES(raw_cig, '^[0-9A-Za-z]{8,10}$')
            THEN raw_cig
    END AS cig,
    CASE
        WHEN raw_cig IS NULL THEN 'assente'
        WHEN REGEXP_MATCHES(raw_cig, '^[0-9A-Za-z]{8,10}$') THEN 'valido'
        ELSE 'non_valido'
    END AS cig_stato,
    cig_accordo_quadro,
    codice_procedura_utente,
    modalita_realizzazione,
    codice_interno_pda,
    oggetto_principale_contratto,
    oggetto_gara,
    -- La fonte dic 2026 mescola tre formati: interi, decimali con virgola
    -- (499,42; anche con punti migliaia) e 478 righe con decimale a punto
    -- (3250000000.00). normalize_italian_number() da solo moltiplicava il
    -- punto decimale per 100: qui il punto è decimale solo se ci sono 1-2
    -- cifre dopo e nessuna virgola; altrimenti è formato italiano.
    CASE
        WHEN raw_importo_complessivo IS NULL THEN NULL
        WHEN raw_importo_complessivo LIKE '%,%' THEN normalize_italian_number(raw_importo_complessivo)
        WHEN REGEXP_MATCHES(raw_importo_complessivo, '^[0-9]+\.[0-9]{1,2}$')
            THEN TRY_CAST(raw_importo_complessivo AS DOUBLE)
        ELSE normalize_italian_number(raw_importo_complessivo)
    END AS importo_complessivo_gara,
    CASE
        WHEN raw_importo_aggiudicazione IS NULL THEN NULL
        WHEN raw_importo_aggiudicazione LIKE '%,%' THEN normalize_italian_number(raw_importo_aggiudicazione)
        WHEN REGEXP_MATCHES(raw_importo_aggiudicazione, '^[0-9]+\.[0-9]{1,2}$')
            THEN TRY_CAST(raw_importo_aggiudicazione AS DOUBLE)
        ELSE normalize_italian_number(raw_importo_aggiudicazione)
    END AS importo_aggiudicazione,
    -- Refusi di anno nella fonte (es. 0202, 0024, 1969-12-31): fuori dal
    -- periodo PNRR → NULL, così min/max e serie non vengono inquinati.
    CASE WHEN EXTRACT(YEAR FROM raw_pub_date) BETWEEN 1990 AND 2100
        THEN raw_pub_date END AS data_pubblicazione_cig,
    codice_motivo_assenza_cig,
    descrizione_motivo_assenza_cig,
    CASE WHEN EXTRACT(YEAR FROM raw_agg_date) BETWEEN 1990 AND 2100
        THEN raw_agg_date END AS data_aggiudicazione_definitiva,
    CASE WHEN EXTRACT(YEAR FROM raw_estrazione_date) BETWEEN 1990 AND 2100
        THEN raw_estrazione_date END AS data_estrazione,
    anno_estrazione
FROM parsed
