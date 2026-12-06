"""Descriptive statistics, missing data and data-consistency checks.

Scope: only checks of the data themselves (completeness, domains, event
order, references). Analysis-level statistics (reaction-time ranges,
analysis-window fit, statistical outliers) are deliberately left out.

Every check returns plain pandas objects, so the same functions can feed the
Markdown report, a notebook or (later) pipeline asset checks.
"""

import numpy as np
import pandas as pd

import config

# Fields whose NaN is expected by design rather than a gap in the data.
EXPECTED_NAN = {
    "contrastLeft": "stimulus shown on the right",
    "contrastRight": "stimulus shown on the left",
}


# ---------------------------------------------------------------- generic

def column_profile(df: pd.DataFrame, skip: tuple[str, ...] = (),
                   no_distribution: tuple[str, ...] = ()) -> pd.DataFrame:
    """One row per column: completeness, cardinality and distribution.

    Columns in ``no_distribution`` (identifiers, codes, absolute timestamps)
    get only completeness and range.
    """
    rows = []
    for col in df.columns:
        if col in skip:
            continue
        s = df[col]
        row = {
            "column": col,
            "dtype": str(s.dtype),
            "n": len(s),
            "missing": int(s.isna().sum()),
            "missing_pct": round(100 * s.isna().mean(), 2) if len(s) else 0.0,
            "unique": int(s.nunique(dropna=True)),
        }
        if pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s):
            x = s.astype(float)
            row["inf"] = int(np.isinf(x).sum())
            if col in no_distribution:
                row.update({"min": x.min(), "max": x.max()})
            else:
                d = x.describe()
                row.update({k: d.get(k) for k in ("mean", "std", "min", "25%", "50%", "75%", "max")})
        rows.append(row)
    order = ["column", "dtype", "n", "missing", "missing_pct", "unique", "inf", "mean", "std",
             "min", "25%", "50%", "75%", "max"]
    out = pd.DataFrame(rows)
    return out[[c for c in order if c in out]]


def absolute_time_columns(df: pd.DataFrame) -> tuple[str, ...]:
    """Timestamps relative to session start; only their differences are meaningful."""
    return tuple(c for c in df.columns
                 if c.endswith("_times") or c in ("interval_start", "interval_end"))


# ---------------------------------------------------------------- catalog

def catalog_summary(sessions: pd.DataFrame, probes: pd.DataFrame) -> dict:
    return {
        "sessions": len(sessions),
        "labs": sessions["lab"].nunique(),
        "subjects": sessions["subject"].nunique(),
        "probes": len(probes),
        "date_min": str(sessions["date"].min()),
        "date_max": str(sessions["date"].max()),
        "total_size_tb": round(sessions["size_gb"].sum() / 1e3, 2),
    }


def catalog_anomalies(sessions: pd.DataFrame, probes: pd.DataFrame) -> pd.DataFrame:
    checks = {
        "sessions without trials table": ~sessions["has_trials_table"],
        "sessions without spike-sorted probe": sessions["n_probes"].eq(0),
        "sessions with CRITICAL-QC datasets": sessions["n_critical_qc"].gt(0),
        "sessions with files flagged as missing": sessions["n_missing_files"].gt(0),
        "probes without clusters.metrics": ~probes["has_clusters_metrics"],
        "probes without spikes": ~probes["has_spikes"],
        "probes without electrodeSites (no histology)": ~probes["has_electrode_sites"],
        "probes with >1 spike-sorting revision": probes["n_revisions"].gt(1),
    }
    return pd.DataFrame([
        {"check": name, "count": int(mask.sum()),
         "of": len(mask), "pct": round(100 * mask.mean(), 2)}
        for name, mask in checks.items()
    ])


def per_lab(sessions: pd.DataFrame) -> pd.DataFrame:
    return (sessions.groupby("lab")
            .agg(sessions=("eid", "size"), subjects=("subject", "nunique"),
                 probes=("n_probes", "sum"),
                 no_trials=("has_trials_table", lambda s: int((~s).sum())))
            .sort_values("sessions", ascending=False).reset_index())


# ---------------------------------------------------------------- trials

def trial_checks(df: pd.DataFrame) -> pd.DataFrame:
    """Boolean flag columns, one per anomaly, aligned with ``df`` rows."""
    f = pd.DataFrame(index=df.index)
    cl, cr = df["contrastLeft"], df["contrastRight"]
    f["missing_firstMovement"] = df["firstMovement_times"].isna()
    f["missing_any_event"] = df[config.TRIAL_EVENTS].isna().any(axis=1)
    f["contrast_both_nan"] = cl.isna() & cr.isna()
    f["contrast_both_set"] = cl.notna() & cr.notna()
    contrast = cl.fillna(cr)
    f["contrast_out_of_domain"] = contrast.notna() & ~contrast.isin(config.TRIAL_DOMAINS["contrast"])
    for col in ("choice", "feedbackType", "probabilityLeft"):
        f[f"{col}_out_of_domain"] = df[col].notna() & ~df[col].isin(config.TRIAL_DOMAINS[col])
    f["reward_feedback_mismatch"] = (df["rewardVolume"] > 0) != (df["feedbackType"] == 1)
    f["no_go_but_correct"] = (df["choice"] == 0) & (df["feedbackType"] == 1)

    for a, b in config.TRIAL_EVENT_ORDER:
        f[f"order_{a.removesuffix('_times')}>{b.removesuffix('_times')}"] = df[b] < df[a]
    # A command (trigger) must be sent before the event it causes is measured.
    for ev_name in ("stimOn", "goCue", "stimOff"):
        trig, meas = f"{ev_name}Trigger_times", f"{ev_name}_times"
        if trig in df and meas in df:
            f[f"{ev_name}_before_trigger"] = df[meas] < df[trig]
    ev = df[config.TRIAL_EVENTS]
    inside = ev.ge(df["interval_start"], axis=0) & ev.le(df["interval_end"], axis=0)
    f["event_outside_interval"] = (~inside & ev.notna()).any(axis=1)
    next_start = df.groupby("eid")["interval_start"].shift(-1)
    f["overlaps_next_trial"] = next_start < df["interval_end"]
    f["non_positive_duration"] = df["trial_duration"] <= 0
    f["duplicate_trial_id"] = df.duplicated(["eid", "trial_id"], keep=False)
    return f


