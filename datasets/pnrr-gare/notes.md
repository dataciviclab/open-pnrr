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
