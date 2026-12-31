-- Mart: sintesi nazionale gare PNRR (riga singola, per KPI)
--
-- `n_gare` = CIG validi distinti (un CIG può ripetersi su più righe CUP, es.
-- un contratto che copre più progetti: gli importi vanno deduplicati per CIG).
-- `n_cup` = CUP distinti nelle righe con CIG valido (non additivo tra mart).
-- Le righe senza CIG valido (assenza per legge o CIG in notazione scientifica
-- non recuperabile) sono escluse dalle gare e contate a parte qui e nel
-- dettaglio per motivo in `mart_assenza_cig`.
WITH gare AS (
    SELECT
        cig,
        MAX(importo_complessivo_gara) AS importo_complessivo_gara,
        MAX(importo_aggiudicazione) AS importo_aggiudicazione,
        MIN(data_pubblicazione_cig) AS data_pubblicazione_cig
    FROM clean_input
    WHERE cig_stato = 'valido'
    GROUP BY cig
),
cup_validi AS (
    SELECT COUNT(DISTINCT cup) AS n_cup
    FROM clean_input
    WHERE cig_stato = 'valido'
)
SELECT
    COUNT(*) AS n_gare,
    (SELECT n_cup FROM cup_validi) AS n_cup,
    ROUND(COALESCE(SUM(importo_complessivo_gara), 0)) AS tot_importo_complessivo,
    ROUND(COALESCE(SUM(importo_aggiudicazione), 0)) AS tot_importo_aggiudicazione,
    ROUND(
        COALESCE(SUM(importo_aggiudicazione), 0)
        / NULLIF(SUM(importo_complessivo_gara), 0) * 100,
        2
    ) AS pct_aggiudicazione,
    MIN(data_pubblicazione_cig) AS min_data_pubblicazione,
    MAX(data_pubblicazione_cig) AS max_data_pubblicazione,
    (SELECT COUNT(*) FROM clean_input) AS n_righe_clean,
    (SELECT COUNT(*) FROM clean_input WHERE cig_stato = 'valido') AS n_righe_con_cig,
    (SELECT COUNT(*) FROM clean_input WHERE cig_stato = 'assente') AS n_righe_senza_cig,
    (SELECT COUNT(*) FROM clean_input WHERE cig_stato = 'non_valido') AS n_righe_cig_non_valido,
    (SELECT COUNT(DISTINCT cig) FROM clean_input WHERE cig_stato = 'valido' AND data_aggiudicazione_definitiva IS NOT NULL) AS n_aggiudicate
FROM gare
