"""Build the data-quality report from the staged Parquet files."""

import json
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from . import quality


def load_staged(raw_dir: Path) -> dict[str, pd.DataFrame]:
    def concat(pattern):
        files = sorted(raw_dir.glob(pattern))
        return pd.concat([pd.read_parquet(f) for f in files], ignore_index=True) if files else pd.DataFrame()

    spikes = [json.loads(p.read_text()) for p in sorted(raw_dir.glob("spikes/*.json"))]
    log_path = raw_dir / "download_log.csv"
    return {
        "sessions": pd.read_parquet(raw_dir / "catalog" / "sessions.parquet"),
        "probes": pd.read_parquet(raw_dir / "catalog" / "probes.parquet"),
        "trials": concat("trials/*.parquet"),
        "units": concat("clusters/*.parquet"),
        "spikes": pd.DataFrame(spikes),
        "log": pd.read_csv(log_path) if log_path.exists() else pd.DataFrame(),
    }


def build(raw_dir: Path) -> dict:
    """Compute every table of the report. Keys are section names."""
    d = load_staged(raw_dir)
    sessions, probes, trials, units = d["sessions"], d["probes"], d["trials"], d["units"]
    r: dict = {"generated": datetime.now().isoformat(timespec="seconds")}

    r["catalog_summary"] = quality.catalog_summary(sessions, probes)
    r["catalog_anomalies"] = quality.catalog_anomalies(sessions, probes)
    r["per_lab"] = quality.per_lab(sessions)
    r["revisions"] = (probes["revision"].fillna("(none)").value_counts()
                      .rename_axis("revision").reset_index(name="probes"))

    if not d["log"].empty:
        last = d["log"].sort_values("timestamp").groupby(["kind", "eid", "probe"], dropna=False).tail(1)
        r["download_status"] = (last.groupby(["kind", "status"]).size()
                                .rename("items").reset_index())
        r["download_failures"] = last.loc[last["status"] == "failed",
                                          ["kind", "eid", "probe", "error"]]

    if not trials.empty:
        flags = quality.trial_checks(trials)
        r["trials_summary"] = {"sessions": trials["eid"].nunique(), "trials": len(trials)}
        r["trials_profile"] = quality.column_profile(
            trials, skip=("eid", "trial_id", "reaction_time"),
            no_distribution=quality.absolute_time_columns(trials))
        r["trials_anomalies"] = quality.anomaly_totals(flags, trials["eid"])
        r["trials_by_session"] = quality.trials_by_session(trials, flags, sessions)
        r["trials_categorical"] = _categorical(trials)

    if not units.empty:
        flags = quality.unit_checks(units)
        r["units_summary"] = {"probes": units.groupby(["eid", "probe"]).ngroups,
                              "units": len(units),
                              "good_units": int(flags["good_unit"].sum())}
        r["units_profile"] = quality.column_profile(units, skip=quality.UNIT_SKIP,
                                                    no_distribution=quality.UNIT_CODES)
        r["units_anomalies"] = quality.anomaly_totals(flags.drop(columns="good_unit"), units["eid"])
        r["units_by_probe"] = quality.units_by_probe(units, flags, sessions)
        r["units_labels"] = quality.label_distribution(units)
        r["regions"] = quality.region_coverage(units, flags, "acronym")
        r["regions_beryl"] = quality.region_coverage(units, flags, "beryl")
        r["regions_cosmos"] = quality.region_coverage(units, flags, "cosmos")

    if not d["spikes"].empty:
        r["spikes"] = d["spikes"]
    return r


def _categorical(trials: pd.DataFrame) -> pd.DataFrame:
    contrast = trials["contrastLeft"].fillna(trials["contrastRight"]).rename("contrast")
    parts = []
    for name, s in [("choice", trials["choice"]), ("feedbackType", trials["feedbackType"]),
                    ("probabilityLeft", trials["probabilityLeft"]), ("contrast", contrast),
                    ("rewardVolume", trials["rewardVolume"])]:
        vc = s.value_counts(dropna=False).sort_index()
        parts.append(pd.DataFrame({"field": name, "value": vc.index.astype(str),
                                   "trials": vc.values,
                                   "pct": (100 * vc.values / vc.sum()).round(2)}))
    return pd.concat(parts, ignore_index=True)


# ------------------------------------------------------------------ output

