SELECT
    missione,
    descrizione_missione,
    stato_avanzamento,
    COUNT(*) AS n_progetti,
    COUNT(DISTINCT cup) AS n_cup,
    ROUND(SUM(fin_pnrr)) AS tot_fin_pnrr,
    ROUND(SUM(fin_totale)) AS tot_fin_totale
FROM clean_input
GROUP BY missione, descrizione_missione, stato_avanzamento
ORDER BY missione, descrizione_missione, n_progetti DESC
