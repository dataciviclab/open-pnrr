# Note tecniche — pinqua

## Fonte

Compose mart-only sul PINQuA (PNRR **M5C2I2.3**): unisce i 4 support dataset locali `pnrr_progetti`, `pnrr_gare`, `pnrr_pagamenti`, `pnrr_indicatori_target` (repo `open-pnrr`) e i 3 support esterni `opencup_localizzazione` (repo `opere-pubbliche`), `anac_aggiudicazioni/mart_dettaglio` e `anac_stati_avanzamento/mart_cig_sal` (repo `appalti-pubblici`).
`years: [2026]` è l'anno sintetico del run; i dati sono snapshot.

## Grano e chiave

- `mart_pinqua_interventi` — `[cup, id_intervento]` (924 righe): finanziato, aggiudicato, pagato, stato e date per intervento.
- `mart_pinqua_comuni` — `[codice_comune]` (278 righe): interventi, CUP, quote di finanziamento per comune.
- `mart_pinqua_regioni` — `[regione]` (20 righe): interventi, comuni, CUP e quote per regione.
- `mart_pinqua_catena` — riga singola nazionale (909 CUP, 924 interventi): funnel finanziato → appaltato → pagato; nessuna chiave naturale (deroga esplicita: non usare una misura come PK).
- `mart_pinqua_gare` — `[cig]` (6.777 righe): importo PNRR e ANAC, ribasso, offerte, SAL e stato avanzamento.
- `mart_pinqua_fisico` — `[cup]` (841 righe): avanzamento fisico (alloggi ERP/ERS, studentati, mq di spazi pubblici).

## Qualità e caveat

- **Temporalità**: i 4 support PNRR dello stesso repo sono `type: dataset` e leggono l'`out/` del run corrente (il Makefile ordina i dataset prima del compose). I 3 support di altri repo (`opencup_localizzazione`, `anac_aggiudicazioni/mart_dettaglio`, `anac_stati_avanzamento/mart_cig_sal`) restano `type: external` (layer `mart` per ANAC) e leggono l'ultimo artifact pubblicato su GCS, allineandosi al ciclo successivo.
- **Join sul CUP**, non sul codice misura: la misura è `M5C2I2.3` in `pnrr_progetti` ma `M5C2I2.03.01` in `pnrr_gare` e `pnrr_pagamenti`.
- **CIG duplicati**: 190 CIG validi coprono più CUP/interventi con lo stesso importo (543 righe in eccesso, fino a 15 per CIG). `mart_pinqua_catena` separa `aggiudicato_cig` (un importo per CIG) da `aggiudicato_senza_cig`; sommare le righe di `pnrr_gare` gonfia il totale (95,4% invece di 85,5%). Dal clean 2026-12-21 le 135 righe PINQuA con CIG in notazione scientifica non sono più CIG validi e rientrano in `aggiudicato_senza_cig` (313 righe con CIG assente o non valido).
- **CIG non validi**: il clean di `pnrr_gare` espone `cig_stato` (`valido` / `assente` / `non_valido`) e azzera `cig` per i 3.727 CIG in notazione scientifica; PINQuA ne ha 135 righe (51,1 mln), che restano in `aggiudicato_senza_cig` perché non joinabili con ANAC.
- **CUP multi-comune**: 10 CUP su 909 insistono su più comuni (fino a 29); nei mart comunale e regionale i costi sono ripartiti in parti uguali.
- **ANAC vs PNRR**: gli importi ANAC e PNRR sullo stesso CIG non coincidono (quota PNRR vs importo del contratto) e non vanno sommati; sui 4.290 CIG con importo in entrambe +0,2% (2.152,2 vs 2.148,7 mln). Il SAL copre 849 CIG su 6.777 (12,5%), con 41 CIG con almeno un SAL in ritardo (126 SAL in ritardo). `importo_sal` nella fonte è cumulativo: il mart usa `SUM(importo_quota)` da `mart_cig_sal`, non la somma di `importo_sal` (sui CIG PINQuA, run 2026-12-21: 795,1 mln).
- Il compose non ha raw/clean: la readiness è strutturalmente incompleta (i check raw/clean non si applicano).
