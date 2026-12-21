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
- `mart_sintesi` è una tabella di sintesi a riga singola: nessuna chiave naturale (deroga esplicita, non usare una misura come PK).


## Allineamento standard mart (2026-12-21, review PR #28)

Verifica su run completo (`toolkit run`) del 2026-12-21: clean 302 righe,
302 `codice_univoco_submisura` distinti, importo totale 194,44 mld; 7 missioni
(`Intervento` 180 / `Sub-Intervento` 122; `Investimento` 228 / `Riforma` 74;
`Sovvenzione` 162 / `Prestito` 140). Nessun NULL su missione/descrizione/
submisura/importo.

- `mart_per_missione` — 7 righe, chiave `[missione]`; somme per missione coerenti col totale (es. M2 58,02 mld, M1 43,46 mld).
- `mart_sintesi` — 1 riga, **senza PK** (deroga esplicita: non usare una misura come chiave): 302 submisure, 194,44 mld, coerente con `pnrr_tag_clima_digitale.mart_sintesi.tot_importo` (stesso totale a meno di ~1 € di arrotondamento).
- Regole: aggiunti `not_null` su chiavi e importi; `mart_sintesi` senza PK tecnica. Test: `tests/test_mart_semantica.py`.
