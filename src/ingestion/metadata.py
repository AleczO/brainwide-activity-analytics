"""Connection to the IBL server and a catalog of the Brain-Wide Map release.

The catalog is built from the local index of the release (the ONE cache
tables), so it covers every session without downloading any data files.
"""

import logging
import re

import pandas as pd
from one.api import ONE

import config

log = logging.getLogger(__name__)

_PROBE_COLLECTION = re.compile(
    rf"^alf/(?P<probe>probe\d+[a-z]?)/{config.SPIKE_SORTER}/(?:#(?P<revision>[^#]+)#/)?(?P<file>[^/]+)$"
)


def connect() -> ONE:
    """Connect to the public IBL server and load the Brain-Wide Map index.

    Searches then run on the local index (``query_type='local'``), so they
    only return sessions that belong to the release.
    """
    one = ONE(base_url=config.ONE_BASE_URL, silent=True)
    one.load_cache(tag=config.BWM_CACHE_TAG)
    return one


def _cache_tables(one: ONE) -> tuple[pd.DataFrame, pd.DataFrame]:
    # ONE exposes no public accessor for the full index tables.
    sessions = one._cache["sessions"].reset_index().rename(columns={"id": "eid"})
    datasets = one._cache["datasets"].reset_index()
    return sessions, datasets


def build_catalog(one: ONE) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (sessions, probes) tables describing the whole release."""
    sessions, datasets = _cache_tables(one)
    datasets = datasets.assign(eid=datasets["eid"].astype(str))
    sessions = sessions.assign(eid=sessions["eid"].astype(str))

    path = datasets["rel_path"]
    per_session = datasets.assign(
        is_trials_table=path.str.endswith("_ibl_trials.table.pqt"),
        is_critical=datasets["qc"].astype(str).eq("CRITICAL"),
        is_missing=~datasets["exists"].astype(bool),
    ).groupby("eid").agg(
        n_datasets=("rel_path", "size"),
        size_gb=("file_size", lambda s: s.sum() / 1e9),
        has_trials_table=("is_trials_table", "any"),
        n_critical_qc=("is_critical", "sum"),
        n_missing_files=("is_missing", "sum"),
    )

    parts = path.str.extract(_PROBE_COLLECTION)
    probe_files = datasets.join(parts).dropna(subset=["probe"])
    probes = (
        probe_files.groupby(["eid", "probe"])
        .apply(_describe_probe, include_groups=False)
        .reset_index()
    )
    sites = datasets[path.str.match(r"^alf/probe\w+/electrodeSites\.brainLocationIds")]
    site_keys = set(zip(sites["eid"], sites["rel_path"].str.split("/").str[1]))
    probes["has_electrode_sites"] = [
        (e, p) in site_keys for e, p in zip(probes["eid"], probes["probe"])
    ]
    probes["collection"] = "alf/" + probes["probe"] + "/" + config.SPIKE_SORTER

    sessions = sessions.merge(per_session, on="eid", how="left").merge(
        probes.groupby("eid").size().rename("n_probes"), on="eid", how="left"
    )
    sessions["n_probes"] = sessions["n_probes"].fillna(0).astype(int)
    sessions["protocol"] = sessions["task_protocol"].str.replace(
        r"\d[\d.]*\+?\w*$", "", regex=True
    )
    return sessions, probes


def _describe_probe(g: pd.DataFrame) -> pd.Series:
    revs = sorted(r for r in g["revision"].dropna().unique())
    latest = revs[-1] if revs else None
    files = set(g.loc[g["revision"].fillna("") == (latest or ""), "file"])
    return pd.Series({
        "revisions": ",".join(revs) or "",
        "revision": latest,
        "n_revisions": len(revs),
        "has_clusters_metrics": "clusters.metrics.pqt" in files,
        "has_spikes": "spikes.times.npy" in files,
        "spikes_size_gb": g.loc[g["file"].str.startswith("spikes.")
                                & (g["revision"].fillna("") == (latest or "")),
                                "file_size"].sum() / 1e9,
    })


def select_sessions(sessions: pd.DataFrame, n: int, seed: int = 0) -> list[str]:
    """Pick ``n`` sessions spread evenly across labs (round-robin).

    Only sessions with a trials table and at least one spike-sorted probe are
    considered. The order is deterministic for a given ``seed``, so repeated
    calls with a larger ``n`` extend the previous selection.
    """
    pool = sessions[sessions["has_trials_table"] & (sessions["n_probes"] > 0)]
    pool = pool.sample(frac=1.0, random_state=seed)
    by_lab = [list(g["eid"]) for _, g in pool.groupby("lab", sort=True)]
    picked: list[str] = []
    while len(picked) < n and any(by_lab):
        for queue in by_lab:
            if queue and len(picked) < n:
                picked.append(queue.pop(0))
    return picked
