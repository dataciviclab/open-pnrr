# Note tecniche — pnrr-gare

## Fonte

**Italia Domani** (MEF / SoGeI), fonte dati ReGiS.
- Landing page: https://www.italiadomani.gov.it/content/sogei-ng/it/it/catalogo-open-data.html
- URL diretto CSV: https://www.italiadomani.gov.it/content/dam/sogei-ng/opendata/PNRR_Gare.csv
- Licenza: da verificare (dati pubblici — stessa fonte di pnrr-progetti)

## Download (AEM/Akamai)

Il server AEM/Akamai richiede UA browser e, in CI, il fallback proxy.
- `dataset.yml` con `type: http_file` + `client.user_agent` browser.
- In CI: `BLOCKED_SOURCE_PROXY` per il fallback proxy.
- Il preflight usa il Range GET se HEAD fallisce.

## Formato

- CSV delim `;`, encoding UTF-8 con BOM (`utf-8-sig`)
- Importi in formato italiano (virgola decimale, con separatori delle migliaia) → lettura `all_varchar` + `normalize_italian_number` in `clean.sql`
- Date `DD/MM/YYYY` → `TRY_STRPTIME(..., '%d/%m/%Y')` in clean.sql

## Chiave clean

- Chiave naturale: `[cig, cup, codice_interno_pda]` (validata dal run). `cig` è nullable: assenza per legge — campi `Codice Motivo Assenza CIG` / `Descrizione Motivo Assenza CIG`. `not_null` solo su `cup`.
- `importo_complessivo_gara`/`importo_aggiudicazione` non sono not_null: record parziali legittimi del source.
- Release dicembre 2026: importi in formato italiano con separatori delle migliaia; lettura `all_varchar` + macro `normalize_italian_number`; la riga finale malformata senza CUP è scartata dal clean.

## Confronto con ANAC (2026-08-05)

PNRR_Gare NON è ridondante rispetto ad ANAC (master, 6,08M CIG):
- 67% dei CIG PNRR_Gare è presente in ANAC; di questi 83% ha `flag_pnrr=true`
- ANAC conta 341.121 CIG `flag_pnrr=true`, ma solo 40% compaiono in PNRR_Gare
  (i restanti includono PNC e dichiarazioni non allineate a ReGiS)
- Join consigliato via **CUP** (63.499 unici) → `anac_cup`, non via CIG 1:1

## Riferimenti

- Issue intake: #517
- Dataset complementari: `pnrr_progetti` (candidate), `anac_appalti_master` (pubblicato)

## Allineamento standard mart (2026-12-21)

Verifica su clean locale (282.655 righe; `out/data/`), nessuna modifica a raw/clean.

- `mart_submisura` — 182 righe, chiave `[codice_univoco_submisura]`; `n_gare` 282.655 e `tot_importo_aggiudicazione` 232,57 mld riconciliano col clean. Grano snapshot: submisura × misure (n_gare, n_cig, n_cup, importi, n_aggiudicate).
- `mart_procedura` — 45 righe (44 procedure valorizzate + `NON DICHIARATA` per 616 righe con procedura NULL/vuota), chiave `[descrizione_procedura_aggiudicazione]`. La scheda DE sui dati clean esclude le righe NULL: al passaggio ai mart decidere se tenere `NON DICHIARATA` o filtrare.
- `mart_serie_anno` — **nuovo** (serie per KPI/series): 24 anni (1998-2026), chiave `[anno]`, colonne `n_gare`, `n_cig`, `n_cup`, `tot_importo_complessivo`, `tot_importo_aggiudicazione`, `pct_aggiudicazione`. Costruito su `data_pubblicazione_cig`; **12.102 righe senza data restano in `mart_sintesi` ma non nella serie**. Anni pre-2018 molto radi (la pagina DE filtra dal 2018).
- `mart_sintesi` — **nuovo** (KPI, riga singola, PK tecnica `n_gare`): 282.655 gare, 244.510 CIG distinti (25.250 righe senza CIG), 63.499 CUP, 384,04 mld importo complessivo, 232,57 mld aggiudicato, 60,56%; `min/max_data_pubblicazione` 1998-09-08 / 2026-06-11.
- Regole: `required_columns`/`primary_key` esistenti + `not_null` su chiavi nuove e `min_rows` (`mart_serie_anno` 15, `mart_sintesi` 1). Test: `tests/test_mart_semantica.py`.
