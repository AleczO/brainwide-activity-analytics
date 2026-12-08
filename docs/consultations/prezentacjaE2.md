# Prezentacja – Etap II: Ekstrakcja, czyszczenie i warstwa Silver

Projekt: `brainwide-activity-analytics`
Przedmiot: Systemy Business Intelligence – projekt
Czas prezentacji: 15–20 minut 

---

## 1. Przypomnienie kontekstu i architektura (Etap II)

### Źródła danych (z Etapu I)
- **IBL Brain-Wide Map (wydanie 2025)** – dostęp przez **ONE API** (format ALF: `.npy`, `.pqt`, `.csv`, metadane JSON); zamrożone wydanie obejmujące 480 sesji i 699 sond (przypięta rewizja spike sortingu `pykilosort`: `2024-05-06`).
- **Blue Brain Cell Atlas (Erö et al., 2018)** – dwa statyczne pliki tabelaryczne **`.csv`** (liczby i gęstości typów komórek [mm⁻³] w 955 regionach atlasu Allen CCF, ten sam gatunek i szczep myszy: *Mus musculus* C57BL/6J).

### Przepływ danych (architektura medalionu: Staging → Bronze → Silver)

```text
IBL Brain-Wide Map (ONE API) ──> Staging (data/raw/*.parquet) ──> Bronze (DuckDB: bronze.*) ──┐
                                                                                              ├──> Silver & Kwarantanna (DuckDB: silver.*)
Blue Brain Cell Atlas (.csv) ───────────────────────────────────> Bronze (DuckDB: bronze.*) ──┘      [dbt build + 51 testów jakości]

                                          Orkiestracja całości: Dagster (bronze_to_silver_job)
```

### Stos technologiczny i trwałe repozytorium (zakres Etapu II)
- **Ekstrakcja:** Python (`ONE-api`, `iblatlas`, `pandas`, `pyarrow`) – moduły w `src/ingestion/`.
- **Trwałe repozytorium:**
  - pliki lokalne **Apache Parquet / CSV** w `data/raw/` (cache uniezależniający potok od serwera IBL),
  - plikowa baza kolumnowa **DuckDB** (`data/warehouse.duckdb`) ze schematami `bronze` i `silver` – zachowuje stan między uruchomieniami.
