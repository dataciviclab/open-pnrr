-- Mart: composizione dei progetti PNRR per fase iter (snapshot)
--
-- Grano: fase_iter. `quota_pct` è la quota sul numero di progetti
-- (righe clean = CUP + codice_locale_progetto). Fase vuota/NULL o
-- 'Fase non disponibile' (etichetta della fonte) → NON DISPONIBILE per non
-- perdere righe dalla quota e non duplicare la stessa categoria.
SELECT
    CASE
        WHEN descrizione_fase_iter IS NULL
            OR TRIM(descrizione_fase_iter) = ''
            OR UPPER(TRIM(descrizione_fase_iter)) = 'FASE NON DISPONIBILE'
            THEN 'NON DISPONIBILE'
        ELSE TRIM(descrizione_fase_iter)
    END AS fase_iter,
    COUNT(*) AS n_progetti,
    COUNT(DISTINCT cup) AS n_cup,
    ROUND(COALESCE(SUM(fin_pnrr), 0)) AS tot_fin_pnrr,
    ROUND(COALESCE(SUM(fin_totale), 0)) AS tot_fin_totale,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS quota_pct
FROM clean_input
GROUP BY 1
ORDER BY n_progetti DESC, fase_iter
