-- Mart pagamenti per CUP e submisura (record-level per il dettaglio della pagina Pagamenti).
SELECT
    cup,
    codice_locale_progetto,
    codice_univoco_submisura,
    descrizione_submisura,
    finanziamento_pnrr,
    pagamento_pnrr,
    pagamento_totale
FROM clean_input
