-- Mart: indicatori target per submisura (snapshot)
--
-- Grano: submisura. 21 submisure su 187 mescolano indicatori con unità di
-- misura diverse: qui NON si sommano né si ponderano i valori tra indicatori
-- (sarebbe una percentuale senza significato). Si danno solo conteggi e la
-- quota di indicatori il cui realizzato (somma per indicatore) è almeno il
-- programmato, calcolata prima per indicatore.
-- `pct_realizzazione_medio` è la colonna storica (media non pesata dei
-- rapporti riga per riga): resta per compatibilità ma non è affidabile per
-- confronti tra submisure; le percentuali valide stanno in
-- `mart_per_indicatore` (grano submisura × indicatore, una sola unità).
WITH indicatori AS (
    SELECT
        codice_univoco_submisura,
        codice_indicatore,
        SUM(valore_realizzato) AS valore_realizzato,
        SUM(valore_programmato) AS valore_programmato
    FROM clean_input
    GROUP BY 1, 2
),
per_submisura AS (
    SELECT
        codice_univoco_submisura,
        COUNT(*) AS n_indicatori,
        COUNT(*) FILTER (WHERE valore_programmato > 0) AS n_indicatori_valutabili,
        COUNT(*) FILTER (
            WHERE valore_programmato > 0 AND valore_realizzato >= valore_programmato
        ) AS n_indicatori_target_raggiunto
    FROM indicatori
    GROUP BY codice_univoco_submisura
),
base AS (
    SELECT
        codice_univoco_submisura,
        MAX(descrizione_submisura) AS descrizione_submisura,
        COUNT(*) AS n_righe,
        COUNT(DISTINCT cup) AS n_cup,
        ROUND(AVG(CASE WHEN valore_programmato > 0
            THEN valore_realizzato / valore_programmato * 100 END), 2) AS pct_realizzazione_medio
    FROM clean_input
    GROUP BY codice_univoco_submisura
)
SELECT
    b.codice_univoco_submisura,
    b.descrizione_submisura,
    b.n_righe,
    p.n_indicatori,
    b.n_cup,
    p.n_indicatori_valutabili,
    p.n_indicatori_target_raggiunto,
    ROUND(
        p.n_indicatori_target_raggiunto * 100.0
        / NULLIF(p.n_indicatori_valutabili, 0),
        2
    ) AS quota_indicatori_target_raggiunto_pct,
    b.pct_realizzazione_medio
FROM base b
JOIN per_submisura p USING (codice_univoco_submisura)
