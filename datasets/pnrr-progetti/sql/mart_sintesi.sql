-- Mart: sintesi nazionale progetti PNRR (riga singola, per KPI)
--
-- `n_progetti` = righe clean (CUP + codice_locale_progetto), come nella scheda
-- DE; `n_cup` = CUP distinti. Tabella a riga singola: nessuna chiave naturale
-- (deroga documentata in notes.md).
SELECT
    COUNT(*) AS n_progetti,
    COUNT(DISTINCT cup) AS n_cup,
    ROUND(COALESCE(SUM(fin_pnrr), 0)) AS tot_fin_pnrr,
    ROUND(COALESCE(SUM(fin_totale), 0)) AS tot_fin_totale
FROM clean_input
