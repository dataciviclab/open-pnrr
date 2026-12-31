# Note tecniche — pnrr-progetti

## Fonte

**Italia Domani** (MEF / SoGeI)
- Landing page: https://www.italiadomani.gov.it/content/sogei-ng/it/it/catalogo-open-data/Progetti_del_PNRR.html
- URL diretto CSV: https://www.italiadomani.gov.it/content/dam/sogei-ng/opendata_giugno26/PNRR_Progetti.csv
- Licenza: da verificare (dati pubblici)

## Download

Il server AEM/Akamai richiede UA browser e, in CI, il fallback proxy.
- `dataset.yml` con `type: http_file` + `client.user_agent` browser.
- In CI: `BLOCKED_SOURCE_PROXY` per il fallback proxy.
- `clean.read.decimal: ","` — gli importi sono in formato italiano (virgola decimale).

## Schema clean (63 colonne)

63 colonne, tutte mappate da nomi raw con spazi a nomi normalizzati lowercase_underscore.

### Classificazione
- `programma` — Programma (es. "PNRR")
- `missione` — Codice missione (M1-M7)
- `descrizione_missione` — Nome missione
- `componente` — Codice componente
- `descrizione_componente` — Nome componente
- `id_misura` — ID misura
- `codice_univoco_misura` — Codice univoco misura
- `descrizione_misura` — Nome misura
- `id_submisura` — ID sottomisura
- `codice_cid` — Codice CID
- `codice_univoco_submisura` — Codice univoco sottomisura
- `descrizione_submisura` — Nome sottomisura

### Amministrazione
- `amministrazione_titolare` — Amministrazione titolare (es. "PCM - DIPARTIM. TRASFORMAZIONE DIGITALE")
- `codice_procedura_attivazione` — Codice procedura attivazione
- `titolo_procedura` — Titolo procedura
- `tipologia_procedura_attivazione` — Tipo procedura

### CUP
- `cup` — Codice Unico Progetto (chiave join)
- `codice_locale_progetto` — Codice locale
- `stato_cup` — Stato CUP
- `cup_codice_natura`, `cup_descrizione_natura` — Natura CUP (es. "02: ACQUISTO O REALIZZAZIONE DI SERVIZI")
- `cup_codice_tipologia`, `cup_descrizione_tipologia` — Tipologia
- `cup_codice_settore`, `cup_descrizione_settore` — Settore
- `cup_codice_sottosettore`, `cup_descrizione_sottosettore` — Sottosettore
- `cup_codice_categoria`, `cup_descrizione_categoria` — Categoria

### Progetto
- `titolo_progetto`, `sintesi_progetto` — Descrizione
- `descrizione_tipo_aiuto` — Tipo aiuto (es. "INTERVENTO CHE NON COSTITUISCE AIUTO DI STATO")

### Finanziamenti (14 colonne, DOUBLE)
- `fin_stato` — Finanziamento Stato
- `fin_stato_bilancio` — Finanziamento Stato - Bilancio
- `fin_stato_foi` — Finanziamento Stato - FOI
- `fin_fpop` — Finanziamento FPOP
- `fin_ue` — Finanziamento UE (diverso da PNRR)
- `fin_regione`, `fin_provincia`, `fin_comune` — Enti territoriali
- `fin_altro_pubblico` — Altro pubblico
- `fin_privato` — Privato
- `fin_da_reperire` — Da reperire
- **`fin_pnrr`** — **Finanziamento PNRR** (quota principale)
- `fin_pnc` — Finanziamento PNC
- `altri_fondi` — Altri fondi
- `fin_totale` — Finanziamento totale
- `fin_totale_pubblico` — Totale pubblico
- `fin_totale_pubblico_netto` — Totale pubblico netto

### Soggetto attuatore
- `soggetto_attuatore` — Denominazione
- `cf_soggetto_attuatore` — Codice fiscale

### Tempi
- `flag_progetti_in_essere` — Flag progetti in essere
- `data_inizio_prevista`, `data_inizio_effettiva` — Date inizio
- `data_fine_prevista`, `data_fine_effettiva` — Date fine
- `data_estrazione` — Data estrazione dato
- `data_ultima_validazione` — Data ultima validazione
- `esito_validazione` — Esito

### Stato
- `codice_fase_iter`, `descrizione_fase_iter` — Fase iter progetto
- `stato_fase_iter` — Stato fase
- `stato_avanzamento` — Stato avanzamento (es. "Concluso", "In corso")

## Volumi (dati estratti 2026-08-05)

