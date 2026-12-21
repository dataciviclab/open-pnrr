-- Mart: sintesi TAG clima/digitale (riga singola, per KPI)
-- `n_submisure` = codici submisura distinti (304); `n_righe` = righe della
-- fonte (375, con 7 gruppi di dimensioni ripetute e importi diversi che
-- concorrono allo stesso totale). I totali sono la somma di tutte le righe.
SELECT
    COUNT(DISTINCT codice_univoco_submisura) AS n_submisure,
    COUNT(*) AS n_righe,
    ROUND(SUM(importo_campo_intervento)) AS tot_importo,
    ROUND(SUM(importo_clima)) AS tot_clima,
    ROUND(SUM(importo_digitale)) AS tot_digitale,
    ROUND(SUM(importo_clima) / NULLIF(SUM(importo_campo_intervento), 0) * 100, 2) AS pct_clima,
    ROUND(SUM(importo_digitale) / NULLIF(SUM(importo_campo_intervento), 0) * 100, 2) AS pct_digitale
FROM clean_input
