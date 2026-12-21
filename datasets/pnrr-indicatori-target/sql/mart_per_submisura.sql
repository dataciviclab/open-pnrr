-- Mart: indicatori target per submisura (snapshot)
-- `pct_realizzazione_medio` è la media non pesata dei rapporti riga per riga
-- (storico, può divergere molto dal rapporto sui totali); `pct_realizzazione`
-- è il rapporto ponderato SUM(realizzato)/SUM(programmato)*100.
SELECT
    codice_univoco_submisura,
    descrizione_submisura,
    COUNT(*) AS n_righe,
    COUNT(DISTINCT codice_indicatore) AS n_indicatori,
    COUNT(DISTINCT cup) AS n_cup,
    ROUND(SUM(valore_realizzato)) AS tot_valore_realizzato,
    ROUND(SUM(valore_programmato)) AS tot_valore_programmato,
    ROUND(AVG(CASE WHEN valore_programmato > 0 THEN valore_realizzato / valore_programmato * 100 END), 2) AS pct_realizzazione_medio,
    ROUND(SUM(valore_realizzato) / NULLIF(SUM(valore_programmato), 0) * 100, 2) AS pct_realizzazione
FROM clean_input
GROUP BY codice_univoco_submisura, descrizione_submisura