- **Transformacje i kontrola jakości:** **dbt** (`dbt-duckdb`) – 8 modeli SQL materializowanych jako tabele + 51 automatycznych testów jakości (`dbt build`).
- **Orkiestracja:** **Dagster** (`src/orchestration/definitions.py`) z integracją `dagster-dbt` i lokalnym UI (`dagster dev`, http://localhost:3000).

### Struktura warstwy Bronze (Raw + metadane techniczne)
Każda tabela w schemacie `bronze.*` przechowuje wierną kopię surowych rekordów (bez usuwania błędów) oraz 3 kolumny techniczne:
- `_loaded_at` – znacznik czasu załadowania (UTC `TIMESTAMPTZ`),
- `_run_id` – identyfikator paczki/uruchomienia potoku (przekazywany z Dagstera),
- `_source_file` – ścieżka względna pliku źródłowego.

Tabele w `bronze`: `sessions` (480), `probes` (699), `trials` (8 241), `units` (18 802), `cell_atlas_counts` (955), `cell_atlas_densities` (955), `download_log` (38).

---

## 2. Strategia ładowania przyrostowego (Incremental Load) i idempotentność

Ponieważ wydanie IBL Brain-Wide Map 2025 jest zamrożone, **jednostką przyrostu jest sesja nagraniowa (`eid`)**, a nie bieżąca data.

### Jak działa ładowanie przyrostowe (2 poziomy)
1. **Poziom ekstrakcji (`src/ingestion/ingest.py`):**
   - `metadata.select_sessions(sessions, n_sessions, seed=0)` wybiera sesje deterministycznie po równo z 12 laboratoriów – zwiększenie `n_sessions` (np. `13 → 14`) zawsze zachowuje wcześniejsze sesje i dokłada dokładnie nowe `eid`.
   - Dla każdej sesji sprawdzane jest istnienie pliku `data/raw/trials/<eid>.parquet` oraz `clusters/<eid>_<probe>.parquet` – istniejące pliki są pomijane (`status = skipped`), a każda próba trafia do audytu `download_log.csv`.
2. **Poziom Bronze (`src/ingestion/bronze.py`):**
   - **Watermarking po `_source_file`:** przed ładowaniem potok odpytuje `SELECT DISTINCT _source_file FROM bronze.trials` (i `bronze.units`). Już załadowane pliki są pomijane.

### Jak zapewniona jest idempotentność
- Ponowne uruchomienie tego samego przebiegu (np. `n_sessions = 13`) kończy się wynikiem `files_loaded = 0, files_skipped = 13` – **zero duplikatów**.
- W trybie wymuszonego przeładowania (`overwrite = True`) kod wykonuje `DELETE FROM bronze.<table> WHERE _source_file = ?` + `INSERT INTO ... BY NAME` wewnątrz jednej **transakcji SQL** (`BEGIN TRANSACTION` / `COMMIT` / `ROLLBACK`).
- Dodatkowo każdy model w `dbt` zawiera deduplikację `QUALIFY ROW_NUMBER() OVER (PARTITION BY <klucz> ORDER BY _loaded_at DESC) = 1`.

---

## 3. Reguły jakości, czyszczenie, kwarantanna i transformacje

### Od problemów z Etapu I do konkretnych reguł w Silver (`dbt/models/silver/`)

| Problem wykryty w Etapie I | Implementacja w warstwie Silver / Kwarantannie | Efekt na próbie 13 sesji (480 w katalogu) |
| --- | --- | --- |
| 21 sesji bez tabeli prób / bez sond oraz 62 sesje z QC kółka `CRITICAL` | Rozdział `bronze.sessions` → `silver_sessions` vs `quarantine_sessions` z powodem (`quarantine_reason`) | **397** w `silver_sessions`, **83** w `quarantine_sessions` (62 `critical_wheel_qc`, 21 `missing_trials_table; no_sorted_probes`) |
| 1 próba (`danlab`) z odpowiedzią po informacji zwrotnej (`response_times > feedback_times`) | Rozdział `bronze.trials` → `silver_trials` vs `quarantine_trials` | **8 240** w `silver_trials`, **1** w `quarantine_trials` (`7bee9f09-..._218`, powód: `response_after_feedback`) |
| Brak `firstMovement_times` (1,08%) oraz ruch przed bodźcem | Normalizacja `NaN` → `NULL`; zachowanie próby z flagami `is_missing_movement` i `is_early_movement` | Zachowana informacja analityczna bez utraty prób |
| Rozdzielony kontrast (`contrastLeft` / `contrastRight`) i kody liczbowe (`-1 / 0 / 1`) | Standaryzacja do `stim_side` (`left`/`right`), `contrast`, `block_type`, `choice_label`, `outcome` | Spójny, czytelny schemat pod warstwę Gold |
| Tylko 13,4% jednostek ma `label = 1`; 3,8% w `root`/`void` | Zachowanie wszystkich 18 802 jednostek w `silver_units` + flagi `is_good_unit` i `is_unassigned_region` | Możliwość filtrowania w Gold i liczenia jakości w raportach |
| Integracja z Blue Brain Cell Atlas (różne wersje CCFv3) | `silver_cell_atlas` (955 regionów + `inhibitory_neuron_share`) łączony z `silver_regions` po nazwie Allen CCF | **117 / 141 regionów (83,0%)** z dokładnym dopasowaniem; pozostałe (głównie `void`, komory i istota biała) oznaczone `has_cell_atlas_match = false` |

### Bramki jakości (Data Quality Gates – 51 testów dbt)
- **Testy schematu (`dbt/models/silver/schema.yml`):**
  - `unique` i `not_null` na wszystkich kluczach głównych (`session_id`, `probe_id`, `trial_key`, `unit_id`, `region_id`, `region_name_key`),
  - `accepted_values` na dziedzinach `silver_trials` (`stim_side`, `contrast`, `probability_left`, `choice_code`, `feedback_code`, `outcome`),
  - `relationships` (integralność referencyjna): `silver_units.probe_id → silver_probes` oraz `silver_units.region_id → silver_regions`.
- **Własne testy SQL (`dbt/tests/`):**
  - `assert_units_depth_in_range.sql` – głębokość każdej jednostki mieści się w długości sondy Neuropixels 1.0 (`0–3840 µm`),
  - `assert_trials_reconciliation.sql` – pełne uzgodnienie: `COUNT(bronze.trials) == COUNT(silver_trials) + COUNT(quarantine_trials)` (żaden rekord nie ginie bez śladu).

---

## 4. Automatyzacja i orkiestracja potoku (Dagster)

- **Graf zależności (DAG):** dwie niezależne gałęzie źródeł spięte w jednym grafie:
  - Gałąź IBL: `ibl_release_metadata → extracted_sessions → bronze/{sessions, probes, trials, units}`
  - Gałąź Cell Atlas: `bronze/{cell_atlas_counts, cell_atlas_densities} → silver_cell_atlas`
  - Warstwa Silver (`dbt`): `silver_sessions`, `quarantine_sessions`, `silver_probes`, `silver_trials`, `quarantine_trials`, `silver_units`, `silver_regions` (połączenie obu gałęzi).
- **Job wykonawczy:** `bronze_to_silver_job` uruchamia cały łańcuch od ekstrakcji po 51 testów jakości dbt (raportowanych w UI jako *Asset Checks*).
- **Obsługa błędów i niezawodność:**
  - Polityka ponawiania `RetryPolicy(max_retries=2, delay=5)` na krokach ekstrakcji i ładowania Bronze.
  - Izolacja błędów pobierania pojedynczych sesji w `ingest.py` (błąd HTTP nie przerywa partii, trafia do `download_log.csv`).
  - Pełne logowanie kroków i metryk wykonania (`files_loaded`, `files_skipped`, `total_rows`) w Dagster UI.
- **Harmonogram i alertowanie:**
  - Z uwagi na zamrożony charakter wydania IBL 2025 potok uruchamiany jest **na żądanie** (w Launchpadzie z parametrem `n_sessions`). W Dagsterze zdefiniowano dodatkowo `weekly_sync_schedule` (`0 6 * * 1`, domyślnie w stanie `STOPPED`) – gotowy do włączenia, gdyby pojawiły się kolejne rewizje danych.
  - Sensor `pipeline_failure_alert_sensor` (`@run_failure_sensor`) monitoruje `bronze_to_silver_job` i rejestruje ustrukturyzowany alert (`[ALERT]`) w przypadku awarii dowolnego kroku lub bramki jakości.

---

## 5. Live Demo (Prezentacja działania)

W ramach demonstracji na żywo prezentowany jest pełny, zautomatyzowany przepływ danych w środowisku lokalnym (Dagster UI pod adresem `http://localhost:3000` oraz trwały magazyn `data/warehouse.duckdb`):

1. **Przegląd grafu zależności (Global Asset Lineage):** przedstawienie trzech warstw (`staging → bronze → silver`), połączenia dwóch niezależnych źródeł danych (IBL Brain-Wide Map oraz Blue Brain Cell Atlas) w tabeli `silver_regions`, a także konfiguracji harmonogramu (`weekly_sync_schedule`) i sensora alertowania (`pipeline_failure_alert_sensor`).
2. **Przyrostowe uruchomienie nowej paczki danych (`bronze_to_silver_job`):** uruchomienie potoku z parametrami `offline_only: false` oraz zwiększoną liczbą sesji (`n_sessions: 14`). W logach przebiegu widoczne jest pominięcie 13 wcześniej pobranych sesji (`skipped`), pobranie wyłącznie 1 nowej sesji, przyrostowe doładowanie nowych plików do `bronze.trials` i `bronze.units`, przebudowa 8 tabel w schemacie `silver` oraz przejście 51/51 testów jakości dbt (*Asset Checks*).
3. **Weryfikacja idempotentności:** ponowne uruchomienie potoku dla tej samej liczby sesji skutkuje pominięciem wszystkich załadowanych plików (`files_loaded = 0`) i niezmienioną liczbą rekordów w warstwie Bronze oraz Silver.
4. **Weryfikacja rekordów w bazie DuckDB:** podgląd zawartości tabel w `data/warehouse.duckdb` – porównanie liczebności między `bronze.*` a `silver.*`, prezentacja wyizolowanych anomalii w `silver.quarantine_trials` (`response_after_feedback`) i `silver.quarantine_sessions` (`critical_wheel_qc`, `missing_trials_table; no_sorted_probes`) oraz przykładowych regionów w `silver.silver_regions` wzbogaconych o gęstość neuronów i udział neuronów hamujących z Blue Brain Cell Atlas.
