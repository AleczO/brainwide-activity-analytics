"""Download a sample of Brain-Wide Map sessions to Parquet staging files.

Examples
--------
    python scripts/download.py --n-sessions 12            # one per lab
    python scripts/download.py --n-sessions 24            # extends the previous 12
    python scripts/download.py --eids <eid> <eid>
    python scripts/download.py --n-sessions 2 --spikes    # + spike integrity (~1-2 GB/probe)
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import config  # noqa: E402
from ingestion import ingest, metadata  # noqa: E402


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sel = p.add_mutually_exclusive_group()
    sel.add_argument("--n-sessions", type=int, default=12,
                     help="number of sessions, spread round-robin across labs (default 12)")
    sel.add_argument("--eids", nargs="+", help="explicit session ids")
    p.add_argument("--seed", type=int, default=0, help="seed of the session selection")
    p.add_argument("--spikes", action="store_true",
                   help="also check raw spike trains (large download, summary only is kept)")
    p.add_argument("--overwrite", action="store_true", help="re-download existing files")
    p.add_argument("--catalog-only", action="store_true", help="only refresh the release catalog")
    p.add_argument("--raw-dir", type=Path, default=config.RAW_DIR)
    args = p.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    log = logging.getLogger("download")

    one = metadata.connect()
    sessions, probes = ingest.refresh_catalog(one, args.raw_dir)
    log.info("Catalog: %d sessions, %d probes -> %s", len(sessions), len(probes),
             args.raw_dir / "catalog")
    if args.catalog_only:
        return 0

    eids = args.eids or metadata.select_sessions(sessions, args.n_sessions, args.seed)
    result = ingest.download_sessions(one, eids, probes, args.raw_dir,
                                      spikes=args.spikes, overwrite=args.overwrite)
    summary = result.groupby(["kind", "status"]).size()
    log.info("Done:\n%s", summary.to_string())
    return int((result["status"] == "failed").any())


if __name__ == "__main__":
    sys.exit(main())
