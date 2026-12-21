# PNRR Gare — Italia Domani

Le gare d'appalto dei progetti PNRR pubblicate da Italia Domani (fonte ReGiS): per ogni gara il collegamento **CUP → CIG**, gli importi complessivo e di aggiudicazione, la procedura, la modalità di realizzazione e l'oggetto del contratto.

Fonte aggiornata dalla release di dicembre 2026 (Last-Modified 17/12/2026): il clean legge con `all_varchar` e normalizza con le macro del toolkit (`normalize_string`, `normalize_italian_number`); la riga finale malformata senza CUP viene scartata. I CIG in notazione scientifica (3.727 righe) non sono recuperabili: `cig` è NULL e `cig_stato = 'non_valido'`; le assenze per legge hanno `cig_stato = 'assente'`. I conteggi e i totali correnti sono quelli dell'ultimo run.

## Dati (21 colonne clean)

- **Chiavi di join**: `cup` (→ `pnrr_progetti`, `anac_cup`, OpenCoesione), `cig` (→ ANAC)
- **Classificazione**: `codice_univoco_submisura`, `descrizione_submisura`
- **Gara**: procedura di aggiudicazione, modalità realizzazione, oggetto principale, oggetto gara
- **Importi**: `importo_complessivo_gara`, `importo_aggiudicazione`
- **Date**: pubblicazione CIG, aggiudicazione definitiva, estrazione
- **CIG**: `cig`, `cig_stato` (`valido` / `assente` / `non_valido` per CIG in notazione scientifica), `cig_accordo_quadro`, codice/descrizione motivo assenza CIG

## Fonte

**Italia Domani** — MEF / SoGeI (fonte ReGiS)
URL: https://www.italiadomani.gov.it/content/dam/sogei-ng/opendata/PNRR_Gare.csv
Dimensione: ~106-111 MB, CSV `;` UTF-8 con BOM, importi in formato italiano (virgola decimale), date DD/MM/YYYY.

**Accesso**: `http_file` (toolkit) con UA browser; in CI fallback proxy
`BLOCKED_SOURCE_PROXY` per il filtro AEM/Akamai.

## Issue

#517 — Intake PNRR Gare (aperta, non lavorata)

## Mart

| Tabella | Grano | Contenuto |
|---|---|---|
| `mart_submisura` | submisura | n gare (CIG validi distinti), CUP, importi deduplicati per CIG |
| `mart_procedura` | procedura | n gare, importo per tipo procedura |
| `mart_serie_anno` | anno | gare, CUP, importi e % aggiudicazione per anno di pubblicazione |
| `mart_sintesi` | nazionale | KPI gare (CIG validi distinti) e conteggio righe senza CIG valido |
| `mart_assenza_cig` | stato × motivo assenza | righe senza CIG valido (assenze per legge e CIG non validi) |
