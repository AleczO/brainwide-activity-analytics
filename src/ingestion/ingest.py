"""Incremental download of selected sessions to Parquet staging files.

Layout under ``raw_dir``::

    catalog/sessions.parquet    every session in the release
    catalog/probes.parquet      every spike-sorted probe in the release
    trials/<eid>.parquet        one file per session
    clusters/<eid>_<probe>.parquet
    spikes/<eid>_<probe>.json   (only with spikes=True) integrity summary
    download_log.csv            one row per attempted item, appended
"""

import json
import logging
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from one.api import ONE

from . import extract, metadata

log = logging.getLogger(__name__)


def save_catalog(sessions: pd.DataFrame, probes: pd.DataFrame, raw_dir: Path) -> None:
    out = raw_dir / "catalog"
    out.mkdir(parents=True, exist_ok=True)
    sessions.to_parquet(out / "sessions.parquet", index=False)
    probes.to_parquet(out / "probes.parquet", index=False)


def download_sessions(one: ONE, eids: list[str], probes: pd.DataFrame, raw_dir: Path,
                      spikes: bool = False, overwrite: bool = False) -> pd.DataFrame:
    """Download trials and units for ``eids``; already present files are skipped."""
    for sub in ("trials", "clusters", "spikes"):
        (raw_dir / sub).mkdir(parents=True, exist_ok=True)

    rows = []
    for i, eid in enumerate(eids, 1):
        log.info("[%d/%d] session %s", i, len(eids), eid)
        rows.append(_run("trials", eid, None, raw_dir / "trials" / f"{eid}.parquet",
                         lambda: extract.load_trials(one, eid), overwrite))

        for p in probes[probes["eid"] == eid].itertuples():
            stem = f"{eid}_{p.probe}"
            cl_path = raw_dir / "clusters" / f"{stem}.parquet"
            rows.append(_run("clusters", eid, p.probe, cl_path,
                             lambda: extract.load_clusters(one, eid, p.probe, p.revision),
                             overwrite))
            if spikes and cl_path.exists():
                n_cl = len(pd.read_parquet(cl_path, columns=["cluster_id"]))
                rows.append(_run("spikes", eid, p.probe, raw_dir / "spikes" / f"{stem}.json",
                                 lambda: extract.spike_summary(one, eid, p.probe, p.revision, n_cl),
                                 overwrite))

    log_df = pd.DataFrame(rows)
    log_path = raw_dir / "download_log.csv"
    log_df.to_csv(log_path, mode="a", header=not log_path.exists(), index=False)
    return log_df


def _run(kind, eid, probe, path: Path, fetch, overwrite) -> dict:
    row = {"timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "kind": kind, "eid": eid, "probe": probe, "path": str(path)}
    if path.exists() and not overwrite:
        return {**row, "status": "skipped", "rows": None, "seconds": 0.0, "error": None}
    t0 = time.perf_counter()
    try:
        data = fetch()
        if isinstance(data, pd.DataFrame):
            data.to_parquet(path, index=False)
            n = len(data)
        else:
            path.write_text(json.dumps(data, indent=2))
            n = data.get("n_spikes")
        status, err = "ok", None
    except Exception as e:  # keep going; failures are themselves a quality signal
        log.warning("  %s %s failed: %s", kind, probe or "", e)
        status, err, n = "failed", f"{type(e).__name__}: {e}"[:500], None
    return {**row, "status": status, "rows": n,
            "seconds": round(time.perf_counter() - t0, 1), "error": err}


def refresh_catalog(one: ONE, raw_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    sessions, probes = metadata.build_catalog(one)
    save_catalog(sessions, probes, raw_dir)
    return sessions, probes
