-- Mart top gare: top 20 CIG validi per importo di aggiudicazione.
-- Un CIG può coprire più CUP: si tiene la riga con importo maggiore.
WITH gare AS (
    SELECT
        cup,
        cig,
        oggetto_principale_contratto,
        descrizione_procedura_aggiudicazione,
        importo_complessivo_gara,
        importo_aggiudicazione,
        data_pubblicazione_cig,
        data_aggiudicazione_definitiva,
        ROW_NUMBER() OVER (
            PARTITION BY cig
            ORDER BY importo_aggiudicazione DESC, cup, codice_interno_pda
        ) AS rn
    FROM clean_input
    WHERE cig_stato = 'valido'
      AND importo_aggiudicazione IS NOT NULL
),
classifica AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            ORDER BY importo_aggiudicazione DESC, cig
        ) AS rank
    FROM gare
    WHERE rn = 1
)
SELECT
    rank,
    cup,
    cig,
    oggetto_principale_contratto,
    descrizione_procedura_aggiudicazione,
    importo_complessivo_gara,
    importo_aggiudicazione,
    data_pubblicazione_cig,
    data_aggiudicazione_definitiva
FROM classifica
WHERE rank <= 20
ORDER BY rank
