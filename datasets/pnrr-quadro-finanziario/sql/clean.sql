SELECT
    normalize_string("Programma") AS programma,
    normalize_string("Missione") AS missione,
    normalize_string("Descrizione Missione") AS descrizione_missione,
    normalize_string("Componente") AS componente,
    normalize_string("Descrizione Componente") AS descrizione_componente,
    normalize_string("ID Misura") AS id_misura,
    normalize_string("Codice Univoco Misura") AS codice_univoco_misura,
    normalize_string("Descrizione Misura") AS descrizione_misura,
    normalize_string("ID Sub-Misura") AS id_submisura,
    normalize_string("Codice CID") AS codice_cid,
    normalize_string("Codice Univoco Submisura") AS codice_univoco_submisura,
    normalize_string("Descrizione Sub-Misura") AS descrizione_submisura,
    normalize_string("Tipo Livello") AS tipo_livello,
    normalize_string("Investimento/Riforma") AS investimento_riforma,
    normalize_string("Prestito o Sovvenzione") AS prestito_sovvenzione,
    normalize_string("Amministrazione Titolare") AS amministrazione_titolare,
    normalize_italian_number("Importo Totale") AS importo_totale
FROM raw_input
WHERE normalize_string("Codice Univoco Submisura") IS NOT NULL
