"""Idempotent, incremental loading of staged raw files into DuckDB Bronze layer.

Every Bronze table preserves a faithful copy of the source records plus
technical ingestion metadata:
    - ``_loaded_at``    UTC timestamp of ingestion
    - ``_run_id``       identifier of the pipeline run / batch
    - ``_source_file``  relative path of the staged source file
"""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path

import duckdb

import config

log = logging.getLogger(__name__)


def _connect(warehouse_path: Path) -> duckdb.DuckDBPyConnection:
    warehouse_path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(warehouse_path))
    con.execute("CREATE SCHEMA IF NOT EXISTS bronze")
    return con


def _table_exists(con: duckdb.DuckDBPyConnection, schema: str, table: str) -> bool:
    row = con.execute(
        """
        SELECT 1
        FROM information_schema.tables
        WHERE table_schema = ? AND table_name = ?
        """,
        [schema, table],
    ).fetchone()
    return row is not None


def _rel_path(path: Path, base: Path) -> str:
    try:
        return path.relative_to(base).as_posix()
    except ValueError:
        return path.as_posix()


def load_catalog_bronze(
    raw_dir: Path = config.RAW_DIR,
    warehouse_path: Path = config.WAREHOUSE_PATH,
    run_id: str | None = None,
) -> dict[str, int]:
    """Load catalog snapshot tables (sessions, probes) into bronze schema."""
    run_id = run_id or uuid.uuid4().hex[:12]
    loaded_at = datetime.now(timezone.utc)
    counts: dict[str, int] = {}

    with _connect(warehouse_path) as con:
        for table in ("sessions", "probes"):
            src = raw_dir / "catalog" / f"{table}.parquet"
            if not src.exists():
                raise FileNotFoundError(f"Missing catalog file: {src}")
            rel = _rel_path(src, raw_dir)
            con.execute(
                f"""
                CREATE OR REPLACE TABLE bronze.{table} AS
                SELECT
                    *,
                    CAST(? AS TIMESTAMPTZ) AS _loaded_at,
                    CAST(? AS VARCHAR) AS _run_id,
                    CAST(? AS VARCHAR) AS _source_file
                FROM read_parquet(?)
                """,
                [loaded_at, run_id, rel, str(src)],
            )
            counts[table] = con.execute(f"SELECT COUNT(*) FROM bronze.{table}").fetchone()[0]
            log.info("bronze.%s: %d rows (run_id=%s)", table, counts[table], run_id)

    return counts


def load_incremental_parquet_dir(
    table: str,
    subdir: str,
    raw_dir: Path = config.RAW_DIR,
    warehouse_path: Path = config.WAREHOUSE_PATH,
    run_id: str | None = None,
    overwrite: bool = False,
) -> dict[str, int]:
    """Incrementally and idempotently load per-session/probe Parquet files into bronze.

    Watermarking is tracked by ``_source_file`` (each session/probe file is an
    immutable batch unit). Re-running on already loaded files is a no-op unless
    ``overwrite=True``, in which case the file's previous rows are deleted
    within a transaction before re-inserting.
    """
    run_id = run_id or uuid.uuid4().hex[:12]
    loaded_at = datetime.now(timezone.utc)
    files = sorted((raw_dir / subdir).glob("*.parquet"))
    if not files:
        log.warning("No parquet files found in %s", raw_dir / subdir)
        return {"files_loaded": 0, "files_skipped": 0, "rows_inserted": 0, "total_rows": 0}

    files_loaded = 0
    files_skipped = 0
    rows_inserted = 0

    with _connect(warehouse_path) as con:
        exists = _table_exists(con, "bronze", table)
        loaded_files: set[str] = set()
        if exists:
            loaded_files = {
                r[0]
                for r in con.execute(f"SELECT DISTINCT _source_file FROM bronze.{table}").fetchall()
            }

        for path in files:
            rel = _rel_path(path, raw_dir)
            if rel in loaded_files and not overwrite:
                files_skipped += 1
                continue

            con.execute("BEGIN TRANSACTION")
            try:
                if not exists:
                    con.execute(
                        f"""
                        CREATE TABLE bronze.{table} AS
                        SELECT
                            *,
                            CAST(? AS TIMESTAMPTZ) AS _loaded_at,
                            CAST(? AS VARCHAR) AS _run_id,
                            CAST(? AS VARCHAR) AS _source_file
                        FROM read_parquet(?)
                        """,
                        [loaded_at, run_id, rel, str(path)],
                    )
                    exists = True
                else:
                    if overwrite and rel in loaded_files:
                        con.execute(f"DELETE FROM bronze.{table} WHERE _source_file = ?", [rel])
                    con.execute(
                        f"""
                        INSERT INTO bronze.{table} BY NAME
                        SELECT
                            *,
                            CAST(? AS TIMESTAMPTZ) AS _loaded_at,
                            CAST(? AS VARCHAR) AS _run_id,
                            CAST(? AS VARCHAR) AS _source_file
                        FROM read_parquet(?)
                        """,
                        [loaded_at, run_id, rel, str(path)],
                    )
                con.execute("COMMIT")
            except Exception:
                con.execute("ROLLBACK")
                raise

            n = con.execute(
                f"SELECT COUNT(*) FROM bronze.{table} WHERE _source_file = ?", [rel]
            ).fetchone()[0]
            rows_inserted += n
            files_loaded += 1
            loaded_files.add(rel)

        total_rows = con.execute(f"SELECT COUNT(*) FROM bronze.{table}").fetchone()[0] if exists else 0

    log.info(
        "bronze.%s: loaded=%d files (%d rows), skipped=%d files, total=%d rows (run_id=%s)",
        table, files_loaded, rows_inserted, files_skipped, total_rows, run_id,
    )
    return {
        "files_loaded": files_loaded,
        "files_skipped": files_skipped,
        "rows_inserted": rows_inserted,
        "total_rows": total_rows,
    }


