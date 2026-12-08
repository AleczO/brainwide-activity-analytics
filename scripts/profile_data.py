"""Summarise statistics, missing data and anomalies of the staged data.

Reads ``data/raw`` (produced by ``scripts/download.py``) and writes
``docs/reports/data_quality.md``, ``docs/reports/data_quality.json`` and one CSV per
table in ``docs/reports/tables``.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import config  # noqa: E402
from profiling import report  # noqa: E402


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--raw-dir", type=Path, default=config.RAW_DIR)
    p.add_argument("--out-dir", type=Path, default=config.REPORTS_DIR)
    args = p.parse_args(argv)

    if not (args.raw_dir / "catalog" / "sessions.parquet").exists():
        print(f"No catalog in {args.raw_dir}; run scripts/download.py first.", file=sys.stderr)
        return 1
    md = report.write(report.build(args.raw_dir), args.out_dir)
    print(f"Report written to {md}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
