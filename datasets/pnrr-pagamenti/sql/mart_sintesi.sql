SELECT
    ROUND(SUM(finanziamento_totale)) AS tot_finanziamento,
    ROUND(SUM(finanziamento_pnrr)) AS tot_finanziamento_pnrr,
    ROUND(SUM(pagamento_totale)) AS tot_pagamenti,
    ROUND(SUM(pagamento_pnrr)) AS tot_pagamenti_pnrr,
    ROUND(SUM(pagamento_pnrr) / NULLIF(SUM(finanziamento_pnrr), 0) * 100, 2) AS tasso_assorbimento_pnrr_pct,
    -- Progetti (CUP) con almeno un pagamento > 0: il nome precedente contava
    -- tutti i CUP, anche quelli con pagamento_totale a zero.
    COUNT(DISTINCT cup) FILTER (WHERE pagamento_totale > 0) AS n_progetti_con_pagamenti
FROM clean_input