def _find_csv_case_insensitive(directory: Path, stem: str) -> Path | None:
    if not directory.exists():
        return None
    for path in directory.iterdir():
        if path.is_file() and path.stem.lower() == stem.lower() and path.suffix.lower() == ".csv":
            return path
    return None


def load_cell_atlas_bronze(
    raw_dir: Path = config.RAW_DIR,
    warehouse_path: Path = config.WAREHOUSE_PATH,
    run_id: str | None = None,
) -> dict[str, int]:
    """Load static Blue Brain Cell Atlas CSVs (counts & densities) into bronze schema."""
    run_id = run_id or uuid.uuid4().hex[:12]
    loaded_at = datetime.now(timezone.utc)
    atlas_dir = raw_dir / "cell_atlas"
    counts: dict[str, int] = {}

    with _connect(warehouse_path) as con:
        for table_suffix, stem in (("cell_atlas_counts", "cell_counts"), ("cell_atlas_densities", "cell_densities")):
            src = _find_csv_case_insensitive(atlas_dir, stem)
            if src is None:
                raise FileNotFoundError(f"Missing Blue Brain Cell Atlas file ({stem}.csv) in {atlas_dir}")
            rel = _rel_path(src, raw_dir)
            con.execute(
                f"""
                CREATE OR REPLACE TABLE bronze.{table_suffix} AS
                SELECT
                    *,
                    CAST(? AS TIMESTAMPTZ) AS _loaded_at,
                    CAST(? AS VARCHAR) AS _run_id,
                    CAST(? AS VARCHAR) AS _source_file
                FROM read_csv_auto(?, header=true)
                """,
                [loaded_at, run_id, rel, str(src)],
            )
            counts[table_suffix] = con.execute(f"SELECT COUNT(*) FROM bronze.{table_suffix}").fetchone()[0]
            log.info("bronze.%s: %d rows (run_id=%s)", table_suffix, counts[table_suffix], run_id)

    return counts


def load_all_bronze(
    raw_dir: Path = config.RAW_DIR,
    warehouse_path: Path = config.WAREHOUSE_PATH,
    run_id: str | None = None,
    overwrite: bool = False,
) -> dict[str, dict[str, int] | int]:
    """Load catalog, trials, units, cell atlas and download_log into DuckDB bronze schema."""
    run_id = run_id or uuid.uuid4().hex[:12]
    loaded_at = datetime.now(timezone.utc)

    summary: dict[str, dict[str, int] | int] = {}
    summary["catalog"] = load_catalog_bronze(raw_dir, warehouse_path, run_id=run_id)
    summary["trials"] = load_incremental_parquet_dir(
        "trials", "trials", raw_dir, warehouse_path, run_id=run_id, overwrite=overwrite
    )
    summary["units"] = load_incremental_parquet_dir(
        "units", "clusters", raw_dir, warehouse_path, run_id=run_id, overwrite=overwrite
    )
    if (raw_dir / "cell_atlas").exists():
        summary["cell_atlas"] = load_cell_atlas_bronze(raw_dir, warehouse_path, run_id=run_id)

    log_csv = raw_dir / "download_log.csv"
    if log_csv.exists():
        with _connect(warehouse_path) as con:
            rel = _rel_path(log_csv, raw_dir)
            con.execute(
                """
                CREATE OR REPLACE TABLE bronze.download_log AS
                SELECT
                    *,
                    CAST(? AS TIMESTAMPTZ) AS _loaded_at,
                    CAST(? AS VARCHAR) AS _run_id,
                    CAST(? AS VARCHAR) AS _source_file
                FROM read_csv_auto(?, header=true)
                """,
                [loaded_at, run_id, rel, str(log_csv)],
            )
            summary["download_log"] = con.execute(
                "SELECT COUNT(*) FROM bronze.download_log"
            ).fetchone()[0]

    return summary
