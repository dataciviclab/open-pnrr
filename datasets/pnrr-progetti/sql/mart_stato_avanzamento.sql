-- `n_progetti` = righe del clean (CUP + codice_locale_progetto); `n_cup` =
-- CUP distinti. Un CUP con più progetti compare più volte nelle righe.
SELECT
    stato_avanzamento,
    COUNT(*) AS n_progetti,
    COUNT(DISTINCT cup) AS n_cup,
    ROUND(SUM(fin_pnrr)) AS tot_fin_pnrr,
    ROUND(SUM(fin_totale)) AS tot_fin_totale,
    ROUND(SUM(fin_pnrr) / NULLIF(SUM(SUM(fin_pnrr)) OVER (), 0) * 100, 2) AS pct_fin_pnrr
FROM clean_input
GROUP BY stato_avanzamento
