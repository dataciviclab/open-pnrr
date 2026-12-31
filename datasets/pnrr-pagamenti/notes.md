# Note tecniche — pnrr-pagamenti

## Fonte

**Italia Domani** (MEF / SoGeI), fonte dati ReGiS.
- Landing page: https://www.italiadomani.gov.it/content/sogei-ng/it/it/catalogo-open-data/pagamenti-dei-progetti-del-pnrr.html
- URL diretto CSV: https://www.italiadomani.gov.it/content/dam/sogei-ng/opendata/PNRR_Pagamenti_di_Progetto.csv
- Licenza: da verificare (dati pubblici — stessa fonte di pnrr-progetti/pnrr-gare)

## Download (AEM/Akamai)

Il server AEM/Akamai richiede UA browser e, in CI, il fallback proxy.
- `dataset.yml` con `type: http_file` + `client.user_agent` browser.
- In CI: `BLOCKED_SOURCE_PROXY` per il fallback proxy.
- **HEAD risponde 404** su questo endpoint: il preflight usa il Range GET.
- `clean.read.decimal: ","` — gli importi sono in formato italiano.

## Formato

- CSV delim `;`, encoding UTF-8 con BOM (`utf-8-sig`)
- Importi sia interi sia con virgola decimale (es. `13950000000` e `2738869489,5`)
  → `clean.read.decimal: ","` gestisce entrambi
- Date `DD/MM/YYYY` → `TRY_STRPTIME(..., '%d/%m/%Y')` in clean.sql
- 2 CUP anomali con valore "N/A" → normalizzati a NULL in clean

## Chiave clean

- Chiave naturale: `[cup, codice_locale_progetto, codice_univoco_submisura]`, verificata unica su 445.914 righe nel run 2026-12-20 (0 duplicati). Un CUP può avere più righe (più submisure/progetti).
- `not_null` solo su `cup`.
- `mart_sintesi` è una tabella di sintesi a riga singola: nessuna chiave naturale (deroga esplicita, non usare una misura come PK).

## Volumi (run 2026-12-20)

La release del 17/12/2026 ha aggiornato il file sorgente: il clean passa da 211.901 a **445.914 righe**. I totali finanziari e il tasso di assorbimento aggiornati sono in `mart_sintesi`.

## Relazioni con il filone PNRR

Chiude il cerchio finanziario PNRR: `pnrr_progetti` (stanziamento) +
`pnrr_gare` (contrattualizzazione) + `pnrr_pagamenti` (erogazione effettiva).
Join via CUP/CLP con `pnrr_progetti`.

## Riferimenti

- Issue intake: nessuna (da aprire, filone PNRR avviato con #517/#518)
- Dataset complementari: `pnrr_progetti` (candidate), `pnrr_gare` (candidate)

## Allineamento standard mart (2026-12-21, review PR #28)

Verifica su run completo (`toolkit run`: raw → clean → mart) del 2026-12-21: clean
**445.914 righe**, 441.402 CUP distinti, 219 submisure; finanziamento totale
218,60 mld (PNRR 165,15), pagamenti 138,03 mld (PNRR 124,26), assorbimento PNRR
75,24%.

- `mart_submisura` — 219 righe, chiave `[codice_univoco_submisura, descrizione_submisura]`; `n_progetti` è `COUNT(DISTINCT cup)` per submisura (la somma per submisura 441.446 supera i 441.402 CUP distinti del clean perché un CUP può stare in più submisure: non additivo).
- `mart_sintesi` — riga singola, **senza PK** (deroga esplicita: non usare una misura come chiave): `n_progetti_con_pagamenti` conta i CUP con `pagamento_totale > 0` (`FILTER`); sul clean corrente 441.402 (tutte le righe hanno pagamenti > 0).
- `mart_composizione_fonte` — **nuovo** (blocco composition/fonti): 14 righe, chiave `[fonte]`, `importo_eur` e `quota_pct` sul totale `pagamento_totale`. Le 14 voci sono `pagamento_pnrr` + le 13 colonne `pagamento_*`; la somma ricostruisce 138,03 mld (differenza ~0,3 € sul clean) e le quote sommano 100,02 per arrotondamento. **PNRR è il 90,03%** (124,26 mld); Stato 5,36 mld (3,89%), Privato 2,34, Stato-Bilancio 1,37, Stato-FOI 1,29, Comune 1,26, ecc.
- **Cambi di contratto**: `n_progetti_con_pagamenti` prima contava tutti i CUP, ora solo quelli con pagamento > 0; `mart_sintesi` senza PK tecnica.
- Caveat per DE: il loader attuale della pagina `pnrr-pagamenti` somma solo Stato/UE/FPOP/Regione/Privato/Altro e **omette PNRR** (composizione su ~13,8 mld invece di 138,0 mld): al passaggio a `mart_composizione_fonte` includere PNRR. `pagamento_stato` e `pagamento_stato_bilancio`/`foi` sono voci distinte (non vanno sommate come se `stato` le contenesse).
- Regole nuove: `not_null` su chiavi/colonne non nullable di `mart_submisura`/`mart_sintesi`, `required_columns`/`primary_key`/`not_null`/`min_rows` 10 su `mart_composizione_fonte`. Test: `tests/test_mart_semantica.py`.

## Dashboard MART-first (2026-12-31)

- Nuovo `mart_pagamenti_cup` (grano `cup × codice_locale_progetto × codice_univoco_submisura`, record-level per il dettaglio della pagina 05).
- `required_tables` allineato a tutte le tabelle dichiarate (aggiunto `mart_sintesi`).
- Pagine 01 e 05 leggono `mart_sintesi`/`mart_submisura`; il dettaglio submisura legge `mart_pagamenti_cup`.
