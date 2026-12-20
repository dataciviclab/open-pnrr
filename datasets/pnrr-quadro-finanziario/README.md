# PNRR Quadro Finanziario

Anagrafica delle misure e submisure del PNRR con importi di programmazione: importo totale per ogni unità di riferimento.

**302 righe clean** (303 righe raw, una vuota), **€194,4 mld totali** (release dicembre 2026, v13). La fonte ha rimosso le colonne `Importo Progetti in essere` e `Importo Progetti nuovi`: la ripartizione non è più disponibile. Clean con lettura `all_varchar` + macro `normalize_string`/`normalize_italian_number`.

## Dati

17 colonne:
- **Programma**: PNRR
- **Classificazione**: missione (7), componente, misura, submisura, CID
- **Tipo**: livello (Intervento), investimento/riforma, prestito/sovvenzione
- **Amministrazione**: titolare
- **Importi**: totale (€)

## Fonte

**Italia Domani** — MEF / SoGeI
URL: https://www.italiadomani.gov.it/content/dam/sogei-ng/opendata/OpenData_PNRR_QuadroFinProgrammazione.csv
Dimensione file: ~114 KB
Download: `http_file` (toolkit; UA browser + proxy fallback in CI)

## Mart

| Tabella | Grano | Contenuto |
|---|---|---|
| `mart_per_missione` | missione | n submisure, importo totale per missione |
| `mart_sintesi` | globale | sintesi finanziaria complessiva del PNRR |
