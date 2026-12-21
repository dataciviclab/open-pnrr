-- Mart: gare PNRR per procedura di aggiudicazione (snapshot)
--
-- Grano: procedura. `n_gare` = CIG validi distinti nella procedura; importi
-- deduplicati per (procedura, CIG). Un CIG con più procedure nella fonte
-- (1 caso) compare in entrambe: non additivo tra righe per quel caso. Le
-- righe senza CIG valido non sono gare e stanno in `mart_assenza_cig`.
WITH gare AS (
    SELECT
        COALESCE(NULLIF(descrizione_procedura_aggiudicazione, ''), 'NON DICHIARATA') AS procedura,
        cig,
        MAX(importo_aggiudicazione) AS importo_aggiudicazione,
        MAX(CASE WHEN data_aggiudicazione_definitiva IS NOT NULL THEN 1 ELSE 0 END) AS aggiudicata
    FROM clean_input
    WHERE cig_stato = 'valido'
    GROUP BY 1, 2
),
procedure AS (
    SELECT DISTINCT
        COALESCE(NULLIF(descrizione_procedura_aggiudicazione, ''), 'NON DICHIARATA') AS procedura
    FROM clean_input
)
SELECT
    p.procedura AS descrizione_procedura_aggiudicazione,
    COUNT(g.cig) AS n_gare,
    ROUND(COALESCE(SUM(g.importo_aggiudicazione), 0)) AS tot_importo_aggiudicazione,
    ROUND(COALESCE(AVG(g.importo_aggiudicazione), 0)) AS media_importo_aggiudicazione,
    COALESCE(SUM(g.aggiudicata), 0) AS n_aggiudicate
FROM procedure p
LEFT JOIN gare g USING (procedura)
GROUP BY p.procedura
