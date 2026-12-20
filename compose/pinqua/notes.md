# Note tecniche — pinqua

## Fonte

Compose mart-only sul PINQuA (PNRR **M5C2I2.3**): unisce i 4 support dataset locali `pnrr_progetti`, `pnrr_gare`, `pnrr_pagamenti`, `pnrr_indicatori_target` (repo `open-pnrr`) e i 3 support esterni `opencup_localizzazione` (repo `opere-pubbliche`), `anac_aggiudicazioni/mart_dettaglio` e `anac_stati_avanzamento/mart_cig_sal` (repo `appalti-pubblici`).
`years: [2026]` è l'anno sintetico del run; i dati sono snapshot.

## Grano e chiave

- `mart_pinqua_interventi` — `[cup, id_intervento]` (924 righe): finanziato, aggiudicato, pagato, stato e date per intervento.
- `mart_pinqua_comuni` — `[codice_comune]` (278 righe): interventi, CUP, quote di finanziamento per comune.
- `mart_pinqua_regioni` — `[regione]` (20 righe): interventi, comuni, CUP e quote per regione.
- `mart_pinqua_catena` — riga singola nazionale (909 CUP, 924 interventi): funnel finanziato → appaltato → pagato; chiave tecnica `[cup]` (conteggio CUP distinti).
- `mart_pinqua_gare` — `[cig]` (5.851 righe): importo PNRR e ANAC, ribasso, offerte, SAL e stato avanzamento.
- `mart_pinqua_fisico` — `[cup]` (841 righe): avanzamento fisico (alloggi ERP/ERS, studentati, mq di spazi pubblici).

## Qualità e caveat

- **Temporalità**: i 4 support PNRR dello stesso repo sono `type: dataset` e leggono l'`out/` del run corrente (il Makefile ordina i dataset prima del compose). I 3 support di altri repo (`opencup_localizzazione`, `anac_aggiudicazioni/mart_dettaglio`, `anac_stati_avanzamento/mart_cig_sal`) restano `type: external` (layer `mart` per ANAC) e leggono l'ultimo artifact pubblicato su GCS, allineandosi al ciclo successivo.
- **Join sul CUP**, non sul codice misura: la misura è `M5C2I2.3` in `pnrr_progetti` ma `M5C2I2.03.01` in `pnrr_gare` e `pnrr_pagamenti`.
- **CIG duplicati**: 157 CIG coprono più CUP/interventi con lo stesso importo. `mart_pinqua_catena` separa `aggiudicato_cig` (un importo per CIG) da `aggiudicato_senza_cig`; sommare le righe di `pnrr_gare` gonfia il totale (99,4% invece di 82,4%).
- **CUP multi-comune**: 10 CUP su 909 insistono su più comuni (fino a 29); nei mart comunale e regionale i costi sono ripartiti in parti uguali.
- **ANAC vs PNRR**: gli importi ANAC e PNRR sullo stesso CIG non coincidono (quota PNRR vs importo del contratto) e non vanno sommati; il SAL copre 805 CIG su 5.851 (13,8%), con 38 CIG con almeno un SAL in ritardo (113 SAL in ritardo). `importo_sal` nella fonte è cumulativo: il mart usa `SUM(importo_quota)` da `mart_cig_sal`, non la somma di `importo_sal` (sui CIG PINQuA, dati GCS correnti: 763.203.151 € contro 3.140.662.469 €).
- Il compose non ha raw/clean: la readiness è strutturalmente incompleta (i check raw/clean non si applicano).
