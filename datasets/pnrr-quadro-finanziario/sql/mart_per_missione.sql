SELECT
    missione,
    descrizione_missione,
    COUNT(*) AS n_submisure,
    ROUND(SUM(importo_totale)) AS importo_totale
FROM clean_input
GROUP BY missione, descrizione_missione
