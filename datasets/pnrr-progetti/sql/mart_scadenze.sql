-- Mart scadenze: progetti con data_fine_prevista valorizzata (record-level per la pagina Scadenze).
SELECT
    cup,
    codice_locale_progetto,
    codice_procedura_attivazione,
    titolo_progetto,
    missione,
    descrizione_missione,
    stato_avanzamento,
    data_fine_prevista,
    data_fine_effettiva,
    ROUND(fin_pnrr) AS fin_pnrr,
    ROUND(fin_totale) AS fin_totale,
    soggetto_attuatore
FROM clean_input
WHERE data_fine_prevista IS NOT NULL
ORDER BY data_fine_prevista
