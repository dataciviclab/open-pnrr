# Note tecniche — pnrr-tag-clima-digitale

## Fonte

**Italia Domani** (MEF / SoGeI)
- Landing page: https://www.italiadomani.gov.it/content/sogei-ng/it/it/catalogo-open-data/tag-per-il-sostegno-climatico-e-digitale-per-misura-del-pnrr.html
- URL diretto CSV: https://www.italiadomani.gov.it/content/dam/sogei-ng/opendata/TAG_sostegno_clima_digitale.csv
- Dimensione: ~140 KB (versioni v05-v08)
- Licenza: da verificare (dati pubblici)

## Download (AEM/Akamai)

`http_file` con client UA browser; in CI fallback proxy `BLOCKED_SOURCE_PROXY`.

## Formato

- CSV delim `;`, encoding UTF-8
- Importi in formato italiano (virgola decimale) → `clean.read.decimal: ","`
- Coefficienti TAG in formato percentuale (es. "100%", "0%") → lasciati come VARCHAR

## Contenuto

Per ogni submisura del PNRR:
- Campo di intervento UE (Annex VI: Clima, Annex VII: Digital)
- Coefficiente TAG Clima / Digitale (0-100%)
- Importo contribuzione al Clima / Digitale (€)

## Uso

Questo dataset è utile per:
- Analizzare la distribuzione delle risorse PNRR tra clima e digitale
- Calcolare l'impatto "green" e "digital" del Piano
- Support dataset per `pnrr_progetti` (join via codice_univoco_submisura)

## Riferimenti

- Dataset complementari: `pnrr_progetti`, `pnrr_quadro_finanziario`

## Chiave e occorrenza

- 375 righe clean, **304 `codice_univoco_submisura` distinti** (36 submisure con più righe). La stessa combinazione di dimensioni (misura/submisura, tipo intervento, campi e coefficienti clima/digitale) compare in 7 gruppi ripetuti (17 righe coinvolte, fino a 5 righe per gruppo) con `importo_campo_intervento`/`importo_clima`/`importo_digitale` diversi: le righe sono additive (la somma di tutte le righe è 194,44 mld, pari a `pnrr_quadro_finanziario`).
- `occorrenza` = `ROW_NUMBER()` su quelle dimensioni: identificativo tecnico di riga, non un ranking. PK = dimensioni + `occorrenza`; tutte le righe sono preservate.
- Dimensioni nullable nella chiave: `campo_intervento_clima` (66 NULL), `campo_intervento_digitale` (282 NULL).
- `mart_sintesi` è una tabella di sintesi a riga singola: nessuna chiave naturale (deroga esplicita, non usare una misura come PK).


## Allineamento standard mart (2026-12-21, review PR #28)

Verifica su run completo (`toolkit run`) del 2026-12-21: clean 375 righe, 304
submisure distinte, 7 gruppi/17 righe di dimensioni ripetute con importi diversi
(36 submisure con più righe), nessun NULL su submisura/importi.

- `mart_sintesi` — 1 riga, **senza PK** (deroga esplicita: non usare una misura come chiave): `n_submisure` = `COUNT(DISTINCT codice_univoco_submisura)` (304) e `n_righe` = `COUNT(*)` (375). Totali: 194,44 mld campo intervento, 72,02 mld clima (37,04%), 49,93 mld digitale (25,68%); coerenti con `pnrr_quadro_finanziario`.
- **Cambi di contratto**: `n_submisure` prima contava le righe (375), ora le submisure distinte; `n_righe` nuovo; `mart_sintesi` senza PK tecnica.
- Regole: `required_columns` aggiornate con `n_righe`, `not_null` su conteggi e totali. Test: `tests/test_mart_semantica.py`.
