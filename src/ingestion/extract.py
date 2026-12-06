"""Loading single-session data from ONE into flat tables."""

from functools import lru_cache

import numpy as np
import pandas as pd
from one.api import ONE

import config

CLUSTER_ATTRIBUTES = ["channels", "depths", "amps", "peakToTrough", "metrics", "uuids"]


def load_trials(one: ONE, eid: str) -> pd.DataFrame:
    """Trials table of one session, one row per trial, with derived measures."""
    trials = one.load_object(eid, "trials", collection="alf")
    df = pd.DataFrame({k: v for k, v in trials.items() if np.ndim(v) == 1})
    df = df.drop(columns=[c for c in df.columns if c.startswith("intervals_")], errors="ignore")
    df["interval_start"] = trials["intervals"][:, 0]
    df["interval_end"] = trials["intervals"][:, 1]
    df["trial_duration"] = df["interval_end"] - df["interval_start"]
    df["reaction_time"] = df["firstMovement_times"] - df["stimOn_times"]
    df.insert(0, "trial_id", np.arange(len(df)))
    df.insert(0, "eid", eid)
    return df


@lru_cache(maxsize=1)
def _brain_regions():
    from iblatlas.regions import BrainRegions
    return BrainRegions()


def load_clusters(one: ONE, eid: str, probe: str, revision: str | None) -> pd.DataFrame:
    """Units of one probe with IBL quality metrics and brain region attributes."""
    collection = f"alf/{probe}/{config.SPIKE_SORTER}"
    cl = one.load_object(eid, "clusters", collection=collection, revision=revision,
                         attribute=CLUSTER_ATTRIBUTES)
    metrics = cl["metrics"].reset_index(drop=True)
    df = pd.DataFrame({
        "eid": eid,
        "probe": probe,
        "revision": revision,
        "cluster_id": np.arange(len(cl["channels"])),
        "uuid": np.asarray(cl["uuids"]).ravel() if "uuids" in cl else None,
        "channel": cl["channels"],
        "depth_um": cl["depths"],
        "amp": cl["amps"],
        "peak_to_trough": cl.get("peakToTrough"),
    })
    df = pd.concat([df, metrics.drop(columns=["cluster_id"], errors="ignore")], axis=1)

    region_ids, region_source = _channel_regions(one, eid, probe, collection, revision)
    if region_ids is None:
        df["region_id"] = np.nan
    else:
        df["region_id"] = region_ids[df["channel"].to_numpy()]
        br = _brain_regions()
        ids = df["region_id"].to_numpy()
        info = br.get(ids)
        df["acronym"] = info["acronym"]
        df["region_name"] = info["name"]
        df["region_level"] = info["level"]
        df["region_parent_id"] = info["parent"]
        # Coarser parcellations used by IBL: Beryl (~300 areas), Cosmos (10 divisions).
        for target in ("Beryl", "Cosmos"):
            mapped = br.remap(ids, source_map="Allen", target_map=target)
            df[target.lower()] = br.get(mapped)["acronym"]
    df["region_source"] = region_source
    return df


def _channel_regions(one, eid, probe, collection, revision):
    """CCF region id per probe channel; electrodeSites first, then sorter channels."""
    tries = [
        ("electrodeSites", f"alf/{probe}", None),
        ("channels", collection, revision),
    ]
    for obj, coll, rev in tries:
        try:
            ids = one.load_dataset(eid, f"{obj}.brainLocationIds_ccf_2017.npy",
                                   collection=coll, revision=rev)
            return np.asarray(ids), obj
        except Exception:  # dataset absent for this probe
            continue
    return None, None


def spike_summary(one: ONE, eid: str, probe: str, revision: str | None,
                  n_clusters: int) -> dict:
    """Integrity checks on the raw spike train without keeping it on disk.

    Loads ~1-2 GB per probe; only summary numbers are returned.
    """
    collection = f"alf/{probe}/{config.SPIKE_SORTER}"
    sp = one.load_object(eid, "spikes", collection=collection, revision=revision,
                         attribute=["times", "clusters", "depths"])
    t, c, d = sp["times"], sp["clusters"], sp["depths"]
    counts = np.bincount(c[(c >= 0) & (c < n_clusters)].astype(np.int64), minlength=n_clusters)
    return {
        "eid": eid,
        "probe": probe,
        "n_spikes": int(t.size),
        "t_min": float(np.nanmin(t)),
        "t_max": float(np.nanmax(t)),
        "nan_times": int(np.isnan(t).sum()),
        "negative_times": int((t < 0).sum()),
        "non_monotonic_times": int((np.diff(t) < 0).sum()),
        "nan_depths": int(np.isnan(d).sum()),
        "depth_out_of_range": int(((d < 0) | (d > config.PROBE_DEPTH_MAX_UM)).sum()),
        "invalid_cluster_refs": int(((c < 0) | (c >= n_clusters)).sum()),
        "clusters_without_spikes": int((counts == 0).sum()),
    }
