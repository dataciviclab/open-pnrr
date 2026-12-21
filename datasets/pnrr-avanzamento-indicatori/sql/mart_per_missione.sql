-- Mart: avanzamento indicatori comuni europei per missione (snapshot)
-- Misure su osservazioni (indicatore × anno × semestre):
-- `n_con_valore` e `n_non_disponibile` contano righe; `n_indicatori` è il
-- numero di codici indicatore distinti. `pct_realizzazione` = quota di
-- osservazioni con valore > 0 (non è una percentuale economica).
SELECT
    missione,
    descrizione_missione,
    COUNT(*) AS n_osservazioni,
    COUNT(DISTINCT codice_indicatore) AS n_indicatori,
    COUNT(CASE WHEN valore_indicatore IS NOT NULL AND valore_indicatore > 0 THEN 1 END) AS n_con_valore,
    COUNT(CASE WHEN LOWER(TRIM(valore_non_disponibile)) = 'sì' THEN 1 END) AS n_non_disponibile,
    ROUND(COUNT(CASE WHEN valore_indicatore IS NOT NULL AND valore_indicatore > 0 THEN 1 END) * 100.0 / COUNT(*), 2) AS pct_realizzazione
FROM clean_input
GROUP BY missione, descrizione_missione
