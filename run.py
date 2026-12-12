"""CLI entry point:  python run.py [--ledger PATH] [--bank PATH] [--config PATH]"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from finpulse.ingestion import IngestionError  # noqa: E402
from finpulse.pipeline import run_pipeline  # noqa: E402
from finpulse.utils import load_config, setup_logging  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="Run the FinPulse pipeline")
    ap.add_argument("--ledger", default=ROOT / "data/raw/source_a_ledger.csv", type=Path)
    ap.add_argument("--bank", default=ROOT / "data/raw/source_b_bank.json", type=Path)
    ap.add_argument("--config", default=None)
    args = ap.parse_args()
    setup_logging(log_file=ROOT / "logs" / "finpulse.log")
    try:
        res = run_pipeline(args.ledger, args.bank, load_config(args.config))
    except IngestionError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(f"Run {res.run_id} finished in {res.elapsed_seconds:.2f}s")
    print(json.dumps(res.kpis, indent=2))
    print("Outputs written to data/processed/ and outputs/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
