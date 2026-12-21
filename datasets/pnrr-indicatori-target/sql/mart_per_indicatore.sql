-- Mart: indicatori target per submisura e codice indicatore (snapshot)
--
-- Grano: submisura × codice_indicatore. Ogni indicatore usa una sola unità di
-- misura nel clean corrente (verificato: 0 indicatori con più unità), quindi
-- la somma dei valori e la percentuale ponderata realiz./programm. sono
-- valide dentro l'indicatore; non vanno sommate tra indicatori con unità
-- diverse.
--
-- Unità non additive: per gli indicatori con unità percentuale ('%') o
-- per-chilometro (es. 'Metri cubi/KM/gg', caso T0028 perdite idriche lineari)
-- il rapporto e il confronto col target non sono valutabili (grandezza
-- intensiva / direzione non dichiarata dalla fonte): pct_realizzazione e
-- target_raggiunto restano NULL. Restano comunque esposti i totali di riga.
-- `target_raggiunto` è NULL anche quando il programmato è 0.
WITH indicatori AS (
    SELECT
        codice_univoco_submisura,
        codice_indicatore,
        MAX(descrizione_submisura) AS descrizione_submisura,
        MAX(descrizione_indicatore) AS descrizione_indicatore,
        MAX(unita_misura) AS unita_misura,
        MAX(descrizione_unita_misura) AS descrizione_unita_misura,
        COUNT(*) AS n_righe,
        COUNT(DISTINCT cup) AS n_cup,
        SUM(valore_realizzato) AS valore_realizzato,
        SUM(valore_programmato) AS valore_programmato
    FROM clean_input
    GROUP BY codice_univoco_submisura, codice_indicatore
),
classificati AS (
    SELECT
        *,
        NOT (
            TRIM(COALESCE(descrizione_unita_misura, '')) = '%'
            OR REGEXP_MATCHES(
                UPPER(TRIM(COALESCE(descrizione_unita_misura, ''))),
                '(^|/)KM(/|$)'
            )
        ) AS unita_valutabile
    FROM indicatori
)
SELECT
    codice_univoco_submisura,
    descrizione_submisura,
    codice_indicatore,
    descrizione_indicatore,
    unita_misura,
    descrizione_unita_misura,
    n_righe,
    n_cup,
    ROUND(COALESCE(valore_realizzato, 0)) AS tot_valore_realizzato,
    ROUND(COALESCE(valore_programmato, 0)) AS tot_valore_programmato,
    CASE
        WHEN unita_valutabile THEN ROUND(
            valore_realizzato / NULLIF(valore_programmato, 0) * 100,
            2
        )
    END AS pct_realizzazione,
    CASE
        WHEN unita_valutabile AND valore_programmato > 0
            THEN valore_realizzato >= valore_programmato
    END AS target_raggiunto
FROM classificati
ORDER BY codice_univoco_submisura, codice_indicatore
