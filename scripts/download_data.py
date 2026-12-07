"""Télécharge les prix Yahoo Finance dans data/raw/prices.csv.

Usage :
    python scripts/download_data.py
    python scripts/download_data.py --start 2025-12-01 --end 2026-12-01
    python scripts/download_data.py --sample   # régénère l'échantillon versionné
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data import config  # noqa: E402
from src.data.loader import DataError, download_and_save, quality_report  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--start", default=config.DEFAULT_START)
    parser.add_argument("--end", default=config.DEFAULT_END, help="date de fin exclusive")
    parser.add_argument(
        "--sample", action="store_true", help="écrire dans data/sample au lieu de data/raw"
    )
    args = parser.parse_args()

    path = config.SAMPLE_PRICES if args.sample else config.RAW_PRICES
    try:
        df = download_and_save(args.start, args.end, path)
    except DataError as exc:
        print(f"ERREUR : {exc}", file=sys.stderr)
        return 1

    print(f"{len(df)} dates enregistrées dans {path}")
    print(quality_report(df).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
