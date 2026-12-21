-- Mart: righe senza CIG valido, per stato e motivo di assenza (snapshot)
--
-- Grano: cig_stato × codice_motivo_assenza_cig. `assente` = CIG non presente
-- per legge (motivo della fonte); `non_valido` = CIG corrotto in notazione
-- scientifica (non recuperabile, 3.727 righe). Le righe qui NON sono gare:
-- restano fuori da `mart_sintesi`/serie/submisura/procedura e sono esposte a
-- parte per non sommare importi di concessioni, contratti di lavoro, ecc.
WITH assenze AS (
    SELECT
        cig_stato,
        codice_motivo_assenza_cig,
        MAX(descrizione_motivo_assenza_cig) AS descrizione_motivo_assenza_cig,
        COUNT(*) AS n_righe,
        COUNT(DISTINCT cup) AS n_cup,
        SUM(importo_complessivo_gara) AS importo_complessivo_gara,
        SUM(importo_aggiudicazione) AS importo_aggiudicazione
    FROM clean_input
    WHERE cig_stato IN ('assente', 'non_valido')
    GROUP BY cig_stato, codice_motivo_assenza_cig
)
SELECT
    cig_stato,
    codice_motivo_assenza_cig,
    descrizione_motivo_assenza_cig,
    n_righe,
    n_cup,
    ROUND(COALESCE(importo_complessivo_gara, 0)) AS tot_importo_complessivo,
    ROUND(COALESCE(importo_aggiudicazione, 0)) AS tot_importo_aggiudicazione
FROM assenze
ORDER BY cig_stato, n_righe DESC, codice_motivo_assenza_cig
