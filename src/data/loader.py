"""Acquisition et normalisation des prix (S&P 500, MSFT, GOOGL).

Format commun produit par ce module : un DataFrame « large »
- index : DatetimeIndex nommé "Date", sans fuseau horaire, trié, sans doublon ;
- colonnes : les tickers dans l'ordre de config.TICKERS ;
- valeurs : prix ajustés en float (NaN si absent ou invalide).

L'alignement des trois séries sur leurs dates communes est fait dans src/analytics :
ici on ne supprime aucune date, pour pouvoir mesurer les manques.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from src.data import config


class DataError(Exception):
    """Données absentes, vides ou mal formées."""


@dataclass
class PriceData:
    prices: pd.DataFrame
    source: str  # "LIVE" (téléchargement Yahoo) ou "ECHANTILLON" (fichier figé hors ligne)
    description: str  # texte affichable dans le dashboard


def normalize_prices(df: pd.DataFrame, tickers: list[str] | None = None) -> pd.DataFrame:
    """Met un tableau de prix au format commun et vérifie qu'il est exploitable."""
    tickers = tickers or config.TICKERS
    if df is None or df.empty:
        raise DataError("Aucune donnée de prix reçue.")

    missing = [t for t in tickers if t not in df.columns]
    if missing:
        raise DataError(f"Série(s) absente(s) : {', '.join(missing)}.")

    out = df[tickers].copy()
    idx = pd.to_datetime(out.index)
    if idx.tz is not None:
        idx = idx.tz_localize(None)
    out.index = idx.normalize()
    out.index.name = "Date"
    out.columns.name = None

    out = out.apply(pd.to_numeric, errors="coerce").astype(float)
    out = out.where(out > 0)  # un prix nul ou négatif est une erreur de donnée
    out = out[~out.index.duplicated(keep="last")].sort_index()
    out = out.dropna(how="all")

    if out.empty:
        raise DataError("Aucune date avec au moins un prix valide.")
    return out


def extract_price_field(raw: pd.DataFrame, field: str = config.PRICE_FIELD) -> pd.DataFrame:
    """Extrait un champ (ex. "Adj Close") du tableau multi-colonnes renvoyé par yfinance."""
    if isinstance(raw.columns, pd.MultiIndex):
        if field not in raw.columns.get_level_values(0):
            raise DataError(f"Champ « {field} » absent de la réponse Yahoo.")
        return raw[field]
    if field in raw.columns:  # un seul ticker
        return raw[[field]]
    raise DataError(f"Champ « {field} » absent de la réponse Yahoo.")


def fetch_yahoo(
    start: str = config.DEFAULT_START,
    end: str = config.DEFAULT_END,
    tickers: list[str] | None = None,
) -> pd.DataFrame:
    """Télécharge les prix ajustés depuis Yahoo Finance (connexion Internet requise)."""
    import yfinance as yf

    tickers = tickers or config.TICKERS
    raw = yf.download(
        tickers, start=start, end=end, auto_adjust=False, progress=False, threads=False
    )
    if raw is None or raw.empty:
        raise DataError("Yahoo Finance n'a renvoyé aucune donnée (réseau ou ticker ?).")
    return normalize_prices(extract_price_field(raw), tickers)


def save_prices(df: pd.DataFrame, path: Path, meta: dict | None = None) -> None:
    """Enregistre les prix en CSV, et des métadonnées (source, date) en JSON à côté."""
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, float_format="%.6f", index_label="Date")
    if meta is not None:
        path.with_suffix(".json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


def read_prices_csv(path: Path, tickers: list[str] | None = None) -> pd.DataFrame:
    if not path.exists():
        raise DataError(f"Fichier introuvable : {path}")
    df = pd.read_csv(path, index_col="Date", parse_dates=["Date"])
    return normalize_prices(df, tickers)


def download_and_save(
    start: str = config.DEFAULT_START,
    end: str = config.DEFAULT_END,
    path: Path = config.RAW_PRICES,
) -> pd.DataFrame:
    df = fetch_yahoo(start, end)
    meta = {
        "source": "Yahoo Finance (yfinance)",
        "field": config.PRICE_FIELD,
        "tickers": config.TICKERS,
        "start": start,
        "end_exclusive": end,
        "downloaded_at_utc": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    save_prices(df, path, meta)
    return df


def load_prices(
    raw_path: Path = config.RAW_PRICES, sample_path: Path = config.SAMPLE_PRICES
) -> PriceData:
    """Charge les données téléchargées si elles existent, sinon l'échantillon hors ligne.

    La source est toujours renvoyée pour que l'interface n'affiche jamais un
    échantillon comme des données LIVE.
    """
    if raw_path.exists():
        meta_path = raw_path.with_suffix(".json")
        when = ""
        if meta_path.exists():
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            when = f", téléchargé le {meta.get('downloaded_at_utc', '?')} UTC"
        return PriceData(read_prices_csv(raw_path), "LIVE", f"Yahoo Finance{when}")

    return PriceData(
        read_prices_csv(sample_path),
        "ECHANTILLON",
        "Échantillon hors ligne figé (data/sample) : ce ne sont pas des données LIVE",
    )


def quality_report(df: pd.DataFrame) -> pd.DataFrame:
    """Par série : nombre de prix, dates manquantes, première et dernière date."""
    rows = []
    for col in df.columns:
        s = df[col]
        valid = s.dropna()
        rows.append(
            {
                "ticker": col,
                "observations": int(valid.size),
                "dates_manquantes": int(s.isna().sum()),
                "premiere_date": valid.index.min() if not valid.empty else pd.NaT,
                "derniere_date": valid.index.max() if not valid.empty else pd.NaT,
            }
        )
    return pd.DataFrame(rows).set_index("ticker")
