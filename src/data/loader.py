"""Couche données : téléchargement Yahoo Finance, nettoyage et chargement des prix.

Toutes les fonctions manipulent le même format de tableau :
- une ligne par date (index nommé "Date") ;
- une colonne par ticker : ^GSPC, MSFT, GOOGL ;
- des prix ajustés (NaN quand un prix manque).
"""

import pandas as pd
import yfinance as yf

from src.data import config


class DataError(Exception):
    """Erreur levée quand les données sont absentes ou inutilisables."""


def clean_prices(prices):
    """Met les prix au format commun et vérifie qu'ils sont utilisables."""
    if prices is None or prices.empty:
        raise DataError("Aucune donnée de prix.")

    for ticker in config.TICKERS:
        if ticker not in prices.columns:
            raise DataError(f"La série {ticker} est absente.")

    prices = prices[config.TICKERS].copy()
    prices.columns.name = None

    # Dates : sans heure, triées, sans doublon (on garde la dernière valeur)
    prices.index = pd.to_datetime(prices.index).normalize()
    prices.index.name = "Date"
    prices = prices[~prices.index.duplicated(keep="last")].sort_index()

    # Prix : convertis en nombres ; un texte ou un prix <= 0 devient NaN (= manquant)
    prices = prices.apply(pd.to_numeric, errors="coerce").astype(float)
    prices = prices.where(prices > 0)

    # On retire seulement les dates où AUCUN prix n'existe.
    # Les dates incomplètes sont gardées : l'alignement est fait dans src/analytics.
    prices = prices.dropna(how="all")
    if prices.empty:
        raise DataError("Aucun prix valide.")
    return prices


def download_prices(start=config.DEFAULT_START, end=config.DEFAULT_END):
    """Télécharge les clôtures ajustées sur Yahoo Finance (connexion Internet requise).

    Attention : Yahoo exclut la date de fin.
    """
    raw = yf.download(config.TICKERS, start=start, end=end, auto_adjust=False, progress=False)
    if raw is None or raw.empty:
        raise DataError("Yahoo Finance n'a renvoyé aucune donnée.")
    return clean_prices(raw[config.PRICE_FIELD])


def save_prices(prices, path):
    """Enregistre les prix dans un fichier CSV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    prices.to_csv(path, index_label="Date")


def read_prices(path):
    """Lit un fichier CSV de prix et le nettoie."""
    if not path.exists():
        raise DataError(f"Fichier introuvable : {path}")
    prices = pd.read_csv(path, index_col="Date", parse_dates=True)
    return clean_prices(prices)


def load_prices(raw_path=config.RAW_PRICES, sample_path=config.SAMPLE_PRICES):
    """Charge les prix téléchargés s'ils existent, sinon l'échantillon hors ligne.

    Renvoie (prix, source). La source est affichée dans le dashboard pour ne
    jamais faire passer l'échantillon pour des données LIVE.
    """
    if raw_path.exists():
        return read_prices(raw_path), "LIVE : Yahoo Finance (data/raw/prices.csv)"
    return read_prices(sample_path), "ÉCHANTILLON hors ligne (data/sample) : pas des données LIVE"
