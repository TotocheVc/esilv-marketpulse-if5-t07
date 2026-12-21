"""Télécharge les prix sur Yahoo Finance et les enregistre en CSV.

python scripts/download_data.py            -> data/raw/prices.csv
python scripts/download_data.py --sample   -> data/sample/prices_sample.csv
"""

import sys
from pathlib import Path

# Permet d'importer le dossier src/ quand on lance le script directement
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data import config  # noqa: E402
from src.data.loader import download_prices, save_prices  # noqa: E402

path = config.SAMPLE_PRICES if "--sample" in sys.argv else config.RAW_PRICES

prices = download_prices()
save_prices(prices, path)

print(f"{len(prices)} dates enregistrées dans {path}")
print("Prix manquants par série :")
print(prices.isna().sum())
