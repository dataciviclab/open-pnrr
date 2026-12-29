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

- Chiave naturale: `[codice_univoco_submisura, codice_indicatore, anno, semestre]`, verificata unica su 6.720 righe (0 duplicati, 0 NULL sulla chiave).


## Allineamento standard mart (aggiornato al run 2026-12-29)

Verifica su raw/clean del 2026-12-27 e mart rigenerati: clean 6.720 righe,
7 missioni, 151 submisure, anni 2021-2026, 2 semestri. Nessun NULL/duplicato
sulla chiave `[codice_univoco_submisura, codice_indicatore, anno, semestre]`.

- `mart_per_missione` — 7 righe, chiave `[missione]`: `n_non_disponibile` case-insensitive; somme: 6.720 osservazioni, 2.833 con valore >0, 217 non disponibili, 159 indicatori per missione (un codice può comparire in più missioni).
- `mart_per_submisura` — 151 righe, chiave `[codice_univoco_submisura]`: la fonte dicembre 2026 contiene 16 codici con due descrizioni diverse (varianti/refusi); il mart raggruppa per solo codice e usa `MAX(descrizione_submisura)` come descrizione deterministica, così la chiave resta unica e i conteggi non si spezzano. Somme: 6.720 / 2.833 / 217.
- Il run del 2026-12-21 (fonte precedente) aveva 6.030 righe e 150 submisure: i valori sono cambiati per aggiornamento della fonte.
- `n_indicatori` è distinto; `n_con_valore`, `n_non_disponibile` e `pct_realizzazione` contano osservazioni (indicatore × anno × semestre): `pct_realizzazione` è la quota di osservazioni con valore >0, non una percentuale economica di avanzamento.
- Regole: `required_columns` estese, `not_null` su chiave/descrizione/conteggi, `min_rows` invariati. Test: `tests/test_mart_semantica.py`.
