with base as (
    SELECT
        normalize_string("Descrizione Misura") AS descrizione_misura,
        normalize_string("ID Submisura") AS id_submisura,
        normalize_string("Codice CID") AS codice_cid,
        normalize_string("Codice Univoco Submisura") AS codice_univoco_submisura,
        normalize_string("Descrizione Submisura") AS descrizione_submisura,
        normalize_string("Tipo Intervento") AS tipo_intervento,
        normalize_string("Investimento/ Riforma") AS investimento_riforma,
        normalize_string("Sovvenzione/Prestito") AS sovvenzione_prestito,
        normalize_string("Amministrazione Titolare") AS amministrazione_titolare,
        normalize_italian_number("Importo Campo di intervento relativo alla submisura") AS importo_campo_intervento,
        normalize_string("Campo di intervento Clima") AS campo_intervento_clima,
        normalize_string("Coefficiente TAG Clima") AS coeff_clima,
        normalize_string("Campo di intervento Digital") AS campo_intervento_digitale,
        normalize_string("Coefficiente TAG Digitale") AS coeff_digitale,
        normalize_italian_number("Importo Contribuzione al Clima") AS importo_clima,
        normalize_italian_number("Importo Contribuzione al Digitale") AS importo_digitale
    FROM raw_input
)
-- La stessa combinazione di dimensioni può comparire più volte con importi
-- diversi: `occorrenza` è un identificativo tecnico di riga, non un ranking,
-- e preserva tutte le righe della fonte.
SELECT *,
    ROW_NUMBER() OVER (
        PARTITION BY descrizione_misura, id_submisura, codice_cid,
                     codice_univoco_submisura, descrizione_submisura, tipo_intervento,
                     investimento_riforma, sovvenzione_prestito, amministrazione_titolare,
                     campo_intervento_clima, coeff_clima, campo_intervento_digitale,
                     coeff_digitale
    ) AS occorrenza
FROM base