| Metrica | Valore |
|---|---|
| Righe | 291.398 |
| Progetti unici (CUP) | 285.994 |
| Missioni | 7 |
| Finanziamento PNRR | €144,0 mld |
| Finanziamento complessivo | €206,9 mld |
| Dim. raw | ~317 MB |

## Qualità dati

- Alcune righe CSV hanno quoting problems (gestito con `ignore_errors: true`)
- Finanziamenti: molte colonne sono 0 (non tutte le fonti sono compilate per ogni CUP)
- `data_fine_validita`: VARCHAR perché contiene stringhe non date (es. "non definita" o "31/12/9999")
- `cf_soggetto_attuatore`: alcuni vuoti o placeholder

## Join keys

- `cup` → join con `opencoesione_progetti`, `anac_bandi_gara` (CUP/CIG indiretto), BdAP MOP
- `cf_soggetto_attuatore` → join con `bdap_anagrafe_enti`

## Chiave clean

- Chiave naturale: `[cup, codice_locale_progetto, codice_procedura_attivazione]`, verificata unica su 291.398 righe (0 duplicati). I CUP unici sono 285.994: un CUP può avere più righe (più procedimenti/submisure).

## Cross-dataset

| Dataset | Chiave | Domanda |
|---|---|---|
| `anac_bandi_gara` | CUP (via `cui_programma`) | I progetti PNRR diventano gare? |
| `opencoesione_progetti` | CUP | Doppio finanziamento? |
| `bdap_anagrafe_enti` | CF | Chi sono i soggetti attuatori? |

## Allineamento standard mart (2026-12-21, review PR #28)

Verifica sul clean locale (291.398 righe, 285.994 CUP distinti; `out/data/`).
Un progetto = riga clean (`cup` + `codice_locale_progetto`, unico su questo
snapshot); un CUP può avere più progetti (fino a 1.163 righe in un caso).

- `mart_missione` — 17 righe, chiave `[missione, descrizione_missione, componente, descrizione_componente]`; `n_progetti` = righe (291.398), `n_cup` = CUP distinti. Somme: 171,32 mld PNRR. `n_cup` **non è additivo** tra righe: 285.999 CUP per missione vs 285.994 distinti (5 CUP in più componenti).
- `mart_stato_avanzamento` — 5 righe, chiave `[stato_avanzamento]`; `n_progetti` = righe (In Corso 169.179, Concluso 122.199, Da Attivare 18) e `n_cup` (166.193 In Corso, 119.968 Concluso). `pct_fin_pnrr` è la quota del finanziamento PNRR per stato. Nota: `N/A` e `N/A2` (1 riga/progetto ciascuna, 13,4 e 13,95 mld) sono valori della fonte, non normalizzati.
- `mart_composizione_fase_iter` — **nuovo**: 26 righe, chiave `[fase_iter]`, `n_progetti`, `n_cup`, `tot_fin_pnrr`, `tot_fin_totale`, `quota_pct` sul numero di progetti. Clean: spazi doppi collassati (`ESECUZIONE INVESTIMENTI`); etichetta della fonte `Fase non disponibile` e valori vuoti/NULL → `NON DISPONIBILE` (11.675 progetti, 4,01%, 31,55 mld). Fasi top: COLLAUDO 34,95%, VERIFICA DI CONFORMITÀ/REGOLARE ESECUZIONE 23,41%, ESECUZIONE INVESTIMENTI 20,72%.
- `mart_sintesi` — **nuovo** (KPI, riga singola, **senza PK**: deroga esplicita, non usare una misura come chiave): 291.398 progetti, 285.994 CUP, 171,32 mld PNRR, 234,18 mld totale.
- **Cambi di contratto**: `n_progetti` prima era `COUNT(DISTINCT cup)` in `mart_missione`/`mart_stato_avanzamento`, ora conta le righe clean (CUP + codice_locale_progetto); `n_cup` è nuovo e non additivo. Dashboard in repo allineata a `COUNT(*)`. Test: `tests/test_mart_semantica.py`.

## Dashboard MART-first (2026-12-31)

- Aggiunti `mart_missione_sintesi` (grano `missione × descrizione_missione`, con `n_soggetti_attuatori`), `mart_stato_missione` (grano `missione × stato_avanzamento`) e `mart_scadenze` (record-level dei progetti con `data_fine_prevista`, 238.064 righe).
- `mart_missione` espone `n_conclusi` per componente; `mart_missione`/`mart_stato_missione`/`mart_missione_sintesi` alimentano le pagine 01 e 03.
- `required_tables` allineato a tutte le tabelle dichiarate (aggiunto `mart_stato_avanzamento`).
