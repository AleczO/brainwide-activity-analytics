"""Dagster orchestration for the Stage II Bronze -> Silver ELT pipeline.

Run locally with:
    dagster dev -m orchestration.definitions
"""

import os
import shutil
import sys
from pathlib import Path

from dagster import (
    AssetExecutionContext,
    AssetKey,
    AssetSelection,
    AssetSpec,
    Config,
    DefaultScheduleStatus,
    Definitions,
    MaterializeResult,
    MetadataValue,
    RetryPolicy,
    RunFailureSensorContext,
    ScheduleDefinition,
    asset,
    define_asset_job,
    multi_asset,
    run_failure_sensor,
)
from dagster_dbt import DbtCliResource, DbtProject, dbt_assets

import config as proj_config
from ingestion import bronze, ingest, metadata

os.environ.setdefault("BWM_WAREHOUSE_PATH", str(proj_config.WAREHOUSE_PATH))
DBT_PROJECT_DIR = proj_config.PROJECT_ROOT / "dbt"
dbt_project = DbtProject(project_dir=DBT_PROJECT_DIR, profiles_dir=DBT_PROJECT_DIR)
dbt_project.prepare_if_dev()

DEFAULT_RETRY = RetryPolicy(max_retries=2, delay=5)


class SessionIngestConfig(Config):
    """Runtime parameters exposed in Dagster UI (handy for live incremental demo)."""

    n_sessions: int = 13
    seed: int = 0
    offline_only: bool = True
    overwrite: bool = False


@asset(
    group_name="staging",
    retry_policy=DEFAULT_RETRY,
    description="Metadata of all sessions and probes in the IBL Brain-Wide Map release.",
)
def ibl_release_metadata(context: AssetExecutionContext, config: SessionIngestConfig) -> MaterializeResult:
    sessions_path = proj_config.RAW_DIR / "catalog" / "sessions.parquet"
    probes_path = proj_config.RAW_DIR / "catalog" / "probes.parquet"

    if config.offline_only and sessions_path.exists() and probes_path.exists():
        import pandas as pd

        n_sessions = len(pd.read_parquet(sessions_path))
        n_probes = len(pd.read_parquet(probes_path))
        context.log.info("Using cached local catalog (%d sessions, %d probes).", n_sessions, n_probes)
        mode = "cached_offline"
    else:
        one = metadata.connect()
        sessions, probes = ingest.refresh_catalog(one, proj_config.RAW_DIR)
        n_sessions, n_probes = len(sessions), len(probes)
        mode = "refreshed_online"

    return MaterializeResult(
        metadata={
            "mode": mode,
            "catalog_sessions": n_sessions,
            "catalog_probes": n_probes,
        }
    )


@asset(
    group_name="staging",
    deps=[ibl_release_metadata],
    retry_policy=DEFAULT_RETRY,
    description="Incremental extraction of trial and unit Parquet files for selected IBL sessions.",
)
def extracted_sessions(context: AssetExecutionContext, config: SessionIngestConfig) -> MaterializeResult:
    if config.offline_only:
        n_trial_files = len(list((proj_config.RAW_DIR / "trials").glob("*.parquet")))
        n_cluster_files = len(list((proj_config.RAW_DIR / "clusters").glob("*.parquet")))
        context.log.info(
            "Offline mode: using %d staged trial files and %d cluster files.",
            n_trial_files,
            n_cluster_files,
        )
        return MaterializeResult(
            metadata={
                "mode": "offline_staged",
                "staged_trial_files": n_trial_files,
                "staged_cluster_files": n_cluster_files,
            }
        )

    import pandas as pd

    sessions = pd.read_parquet(proj_config.RAW_DIR / "catalog" / "sessions.parquet")
    probes = pd.read_parquet(proj_config.RAW_DIR / "catalog" / "probes.parquet")
    eids = metadata.select_sessions(sessions, config.n_sessions, config.seed)

    one = metadata.connect()
    result = ingest.download_sessions(
        one, eids, probes, proj_config.RAW_DIR, spikes=False, overwrite=config.overwrite
    )
    counts = result["status"].value_counts().to_dict() if not result.empty else {}
    context.log.info("Incremental download summary: %s", counts)
    return MaterializeResult(
        metadata={
            "mode": "online_incremental",
            "requested_sessions": config.n_sessions,
            "status_counts": MetadataValue.json(counts),
        }
    )