def write(report: dict, out_dir: Path) -> Path:
    """Write ``data_quality.md``, ``data_quality.json`` and one CSV per table."""
    out_dir.mkdir(parents=True, exist_ok=True)
    tables = out_dir / "tables"
    tables.mkdir(exist_ok=True)
    serializable = {}
    for k, v in report.items():
        if isinstance(v, pd.DataFrame):
            v.to_csv(tables / f"{k}.csv", index=False)
            serializable[k] = json.loads(v.to_json(orient="records"))
        else:
            serializable[k] = v
    (out_dir / "data_quality.json").write_text(json.dumps(serializable, indent=2, default=str))
    md = out_dir / "data_quality.md"
    md.write_text(render_markdown(report), encoding="utf-8")
    return md


def _md_table(df: pd.DataFrame, max_rows: int | None = None, digits: int = 3) -> str:
    if df is None or df.empty:
        return "_no data_\n"
    shown = df.head(max_rows) if max_rows else df

    def fmt(x):
        if isinstance(x, (float, np.floating)):
            return "" if np.isnan(x) else f"{x:.{digits}g}" if abs(x) < 1e5 else f"{x:.3e}"
        if isinstance(x, (bool, np.bool_)):
            return "✓" if x else ""
        return str(x).replace("|", "\\|")

    lines = ["| " + " | ".join(map(str, shown.columns)) + " |",
             "| " + " | ".join("---" for _ in shown.columns) + " |"]
    lines += ["| " + " | ".join(fmt(x) for x in row) + " |" for row in shown.itertuples(index=False)]
    if max_rows and len(df) > max_rows:
        lines.append(f"\n_… {len(df) - max_rows} more rows in the CSV file_")
    return "\n".join(lines) + "\n"


def _kv(d: dict) -> str:
    return "\n".join(f"- **{k}**: {v}" for k, v in d.items()) + "\n"


def render_markdown(r: dict) -> str:
    s = [f"# Data quality report – IBL Brain-Wide Map\n\nGenerated: {r['generated']}\n"]

    s.append("## 1. Release catalog (all sessions in the local index)\n")
    s.append(_kv(r["catalog_summary"]))
    s.append("\n### Missing assets and flags\n")
    s.append(_md_table(r["catalog_anomalies"]))
    s.append("\n### Spike-sorting revision used (latest per probe)\n")
    s.append(_md_table(r["revisions"]))
    s.append("\n### Sessions per lab\n")
    s.append(_md_table(r["per_lab"]))

    if "download_status" in r:
        s.append("\n## 2. Download\n")
        s.append(_md_table(r["download_status"]))
        if not r["download_failures"].empty:
            s.append("\n### Failures\n")
            s.append(_md_table(r["download_failures"], max_rows=30))

    if "trials_summary" in r:
        s.append("\n## 3. Trials (downloaded sessions)\n")
        s.append(_kv(r["trials_summary"]))
        s.append("\nNaN in `contrastLeft`/`contrastRight` is expected (stimulus on the other side). "
                 "`firstMovement` before `stimOn` is valid behaviour (early movement) and is "
                 "not checked.\n")
        s.append("\n### Consistency checks\n")
        s.append(_md_table(r["trials_anomalies"]))
        s.append("\n### Column profile\n")
        s.append(_md_table(r["trials_profile"]))
        s.append("\n### Categorical fields\n")
        s.append(_md_table(r["trials_categorical"]))
        s.append("\n### Per session (% of trials flagged)\n")
        df = r["trials_by_session"]
        cols = ["eid", "lab", "subject", "n_trials", "missing_firstMovement_pct",
                "missing_any_event_pct"] + [c for c in df if c.startswith("order_")]
        s.append(_md_table(df[cols]))

    if "units_summary" in r:
        s.append("\n## 4. Units / clusters (downloaded probes)\n")
        s.append(_kv(r["units_summary"]))
        s.append("\n### Consistency checks\n")
        s.append(_md_table(r["units_anomalies"]))
        s.append("\n### Quality label (`label` = fraction of IBL metrics passed)\n")
        s.append(_md_table(r["units_labels"]))
        s.append("\n### Per probe\n")
        s.append(_md_table(r["units_by_probe"]))
        s.append("\n### Metric profile\n")
        s.append(_md_table(r["units_profile"]))
        s.append("\n### Brain divisions (Cosmos parcellation)\n")
        s.append(_md_table(r["regions_cosmos"]))
        s.append("\n### Brain areas (Beryl parcellation, top 40 by number of units)\n")
        s.append(_md_table(r["regions_beryl"], max_rows=40))
        s.append("\nFull Allen-level table: `tables/regions.csv`.\n")

    if "spikes" in r:
        s.append("\n## 5. Spike trains (integrity)\n")
        s.append(_md_table(r["spikes"]))
    return "\n".join(s)
