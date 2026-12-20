# Note tecniche — pnrr-quadro-finanziario

## Fonte

**Italia Domani** (MEF / SoGeI)
- Landing page: https://www.italiadomani.gov.it/content/sogei-ng/it/it/catalogo-open-data/quadro-finanziario-pnrr.html
- URL diretto CSV: https://www.italiadomani.gov.it/content/dam/sogei-ng/opendata/OpenData_PNRR_QuadroFinProgrammazione.csv
- Dimensione: ~114 KB (aggiornato con nuove versioni fino alla v13)
- Licenza: da verificare (dati pubblici)

## Download (AEM/Akamai)

`http_file` con client UA browser; in CI fallback proxy `BLOCKED_SOURCE_PROXY`.

## Formato

- CSV delim `;`, encoding UTF-8
- Importi in formato italiano (virgola decimale, con spazi finali) → lettura `all_varchar` + `normalize_italian_number` in `clean.sql`

## Contenuto

Anagrafica delle misure/submisure del PNRR:
- Codici identificativi (missione, componente, misura, submisura, CID)
- Classificazione (intervento/riforma, prestito/sovvenzione)
- Amministrazione titolare
- Importo totale

**Cambio schema (release dicembre 2026, v13)**: la fonte espone ora 17 colonne e ha rimosso `Importo Progetti in essere` e `Importo Progetti nuovi`; clean e mart espongono solo `importo_totale` (302 righe clean, 303 raw di cui una vuota; €194,4 mld). Lettura `all_varchar` + macro `normalize_string`/`normalize_italian_number`.

## Come support dataset

Questo dataset può essere usato come **support** dagli altri dataset PNRR:
- `pnrr_progetti`: join via `codice_univoco_submisura` per arricchire con anagrafica misure
- `pnrr_indicatori_target`: join per ottenere descrizioni misure/submisure

## Riferimenti

- Dataset complementari: `pnrr_progetti`, `pnrr_pagamenti`, `pnrr_gare`

## Chiave clean

- Chiave naturale: `[codice_univoco_submisura]`, verificata unica su 302 righe (0 duplicati, 0 NULL).
- `mart_sintesi` è una tabella di sintesi a riga singola: la regola PK usa `n_submisure` come chiave tecnica.
