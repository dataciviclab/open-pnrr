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
- Release dicembre 2026: formati importi misti — 318.759 righe con 478 valori in decimale a punto (`3250000000.00`, sia importo complessivo sia aggiudicazione) accanto a interi e decimali con virgola. `clean.sql` distingue i due formati (virgola o punto con 1-2 cifre decimali → decimale; altrimenti formato italiano): senza il fix `normalize_italian_number` moltiplicava per 100 quei 478 valori. La riga finale malformata senza CUP è scartata dal clean.
- Date refuso nella fonte: 1 data pubblicazione (0202-04-10) e 80 date aggiudicazione (anni 0024/0202/1969 ecc.) vengono messe a NULL dal clean (intervallo 1990–2100). Dopo il clean: 12.641 righe senza `data_pubblicazione_cig`, 134.609 senza `data_aggiudicazione_definitiva`. Test di regressione: `tests/test_clean_gare.py`.

## Confronto con ANAC (2026-08-05)

PNRR_Gare NON è ridondante rispetto ad ANAC (master, 6,08M CIG):
- 67% dei CIG PNRR_Gare è presente in ANAC; di questi 83% ha `flag_pnrr=true`
- ANAC conta 341.121 CIG `flag_pnrr=true`, ma solo 40% compaiono in PNRR_Gare
  (i restanti includono PNC e dichiarazioni non allineate a ReGiS)
- Join consigliato via **CUP** (63.499 unici) → `anac_cup`, non via CIG 1:1

## Riferimenti

- Issue intake: #517
- Dataset complementari: `pnrr_progetti` (candidate), `anac_appalti_master` (pubblicato)

## Allineamento standard mart (2026-12-21, review PR #28)

Verifica su run `toolkit run` del 2026-12-21 dopo la review: clean 318.759 righe,
21 colonne (aggiunta `cig_stato`).

- **CIG**: `cig_stato` = `valido` (287.356 righe, 268.369 CIG distinti), `assente`
  (27.676 righe, motivi per legge), `non_valido` (3.727 righe con CIG in notazione
  scientifica, 2.198 stringhe distinte: `cig` è NULL, il valore resta tracciato qui).
  Tra i CIG validi 6.015 compaiono su più righe CUP (max 90; 25.002 righe, 18.987 in
  eccesso): 5.944 hanno importi identici e 71 almeno un importo diverso (si usa il MAX
  per CIG). 1.500 CIG coprono più submisure e 1 CIG due procedure.
- `mart_sintesi` — 1 riga, **senza PK** (deroga: riga singola, non usare una misura come
  chiave). `n_gare` = CIG validi distinti (268.369), `n_cup` = 48.642 CUP distinti nelle
  righe con CIG valido; 131,47 mld complessivo, 107,92 mld aggiudicato (82,09%),
  date 1998-09-08 / 2026-11-12; righe clean 318.759 (287.356 con CIG, 27.676 assenti,
  3.727 non valide).
- `mart_serie_anno` — 23 anni (1998-2026), chiave `[anno]`, 268.317 gare (le 52 gare
  valide senza data restano in `mart_sintesi`, fuori dalla serie), 131,5 / 107,9 mld;
  `n_cup` = CUP distinti con CIG valido nell'anno (non additivo tra anni).
- `mart_submisura` — 188 righe, chiave `[codice_univoco_submisura]`, importi deduplicati
  per (submisura, CIG); 12 submisure hanno 0 gare valide. Somme: 270.129 gare, 153,8 /
  126,6 mld — **non additive tra righe**: i CIG multi-submisura sono ripetuti.
- `mart_procedura` — 46 righe, chiave `[descrizione_procedura_aggiudicazione]`, importi
  deduplicati per (procedura, CIG); 9 procedure con 0 gare valide; 268.370 gare e 107,9
  mld (1 CIG in due procedure, non additivo per quel caso).
- `mart_assenza_cig` — **nuovo**, 29 righe, chiave `[cig_stato, codice_motivo_assenza_cig]`:
  27.676 righe assenti (224,1 mld compl., 75,2 mld motivo `25` e 112,8 mld motivo `26`) e
  3.727 non valide (25,6 mld).
- **Cambi di contratto**: `n_gare` prima contava righe clean (318.759), ora i CIG validi
  distinti; `n_cig` rimosso (coincide con `n_gare`); `n_cup` è sui CIG validi ed è non
  additivo tra righe; le righe senza CIG valido escono dalle gare e stanno in
  `mart_assenza_cig`. Clean: `cig` non contiene più i valori scientifici (NULL), nuovo
  `cig_stato`. `mart_sintesi` senza PK tecnica. Test: `tests/test_mart_semantica.py`,
  `tests/test_clean_gare.py`.
