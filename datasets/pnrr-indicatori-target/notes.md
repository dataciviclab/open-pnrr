# Note tecniche — pnrr-indicatori-target

## Fonte

**Italia Domani** (MEF / SoGeI), fonte dati ReGiS.
- Landing page: https://www.italiadomani.gov.it/content/sogei-ng/it/it/catalogo-open-data/indicatori-target-dei-progetti-del-pnrr.html
- URL diretto CSV: https://www.italiadomani.gov.it/content/dam/sogei-ng/opendata_giugno26/PNRR_Indicatori_Target.csv
- Dimensione: ~77-84 MB (versioni v5-v7)
- Licenza: da verificare (dati pubblici)

## Download (AEM/Akamai)

Il server AEM/Akamai richiede UA browser e, in CI, il fallback proxy.
- `dataset.yml` con `type: http_file` + `client.user_agent` browser.
- In CI: `BLOCKED_SOURCE_PROXY` per il fallback proxy.
- Il preflight usa il Range GET se HEAD fallisce.

## Formato

- CSV delim `;`, encoding UTF-8
- Importi in formato italiano (virgola decimale) → `clean.read.decimal: ","`
- Date `DD/MM/YYYY` → `TRY_STRPTIME(..., '%d/%m/%Y')` in clean.sql
- Mese in italiano (es. "Dicembre") → lasciato come VARCHAR

## Contenuto

Per ogni CUP-CLP del PNRR, gli indicatori target associati:
- Codice indicatore (es. T0081, C7)
- Descrizione indicatore
- Unità di misura
- Tipo (Target / Base; nel file corrente tutti i 357.183 record sono `Target`)
- Valore realizzato vs programmato
- Periodo (mese + anno)

## Chiave clean

- Chiave naturale: `[cup, codice_locale_progetto, codice_indicatore, anno, mese, descrizione_tipo_indicatore]`, verificata unica su 357.183 righe (0 duplicati). Un CUP può avere più righe (più indicatori, più periodi).
- `anno` e `mese` sono nullable (64.764 e 64.763 righe); `not_null` su `cup` e `codice_indicatore`.

## Riferimenti

- Dataset complementari: `pnrr_progetti`, `pnrr_pagamenti`
- Aggiornamento: il file CSV viene aggiornato periodicamente da SoGeI


## Allineamento standard mart (2026-12-21)

Verifica su run completo (`toolkit run`) del 2026-12-21: clean 357.183 righe,
322 indicatori, 187 submisure, 240.558 CUP distinti; `anno` NULL 64.764,
`mese` NULL 64.763 (un record ha `mese='0'`); chiave naturale unica e **un solo
record per `(cup, codice_locale_progetto, codice_indicatore)`** (nessuna
duplicazione di periodo, quindi la somma per progetto è corretta). `data_estrazione`
è vuota in tutti i record.

- `mart_avanzamento` — 322 righe, chiave `[codice_indicatore]`; `n_valori_realizzati` conta righe con `valore_realizzato` non NULL (= numero righe, il campo non è mai NULL); `pct_realizzazione` = somma realizzato / somma programmato. **Caveat**: può esplodere su denominatori piccoli (max T0307: 320.717,41%, realizzato 1.860.161 su programmato 580): non usarlo per ranking senza guardia; usare i totali.
- `mart_per_submisura` — 187 righe, chiave `[codice_univoco_submisura]`; aggiunti `n_righe`, `tot_valore_realizzato`, `tot_valore_programmato` e `pct_realizzazione` (rapporto ponderato sui totali). `pct_realizzazione_medio` resta la media non pesata dei rapporti riga per riga (quick check: M5C2I2.02.03 115.271,71% vs ponderato 34,07%; M4C1I3.03.00 12.780,60% vs 37,07%) ed è documentata come storica.
- Regole: `required_columns` estese, `not_null` su chiavi/descrizioni/conteggi. Test: `tests/test_mart_semantica.py`.
