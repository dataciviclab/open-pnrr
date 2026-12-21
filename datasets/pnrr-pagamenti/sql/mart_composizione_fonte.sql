-- Mart: composizione dei pagamenti PNRR per fonte (snapshot)
--
-- Grano: fonte. Le 14 voci corrispondono alle colonne `pagamento_*` del clean
-- PIÙ `pagamento_pnrr`; la somma ricostruisce `pagamento_totale` a meno di
-- pochi euro di arrotondamento per singola voce. La pagina DE precedente sommava
-- solo le voci "altre" e ometteva PNRR (13,77 mld su 138,03 mld; PNRR 124,26 mld,
-- dati del run 2026-12-21).
WITH somme AS (
    SELECT
        SUM(pagamento_pnrr) AS pnrr,
        SUM(pagamento_stato) AS stato,
        SUM(pagamento_stato_bilancio) AS stato_bilancio,
        SUM(pagamento_stato_foi) AS stato_foi,
        SUM(pagamento_fpop) AS fpop,
        SUM(pagamento_ue) AS ue,
        SUM(pagamento_regione) AS regione,
        SUM(pagamento_provincia) AS provincia,
        SUM(pagamento_comune) AS comune,
        SUM(pagamento_altro_pubblico) AS altro_pubblico,
        SUM(pagamento_privato) AS privato,
        SUM(pagamento_da_reperire) AS da_reperire,
        SUM(pagamento_pnc) AS pnc,
        SUM(pagamento_altri_fondi) AS altri_fondi,
        SUM(pagamento_totale) AS totale
    FROM clean_input
),
fonti AS (
    SELECT 'PNRR' AS fonte, pnrr AS importo FROM somme
    UNION ALL SELECT 'Stato', stato FROM somme
    UNION ALL SELECT 'Stato - Bilancio', stato_bilancio FROM somme
    UNION ALL SELECT 'Stato - FOI', stato_foi FROM somme
    UNION ALL SELECT 'FPOP', fpop FROM somme
    UNION ALL SELECT 'UE (non PNRR)', ue FROM somme
    UNION ALL SELECT 'Regione', regione FROM somme
    UNION ALL SELECT 'Provincia', provincia FROM somme
    UNION ALL SELECT 'Comune', comune FROM somme
    UNION ALL SELECT 'Altro pubblico', altro_pubblico FROM somme
    UNION ALL SELECT 'Privato', privato FROM somme
    UNION ALL SELECT 'Da reperire', da_reperire FROM somme
    UNION ALL SELECT 'PNC', pnc FROM somme
    UNION ALL SELECT 'Altri fondi', altri_fondi FROM somme
)
SELECT
    fonte,
    ROUND(COALESCE(importo, 0)) AS importo_eur,
    ROUND(COALESCE(importo, 0) / NULLIF((SELECT totale FROM somme), 0) * 100, 2) AS quota_pct
FROM fonti
ORDER BY importo_eur DESC, fonte
