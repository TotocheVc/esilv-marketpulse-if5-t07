"""Paramètres de l'univers MarketPulse (indice + deux instruments)."""

from pathlib import Path

BENCHMARK = "^GSPC"
INSTRUMENT_A = "MSFT"
INSTRUMENT_B = "GOOGL"

# Ordre des colonnes dans tout le projet : indice, puis A, puis B.
TICKERS = [BENCHMARK, INSTRUMENT_A, INSTRUMENT_B]

LABELS = {
    BENCHMARK: "S&P 500",
    INSTRUMENT_A: "Microsoft",
    INSTRUMENT_B: "Alphabet (A)",
}

# Période par défaut (1 an), figée pour la reproductibilité. Fin exclusive (convention yfinance).
DEFAULT_START = "2025-12-01"
DEFAULT_END = "2026-12-01"

# Champ de prix retenu : clôture ajustée (dividendes et splits).
PRICE_FIELD = "Adj Close"

ROOT = Path(__file__).resolve().parents[2]
RAW_PRICES = ROOT / "data" / "raw" / "prices.csv"  # téléchargement Yahoo, non versionné
SAMPLE_PRICES = ROOT / "data" / "sample" / "prices_sample.csv"  # échantillon figé, versionné
