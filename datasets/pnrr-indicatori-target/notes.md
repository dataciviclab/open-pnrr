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


## Allineamento standard mart (2026-12-21, review PR #28)

Verifica su run `toolkit run` del 2026-12-21: clean 357.183 righe, 322 indicatori,
187 submisure, 240.558 CUP distinti; `anno` NULL 64.764, `mese` NULL 64.763 (un record
ha `mese='0'`); chiave naturale unica e un solo record per `(cup, codice_locale_progetto,
codice_indicatore)`; `data_estrazione` vuota in tutti i record.

- `mart_avanzamento` — 322 righe, chiave `[codice_indicatore]`; `n_valori_realizzati`
  conta righe con `valore_realizzato` non NULL; `pct_realizzazione` = somma realizzato /
  somma programmato. **Caveat**: può esplodere su denominatori piccoli (max T0307:
  320.717,41%, realizzato 1.860.161 su programmato 580): non usarlo per ranking senza
  guardia.
- `mart_per_submisura` — 187 righe, chiave `[codice_univoco_submisura]`: `n_righe`,
  `n_indicatori`, `n_cup`, `n_indicatori_valutabili` (programmato > 0 e unità
  valutabile; **359 su 364**), `n_indicatori_target_raggiunto` (**102**),
  `quota_indicatori_target_raggiunto_pct` (**28,41%**), più la storica
  `pct_realizzazione_medio`. **Niente somme/percentuali ponderate tra indicatori**:
  21 submisure su 187 mescolano unità di misura diverse (es. `12.0` e `27.0`). La quota
  è calcolata prima per indicatore (somma realizzato ≥ somma programmato); sono esclusi
  da numeratore e denominatore i 3 indicatori con programmato 0 (`T0214`, `T0258`,
  `T0299`) e i 2 con unità non additiva `T0028` (`Metri cubi/KM/gg`) e `T0029` (`%`).
  Effetto su `M2C4I4.02.00`: da 1/3 a 0/1 (resta solo `T0288`).
- `mart_per_indicatore` — **nuovo**, 364 righe, chiave `[codice_univoco_submisura,
  codice_indicatore]`: descrizione, `unita_misura`, `n_righe`, `n_cup`,
  `tot_valore_realizzato`, `tot_valore_programmato`, `pct_realizzazione` e
  `target_raggiunto`. Ogni indicatore ha una sola unità (0 indicatori con più unità):
  la ponderazione è valida dentro l'indicatore, non tra indicatori con unità diverse.
  **Regola per unità**: con unità `%` o per-chilometro (regex su
  `descrizione_unita_misura`: `%` o `/(^|\/)km(\/|$)/i`, non lista di codici)
  `pct_realizzazione` e `target_raggiunto` sono NULL perché il rapporto/confronto con
  il target non è valutabile (grandezza intensiva o direzione non dichiarata). Riguarda
  `T0028` "PERDITE IDRICHE LINEARI" (`Metri cubi/KM/gg`, 4.045,15 contro 2.800,68) e
  `T0029` "PERDITE IDRICHE PERCENTUALI" (`%`, 2.511,32 contro 3.811,00); i totali di
  riga restano esposti. 102 target raggiunti; 5 `pct_realizzazione` NULL (3 con
  programmato 0 + i 2 non valutabili); max 320.717,41% (`T0307`, stesso caveat del
  denominatore). `pct_realizzazione_medio` storica include anche `T0028`/`T0029`.
  Nota: `T0314` in `M1C3I4.03.02` ha `target_raggiunto = True` trainato da un valore
  anomalo (112.380,72 contro programmato 1; totale 112.404,27 contro 144, senza quel
  valore 23,55 contro 143); segnalato, non escluso.
- **Cambi di contratto**: `mart_per_submisura` aggiunge `n_righe`, `n_indicatori_valutabili`,
  `n_indicatori_target_raggiunto`, `quota_indicatori_target_raggiunto_pct`; non espone
  `tot_valore_realizzato`/`tot_valore_programmato`/`pct_realizzazione` (non validi tra
  unità miste). `mart_per_indicatore` nuovo. Test: `tests/test_mart_semantica.py`.
