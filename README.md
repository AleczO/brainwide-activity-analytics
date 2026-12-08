# brainwide-activity-analytics

Analytics pipeline for brain-wide Neuropixels data from the IBL Brain-Wide Map (2025 release). *(Work in progress)*

This is a university project for the Business Intelligence Systems course (Systems Engineering, Wrocław University of Science and Technology, 2026/2027).

## Data

- **IBL Brain-Wide Map (2025 release):** accessed via the ONE API from the International Brain Laboratory public server under CC-BY 4.0 (not stored in this repository).
- **Blue Brain Cell Atlas:** per-region cell density/count table (`.csv`, EPFL, CC BY 4.0) used as contextual attributes for brain regions.

If you use this project, please cite the original datasets:

> International Brain Laboratory et al. (2025). A brain-wide map of neural activity during complex behaviour. *Nature*, 645(8079), 177–191. https://doi.org/10.1038/s41586-025-09235-0
>
> Erö, C., Gewaltig, M.-O., Keller, D., & Markram, H. (2018). A Cell Atlas for the Mouse Brain. *Frontiers in Neuroinformatics*, 12, 84. https://doi.org/10.3389/fninf.2018.00084

## Pipeline overview (Medallion Architecture)

The ELT pipeline is orchestrated by **Dagster** (`src/orchestration/definitions.py`), which executes the stages in order:

| Layer | Storage | Code location | Responsibility |
| --- | --- | --- | --- |
| **Staging** | `data/raw/*.parquet` | `src/ingestion/` (`metadata.py`, `extract.py`, `ingest.py`) | Fetches IBL release metadata and incrementally downloads trial/unit Parquet files for selected sessions (skipping already downloaded files). |
| **Bronze (Raw)** | `data/warehouse.duckdb` (`bronze.*`) | `src/ingestion/bronze.py` | Idempotently loads raw Parquet files into DuckDB with technical metadata (`_loaded_at`, `_run_id`, `_source_file`). |
| **Silver & Quarantine** | `data/warehouse.duckdb` (`silver.*`) | `dbt/` (`models/silver/`, `tests/`) | Cleanses, normalizes `NaN` → `NULL`, deduplicates, splits valid records (`silver_*`) from anomalies (`quarantine_*`), and runs 46 automated dbt data quality tests. |

- **`src/orchestration/`** sits *above* the data layers — it defines the Dagster asset graph (`staging → bronze → silver`), retry policies, and `bronze_to_silver_job`.
- **`src/profiling/`** holds standalone Stage I exploratory quality scripts generating `docs/reports/data_quality.md`.

## Project structure

```text
├── src/
│   ├── config.py          # paths, ONE source settings, quality thresholds & domains
│   ├── ingestion/         # ONE connection, release metadata, extraction, Bronze DuckDB loader
│   │   ├── metadata.py
│   │   ├── extract.py
│   │   ├── ingest.py
│   │   └── bronze.py
│   ├── profiling/         # Stage I descriptive statistics & Markdown/JSON/CSV quality reports
│   │   ├── quality.py
│   │   └── report.py
│   └── orchestration/     # Dagster assets, dbt integration & bronze_to_silver_job
│       └── definitions.py
├── dbt/                   # dbt project (DuckDB): Silver & Quarantine SQL models + quality tests
├── scripts/
│   ├── download.py        # CLI for incremental download of release metadata & sessions
│   ├── load_bronze.py     # CLI for idempotent Bronze load into DuckDB
│   └── profile_data.py    # CLI to generate docs/reports/data_quality.md (+ JSON & CSV tables)
├── docs/
│   ├── data.md            # data sources, file formats, tools & licenses
│   ├── dbt.md             # Silver/Quarantine models, quality gates & dbt commands
│   ├── consultations/     # Stage I presentation & documentation
│   └── reports/           # generated Stage I data quality reports and tables
├── notebooks/             # exploratory analysis
├── environment.yml        # exported Conda environment (analytics)
└── pyproject.toml
```

## Setup & Usage

Create and activate the Conda environment:

```bash
conda env create -f environment.yml
conda activate analytics
pip install -e .
```

### Run the full Stage II pipeline in Dagster UI

```powershell
$env:PYTHONPATH = "src"
$env:DAGSTER_HOME = "$PWD\.dagster"
dagster dev -m orchestration.definitions
```

Open **http://localhost:3000** to inspect the `staging → bronze → silver` asset graph, data quality checks, or launch `bronze_to_silver_job` (set `offline_only: false` and increase `n_sessions` in the Launchpad to pull new sessions incrementally).

### Standalone CLI commands

```bash
python scripts/download.py --n-sessions 12   # release metadata + 12 sessions (one per lab)
python scripts/load_bronze.py                # idempotent Bronze load into data/warehouse.duckdb
dbt build --project-dir dbt --profiles-dir dbt
python scripts/profile_data.py               # -> docs/reports/data_quality.md (+ JSON, CSV tables)
```

## License

Code is released under the MIT License (see [LICENSE](LICENSE)).
