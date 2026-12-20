# PNRR Pagamenti — Italia Domani

I pagamenti registrati per i progetti PNRR (fonte ReGiS): per ogni progetto (CUP/CLP) il finanziamento totale e PNRR, i pagamenti effettivi (totale, quota PNRR e riparto per fonte) e la data di estrazione.

**445.914 righe** (run 2026-12-20; la release del 17/12/2026 ha aggiornato il file sorgente). I totali aggiornati sono in `mart_sintesi`.

## Dati (23 colonne clean)

- **Chiavi di join**: `cup`, `codice_locale_progetto` (→ `pnrr_progetti`)
- **Classificazione**: `codice_univoco_submisura`, `descrizione_submisura`
- **Finanziamenti**: totale, quota PNRR
- **Pagamenti**: totale, quota PNRR, e riparto per 14 fonti (Stato, Bilancio, FOI, FPOP, UE, Regione, Provincia, Comune, Altro Pubblico, Privato, da Reperire, PNC, Altri Fondi)
- **Data**: estrazione

## Fonte

**Italia Domani** — MEF / SoGeI (fonte ReGiS)
URL: https://www.italiadomani.gov.it/content/dam/sogei-ng/opendata/PNRR_Pagamenti_di_Progetto.csv
Dimensione: ~40 MB, CSV `;` UTF-8 con BOM, importi in formato italiano (virgola decimale), date DD/MM/YYYY.

**Accesso**: `http_file` (toolkit) con UA browser; in CI fallback proxy
`BLOCKED_SOURCE_PROXY`. Il preflight usa il Range GET se HEAD risponde 404.

## Mart

| Tabella | Grano | Contenuto |
|---|---|---|
| `mart_submisura` | submisura | n progetti, finanziamenti, pagamenti e **tasso di assorbimento PNRR** per submisura |
| `mart_sintesi` | nazionale (1 riga) | totali finanziamenti/pagamenti e tasso di assorbimento complessivo |
