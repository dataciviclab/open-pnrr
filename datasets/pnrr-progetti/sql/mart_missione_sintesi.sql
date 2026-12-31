SELECT
    missione,
    descrizione_missione,
    COUNT(*) AS n_progetti,
    COUNT(DISTINCT cup) AS n_cup,
    ROUND(SUM(fin_pnrr)) AS tot_fin_pnrr,
    ROUND(SUM(fin_totale)) AS tot_fin_totale,
    COUNT(DISTINCT soggetto_attuatore) AS n_soggetti_attuatori
FROM clean_input
GROUP BY missione, descrizione_missione
ORDER BY tot_fin_pnrr DESC
