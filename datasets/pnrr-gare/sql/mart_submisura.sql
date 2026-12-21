-- Mart: gare PNRR per submisura (snapshot)
--
-- Grano: submisura. `n_gare` = CIG validi distinti nella submisura; gli
-- importi sono deduplicati per (submisura, CIG). Un CIG che copre più
-- submisure compare in ciascuna: le somme tra righe NON sono additive
-- (ricalcano il nazionale con i CIG multi-submisura ripetuti). Le righe senza
-- CIG valido non sono gare e stanno in `mart_assenza_cig`.
WITH gare AS (
    SELECT
        codice_univoco_submisura,
        cig,
        MAX(descrizione_submisura) AS descrizione_submisura,
        MAX(importo_complessivo_gara) AS importo_complessivo_gara,
        MAX(importo_aggiudicazione) AS importo_aggiudicazione,
        MAX(CASE WHEN data_aggiudicazione_definitiva IS NOT NULL THEN 1 ELSE 0 END) AS aggiudicata
    FROM clean_input
    WHERE cig_stato = 'valido'
    GROUP BY codice_univoco_submisura, cig
),
cup_submisura AS (
    SELECT
        codice_univoco_submisura,
        COUNT(DISTINCT cup) AS n_cup
    FROM clean_input
    WHERE cig_stato = 'valido'
    GROUP BY codice_univoco_submisura
),
submisure AS (
    SELECT
        codice_univoco_submisura,
        MAX(descrizione_submisura) AS descrizione_submisura
    FROM clean_input
    GROUP BY codice_univoco_submisura
)
SELECT
    s.codice_univoco_submisura,
    s.descrizione_submisura,
    COUNT(g.cig) AS n_gare,
    COALESCE(ANY_VALUE(c.n_cup), 0) AS n_cup,
    ROUND(COALESCE(SUM(g.importo_complessivo_gara), 0)) AS tot_importo_complessivo,
    ROUND(COALESCE(SUM(g.importo_aggiudicazione), 0)) AS tot_importo_aggiudicazione,
    ROUND(COALESCE(AVG(g.importo_aggiudicazione), 0)) AS media_importo_aggiudicazione,
    COALESCE(SUM(g.aggiudicata), 0) AS n_aggiudicate
FROM submisure s
LEFT JOIN gare g USING (codice_univoco_submisura)
LEFT JOIN cup_submisura c USING (codice_univoco_submisura)
GROUP BY s.codice_univoco_submisura, s.descrizione_submisura
