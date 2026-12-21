# Note tecniche — pnrr-avanzamento-indicatori

## Fonte

**Italia Domani** (MEF / SoGeI)
- Landing page: https://www.italiadomani.gov.it/content/sogei-ng/it/it/catalogo-open-data/avanzamento-degli-indicatori-comuni-europei-per-misura-del-pnrr.html
- URL diretto CSV: https://www.italiadomani.gov.it/content/dam/sogei-ng/opendata/OpenData_PNRR_avanzamento_indicatori_comuni.csv
- Dimensione: ~2-3 MB
- Licenza: da verificare (dati pubblici)

## Download (AEM/Akamai)

`http_file` con client UA browser; in CI fallback proxy `BLOCKED_SOURCE_PROXY`.

## Formato

- CSV delim `;`, encoding UTF-8
- Date `DD/MM/YYYY` → `TRY_STRPTIME(..., '%d/%m/%Y')` in clean.sql
- 233 righe vuote in coda al CSV (tutte colonne nulle/vuote) scartate dal `WHERE` del clean: 6.263 raw → 6.030 righe clean

## Contenuto

Monitora gli indicatori comuni europei del PNRR:
- Per ogni submisura/misura: l'indicatore europeo associato
- Valore realizzato vs stimato per semestre
- Flag "valore non disponibile" (Sì/No)
- Aggiornamento periodico

## Differenze con pnrr-indicatori-target

- **pnrr-indicatori-target**: granularità per CUP-CLP (progetto singolo), indicatori target
- **pnrr-avanzamento-indicatori**: granularità per submisura/misura, indicatori comuni europei (aggregati)

## Riferimenti

- Dataset complementari: `pnrr_indicatori_target`, `pnrr_progetti`

## Chiave clean

- Chiave naturale: `[codice_univoco_submisura, codice_indicatore, anno, semestre]`, verificata unica su 6.030 righe (0 duplicati, 0 NULL sulla chiave).


## Allineamento standard mart (2026-12-21)

Verifica su run completo (`toolkit run`) del 2026-12-21: clean 6.030 righe
(da 6.263 raw, 233 righe vuote), 7 missioni, 47 indicatori distinti, 150
submisure, anni 2021-2025, 2 semestri. Nessun NULL su chiave/anno/semestre/
valore.

- `mart_per_missione` — 7 righe, chiave `[missione]`: aggiunti `n_osservazioni` (`COUNT(*)`) e fix `n_non_disponibile` case-insensitive: nella fonte il flag è `sì` minuscolo (220 righe) e `No` (5.810), prima il confronto con `Sì` dava sempre 0. Somme: 6.030 osservazioni, 2.374 con valore >0, 220 non disponibili, 159 indicatori per missione (un codice può comparire in più missioni).
- `mart_per_submisura` — 150 righe, chiave `[codice_univoco_submisura]`: aggiunti `n_osservazioni` e `n_non_disponibile` con lo stesso fix; somme 6.030 / 220 / 2.374.
- `n_indicatori` è distinto; `n_con_valore`, `n_non_disponibile` e `pct_realizzazione` contano osservazioni (indicatore × anno × semestre): `pct_realizzazione` è la quota di osservazioni con valore >0, non una percentuale economica di avanzamento.
- Regole: `required_columns` estese, `not_null` su chiave/descrizione/conteggi, `min_rows` invariati. Test: `tests/test_mart_semantica.py`.
