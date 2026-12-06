"""Load staged Parquet files from data/raw into the DuckDB Bronze layer.

Examples
--------
    python scripts/load_bronze.py
    python scripts/load_bronze.py --overwrite
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import config  # noqa: E402
from ingestion import bronze  # noqa: E402


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--raw-dir", type=Path, default=config.RAW_DIR)
    p.add_argument("--warehouse", type=Path, default=config.WAREHOUSE_PATH)
    p.add_argument("--overwrite", action="store_true", help="reload already ingested files")
    args = p.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    summary = bronze.load_all_bronze(
        raw_dir=args.raw_dir,
        warehouse_path=args.warehouse,
        overwrite=args.overwrite,
    )
    print(f"Bronze load complete -> {args.warehouse}")
    for key, val in summary.items():
        print(f"  {key}: {val}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
