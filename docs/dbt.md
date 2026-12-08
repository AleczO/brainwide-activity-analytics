# Dokumentacja warstwy dbt (Silver, Kwarantanna i testy jakości)

Projekt dbt znajduje się w katalogu `dbt/` i działa bezpośrednio na lokalnej bazie kolumnowej **DuckDB** (`data/warehouse.duckdb`). Odpowiada za przekształcenie surowych tabel ze schematu `bronze.*` w oczyszczone, ustandaryzowane tabele schematu `silver.*` oraz automatyczną walidację jakości danych.

---

## 1. Jak działa dbt w tym projekcie?

- Każdy plik `.sql` w `dbt/models/silver/` zawiera zapytanie `SELECT` czytające z tabel źródłowych zadeklarowanych w `dbt/models/bronze/sources.yml`.
- Dzięki ustawieniu `+materialized: table` w `dbt/dbt_project.yml` każde zapytanie tworzy **fizyczną tabelę** w schemacie `silver` w `data/warehouse.duckdb`.
- Dane w `bronze.*` **nigdy nie są modyfikowane ani usuwane** — stanowią niezmienną, surową kopię z metadanymi `_loaded_at`, `_run_id`, `_source_file`.
- W `dbt` warstwa Silver jest uruchamiana zarówno ręcznie z CLI (`dbt build`), jak i automatycznie jako krok końcowy w Dagsterze (`bronze_to_silver_job`).

---

## 2. Modele w warstwie Silver

| Tabela (`silver.*`) | Źródło (`bronze.*`) | Co robi model? |
| --- | --- | --- |
| `silver_sessions` | `bronze.sessions` | Deduplikacja po `eid`, standaryzacja typów; zachowuje wyłącznie sesje z tabelą prób, co najmniej jedną sondą i bez błędów QC `CRITICAL`. |
| `quarantine_sessions` | `bronze.sessions` | Sesje odrzucone z `silver_sessions` wraz z powodem w kolumnie `quarantine_reason`. |
| `silver_probes` | `bronze.probes` | Deduplikacja po `(eid, probe)`, klucz `probe_id`, ustandaryzowane typy i przypisana rewizja spike sortingu (`2024-05-06`). |
| `silver_trials` | `bronze.trials` | Zamiana IEEE `NaN` → SQL `NULL`, deduplikacja, połączenie `contrastLeft`/`contrastRight` w parę `stim_side` + `contrast`, etykiety (`choice_label`, `outcome`, `block_type`), flagi `is_missing_movement` i `is_early_movement`; tylko próby poprawne logicznie i dziedzinowo. |
| `quarantine_trials` | `bronze.trials` | Próby naruszające reguły dziedziny lub kolejności zdarzeń wraz z powodem w kolumnie `quarantine_reason`. |
| `silver_units` | `bronze.units` | Zamiana `NaN` → `NULL`, deduplikacja po `uuid`, zachowanie wszystkich jednostek z jawnymi flagami `is_good_unit` (`quality_label = 1.0`) oraz `is_unassigned_region` (`root` / `void`). |
| `silver_cell_atlas` | `bronze.cell_atlas_counts`, `bronze.cell_atlas_densities` | Łączy liczby i gęstości komórek [mm⁻³] z Blue Brain Cell Atlas (Erö et al., 2018) dla 955 regionów oraz wylicza `inhibitory_neuron_share`. |
| `silver_regions` | `bronze.units`, `silver_cell_atlas` | Tabela słownikowa (*master data*) unikalnych regionów Allen CCF z parcelacjami `Beryl`/`Cosmos`, wzbogacona o gęstości i liczebności komórek z Cell Atlas (`has_cell_atlas_match`). |

---

## 3. Jak działa kwarantanna?

Kwarantanna to osobne tabele SQL (`silver.quarantine_trials`, `silver.quarantine_sessions`), do których trafiają rekordy łamiące reguły spójności — zamiast cichego usuwania lub zatrzymywania całego potoku. Każdy wiersz ma kolumnę `quarantine_reason` (sklejaną przez `concat_ws('; ', ...)`) oraz metadane `_loaded_at` i `_run_id`.

### Co wpada do kwarantanny?
- **`quarantine_sessions`:**
  - `missing_trials_table` – sesja nie posiada tabeli prób,
  - `no_sorted_probes` – sesja nie ma żadnej posortowanej sondy,
  - `critical_wheel_qc` – dane z kółka oznaczone statusem `CRITICAL`.
- **`quarantine_trials`:**
  - `invalid_contrast_pair` – oba kontrasty puste lub oba wypełnione jednocześnie,
  - `non_positive_duration` – czas trwania próby `<= 0`,
  - `invalid_choice` / `invalid_feedback` / `invalid_probability_left` / `invalid_contrast_value` – brak wartości lub wartość spoza dziedziny zadania,
  - `stim_after_response` / `movement_after_response` / `response_after_feedback` / `feedback_after_stim_off` – naruszenie kolejności czasowej zdarzeń.

### Co NIE wpada do kwarantanny?
- Puste `firstMovement_times` (mysz się nie poruszyła) → zostaje w `silver_trials` jako `NULL` + `is_missing_movement = true`.
- Ruch przed bodźcem (`firstMovement_times < stimOn_times`) → poprawne zachowanie zwierzęcia (`is_early_movement = true`).
- Puste pomocnicze metryki jakości jednostek (`drift`, `min_contamination`, `missed_spikes_est`) → zostają jako `NULL` w `silver_units`.
- Jednostki z `label < 1` lub w `root`/`void` → zostają w `silver_units` z odpowiednimi flagami, aby raporty jakości mogły je zliczać.

---

## 4. Automatyczne testy jakości (51 testów dbt)

Zdefiniowane w `dbt/models/silver/schema.yml` oraz `dbt/tests/`:

1. **Testy schematu i kluczy (`schema.yml`):**
   - `unique` i `not_null` na kluczach głównych (`session_id`, `probe_id`, `trial_key`, `unit_id`, `region_id`),
   - `accepted_values` na dziedzinach w `silver_trials` (`stim_side`, `contrast`, `probability_left`, `choice_code`, `feedback_code`, `outcome`),
   - `relationships` (integralność referencyjna): `silver_units.probe_id → silver_probes.probe_id` oraz `silver_units.region_id → silver_regions.region_id`.
2. **Własne testy SQL (`dbt/tests/`):**
   - `assert_units_depth_in_range.sql` – weryfikuje, że głębokość każdej jednostki w `silver_units` mieści się w długości sondy Neuropixels 1.0 (`0–3840 µm`).
   - `assert_trials_reconciliation.sql` – gwarantuje pełne uzgodnienie rekordów: `COUNT(bronze.trials) == COUNT(silver_trials) + COUNT(quarantine_trials)` (żaden rekord nie ginie bez śladu).

---

## 5. Przydatne komendy

W środowisku `conda activate analytics` (z katalogu głównego repozytorium):

```bash
# Zbudowanie wszystkich modeli Silver/Quarantine i uruchomienie 51 testów jakości:
dbt build --project-dir dbt --profiles-dir dbt

# Tylko testy jakości (bez przebudowy tabel):
dbt test --project-dir dbt --profiles-dir dbt

# Wygenerowanie i otwarcie interaktywnej dokumentacji dbt z grafem (HTML):
dbt docs generate --project-dir dbt --profiles-dir dbt
dbt docs serve --project-dir dbt --profiles-dir dbt
```
