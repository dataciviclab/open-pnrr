-- Mart: avanzamento indicatori comuni europei per submisura (snapshot)
SELECT
    codice_univoco_submisura,
    -- La fonte può avere più descrizioni per lo stesso codice (varianti/refusi):
    -- il mart resta per submisura e usa una descrizione deterministica.
    MAX(descrizione_submisura) AS descrizione_submisura,
    COUNT(*) AS n_osservazioni,
    COUNT(DISTINCT codice_indicatore) AS n_indicatori,
    COUNT(CASE WHEN valore_indicatore IS NOT NULL AND valore_indicatore > 0 THEN 1 END) AS n_con_valore,
    COUNT(CASE WHEN LOWER(TRIM(valore_non_disponibile)) = 'sì' THEN 1 END) AS n_non_disponibile,
    ROUND(COUNT(CASE WHEN valore_indicatore IS NOT NULL AND valore_indicatore > 0 THEN 1 END) * 100.0 / COUNT(*), 2) AS pct_realizzazione
FROM clean_input
GROUP BY codice_univoco_submisura
