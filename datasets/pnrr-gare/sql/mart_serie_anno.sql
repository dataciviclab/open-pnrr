-- Mart: gare PNRR per anno di pubblicazione del CIG (serie)
--
-- Grano: anno. Una gara = CIG valido distinto: le righe CUP ripetute sullo
-- stesso CIG vengono deduplicate (importi MAX per CIG, data di pubblicazione
-- coerente tra righe). Solo gare con `data_pubblicazione_cig` valorizzata:
-- le 52 gare senza data restano in `mart_sintesi`, ma non in una serie.
-- Anni pre-2018 molto radi; la pagina DE filtra dal 2018.
-- `n_cup` = CUP distinti nelle righe con CIG valido di quell'anno (non
-- additivo tra anni: un CUP può avere gare in anni diversi).
WITH gare AS (
    SELECT
        EXTRACT(YEAR FROM data_pubblicazione_cig)::INTEGER AS anno,
        cig,
        MAX(importo_complessivo_gara) AS importo_complessivo_gara,
        MAX(importo_aggiudicazione) AS importo_aggiudicazione
    FROM clean_input
    WHERE cig_stato = 'valido'
      AND data_pubblicazione_cig IS NOT NULL
    GROUP BY 1, 2
),
cup_anno AS (
    SELECT
        EXTRACT(YEAR FROM data_pubblicazione_cig)::INTEGER AS anno,
        COUNT(DISTINCT cup) AS n_cup
    FROM clean_input
    WHERE cig_stato = 'valido'
      AND data_pubblicazione_cig IS NOT NULL
    GROUP BY 1
)
SELECT
    g.anno,
    COUNT(*) AS n_gare,
    ANY_VALUE(c.n_cup) AS n_cup,
    ROUND(COALESCE(SUM(g.importo_complessivo_gara), 0)) AS tot_importo_complessivo,
    ROUND(COALESCE(SUM(g.importo_aggiudicazione), 0)) AS tot_importo_aggiudicazione,
    ROUND(
        COALESCE(SUM(g.importo_aggiudicazione), 0)
        / NULLIF(SUM(g.importo_complessivo_gara), 0) * 100,
        2
    ) AS pct_aggiudicazione
FROM gare g
LEFT JOIN cup_anno c USING (anno)
GROUP BY g.anno
ORDER BY g.anno