@multi_asset(
    specs=[
        AssetSpec(AssetKey(["bronze", "sessions"]), deps=[extracted_sessions], group_name="bronze"),
        AssetSpec(AssetKey(["bronze", "probes"]), deps=[extracted_sessions], group_name="bronze"),
        AssetSpec(AssetKey(["bronze", "trials"]), deps=[extracted_sessions], group_name="bronze"),
        AssetSpec(AssetKey(["bronze", "units"]), deps=[extracted_sessions], group_name="bronze"),
    ],
    retry_policy=DEFAULT_RETRY,
    description="Idempotent incremental load of staged Parquet files into DuckDB bronze.* with technical metadata.",
)
def bronze_warehouse(context: AssetExecutionContext, config: SessionIngestConfig):
    summary = bronze.load_all_bronze(
        raw_dir=proj_config.RAW_DIR,
        warehouse_path=proj_config.WAREHOUSE_PATH,
        run_id=context.run_id[:12],
        overwrite=config.overwrite,
    )
    context.log.info("Bronze load complete: %s", summary)

    yield MaterializeResult(
        asset_key=AssetKey(["bronze", "sessions"]),
        metadata={"rows": summary["catalog"]["sessions"]},
    )
    yield MaterializeResult(
        asset_key=AssetKey(["bronze", "probes"]),
        metadata={"rows": summary["catalog"]["probes"]},
    )
    yield MaterializeResult(
        asset_key=AssetKey(["bronze", "trials"]),
        metadata={
            "files_loaded": summary["trials"]["files_loaded"],
            "files_skipped": summary["trials"]["files_skipped"],
            "total_rows": summary["trials"]["total_rows"],
        },
    )
    yield MaterializeResult(
        asset_key=AssetKey(["bronze", "units"]),
        metadata={
            "files_loaded": summary["units"]["files_loaded"],
            "files_skipped": summary["units"]["files_skipped"],
            "total_rows": summary["units"]["total_rows"],
        },
    )


@multi_asset(
    specs=[
        AssetSpec(AssetKey(["bronze", "cell_atlas_counts"]), group_name="bronze"),
        AssetSpec(AssetKey(["bronze", "cell_atlas_densities"]), group_name="bronze"),
    ],
    retry_policy=DEFAULT_RETRY,
    description="Load static Blue Brain Cell Atlas CSVs (cell counts & densities) into DuckDB bronze.*.",
)
def bronze_cell_atlas(context: AssetExecutionContext):
    counts = bronze.load_cell_atlas_bronze(
        raw_dir=proj_config.RAW_DIR,
        warehouse_path=proj_config.WAREHOUSE_PATH,
        run_id=context.run_id[:12],
    )
    context.log.info("Bronze Cell Atlas load complete: %s", counts)
    yield MaterializeResult(
        asset_key=AssetKey(["bronze", "cell_atlas_counts"]),
        metadata={"rows": counts["cell_atlas_counts"]},
    )
    yield MaterializeResult(
        asset_key=AssetKey(["bronze", "cell_atlas_densities"]),
        metadata={"rows": counts["cell_atlas_densities"]},
    )


@dbt_assets(manifest=dbt_project.manifest_path)
def silver_dbt_assets(context: AssetExecutionContext, dbt: DbtCliResource):
    yield from dbt.cli(["build"], context=context).stream()


def _find_dbt_executable() -> str:
    found = shutil.which("dbt")
    if found:
        return found
    candidate = Path(sys.executable).parent / "Scripts" / "dbt.exe"
    if candidate.exists():
        return str(candidate)
    return "dbt"


bronze_to_silver_job = define_asset_job(
    name="bronze_to_silver_job",
    selection=AssetSelection.all(),
    description="End-to-end Stage II pipeline: Staging -> Bronze (DuckDB) -> Silver & Quarantine (dbt build + tests).",
)

weekly_sync_schedule = ScheduleDefinition(
    name="weekly_sync_schedule",
    job=bronze_to_silver_job,
    cron_schedule="0 6 * * 1",
    default_status=DefaultScheduleStatus.STOPPED,
    description=(
        "Optional weekly schedule (stopped by default because IBL Brain-Wide Map 2025 is a frozen release; "
        "runs are normally triggered on demand when extending n_sessions)."
    ),
)


@run_failure_sensor(
    name="pipeline_failure_alert_sensor",
    monitored_jobs=[bronze_to_silver_job],
    description="Logs a structured failure alert whenever bronze_to_silver_job fails.",
)
def pipeline_failure_alert_sensor(context: RunFailureSensorContext):
    run = context.dagster_run
    context.log.error(
        "[ALERT] Job '%s' (run_id=%s) failed: %s",
        run.job_name,
        run.run_id,
        context.failure_event.message,
    )


defs = Definitions(
    assets=[ibl_release_metadata, extracted_sessions, bronze_warehouse, bronze_cell_atlas, silver_dbt_assets],
    jobs=[bronze_to_silver_job],
    schedules=[weekly_sync_schedule],
    sensors=[pipeline_failure_alert_sensor],
    resources={
        "dbt": DbtCliResource(
            project_dir=dbt_project,
            profiles_dir=DBT_PROJECT_DIR,
            dbt_executable=_find_dbt_executable(),
        )
    },
)
