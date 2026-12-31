-- `n_progetti` = righe del clean (un progetto = CUP + codice_locale_progetto;
-- un CUP può avere più progetti/CLP): coerente con la scheda DE che conta le
-- righe. `n_cup` espone i CUP distinti.
SELECT
    missione,
    descrizione_missione,
    componente,
    descrizione_componente,
    COUNT(*) AS n_progetti,
    COUNT(DISTINCT cup) AS n_cup,
    ROUND(SUM(fin_pnrr)) AS tot_fin_pnrr,
    ROUND(SUM(fin_totale)) AS tot_fin_totale,
    ROUND(AVG(fin_totale)) AS media_fin_totale,
    COUNT(DISTINCT soggetto_attuatore) AS n_soggetti_attuatori,
    COUNT(DISTINCT cup_codice_settore) AS n_settori,
    SUM(CASE WHEN stato_avanzamento = 'Concluso' THEN 1 ELSE 0 END) AS n_conclusi
FROM clean_input
GROUP BY missione, descrizione_missione, componente, descrizione_componente