def trials_by_session(trials: pd.DataFrame, flags: pd.DataFrame,
                      sessions: pd.DataFrame) -> pd.DataFrame:
    per = flags.groupby(trials["eid"]).mean().mul(100).round(2).add_suffix("_pct")
    base = trials.groupby("eid").agg(
        n_trials=("trial_id", "size"),
        duration_min=("interval_end", lambda s: round(s.max() / 60, 1)),
    )
    out = base.join(per).reset_index()
    meta = sessions[["eid", "lab", "subject", "date"]]
    return meta.merge(out, on="eid", how="right")


def anomaly_totals(flags: pd.DataFrame, eid: pd.Series) -> pd.DataFrame:
    """Overall count of each flag and in how many sessions it occurs."""
    return pd.DataFrame({
        "check": flags.columns,
        "count": flags.sum().astype(int).values,
        "of": len(flags),
        "pct": (100 * flags.mean()).round(2).values,
        "sessions_affected": flags.groupby(eid).any().sum().astype(int).values,
        "sessions": eid.nunique(),
    })


# ---------------------------------------------------------------- units

UNIT_SKIP = ("eid", "probe", "revision", "uuid", "cluster_id", "region_source")
UNIT_CODES = ("channel", "region_id", "region_parent_id", "region_level",
              "bitwise_fail", "label")


def unit_checks(df: pd.DataFrame) -> pd.DataFrame:
    f = pd.DataFrame(index=df.index)
    metric_cols = [c for c in ("firing_rate", "presence_ratio", "contamination",
                               "noise_cutoff", "amp_median", "drift") if c in df]
    f["any_metric_nan"] = df[metric_cols].isna().any(axis=1)
    f["label_missing"] = df["label"].isna()
    f["region_missing"] = df["region_id"].isna()
    f["region_root_or_void"] = df["region_id"].isin([0, 997]) | df.get(
        "acronym", pd.Series(index=df.index, dtype=object)).isin(["void", "root"])
    f["depth_out_of_range"] = ~df["depth_um"].between(0, config.PROBE_DEPTH_MAX_UM)
    f["duplicate_uuid"] = df["uuid"].duplicated(keep=False) & df["uuid"].notna()
    f["good_unit"] = df["label"] == config.GOOD_UNIT_LABEL
    return f


def units_by_probe(units: pd.DataFrame, flags: pd.DataFrame,
                   sessions: pd.DataFrame) -> pd.DataFrame:
    key = [units["eid"], units["probe"]]
    out = units.groupby(key).agg(
        revision=("revision", "first"),
        region_source=("region_source", "first"),
        n_units=("cluster_id", "size"),
        n_regions=("acronym", "nunique") if "acronym" in units else ("region_id", "nunique"),
    )
    out["n_good"] = flags["good_unit"].groupby(key).sum()
    out["good_pct"] = (100 * out["n_good"] / out["n_units"]).round(1)
    for c in ("region_missing", "region_root_or_void", "any_metric_nan",
              "depth_out_of_range", "duplicate_uuid"):
        out[f"{c}_pct"] = (100 * flags[c].groupby(key).mean()).round(2)
    out = out.reset_index()
    return sessions[["eid", "lab", "subject"]].merge(out, on="eid", how="right")


def label_distribution(units: pd.DataFrame) -> pd.DataFrame:
    vc = units["label"].round(3).value_counts(dropna=False).sort_index()
    return pd.DataFrame({"label": vc.index.astype(str), "units": vc.values,
                         "pct": (100 * vc.values / vc.sum()).round(2)})


def region_coverage(units: pd.DataFrame, flags: pd.DataFrame,
                    level: str = "acronym") -> pd.DataFrame:
    """Units per region; ``level`` is 'acronym' (Allen), 'beryl' or 'cosmos'."""
    if level not in units:
        return pd.DataFrame()
    u = units.assign(good=flags["good_unit"], probe_key=units["eid"] + "/" + units["probe"])
    return (u.groupby(level)
            .agg(units=("cluster_id", "size"), good_units=("good", "sum"),
                 probes=("probe_key", "nunique"), sessions=("eid", "nunique"))
            .sort_values("units", ascending=False).reset_index())
