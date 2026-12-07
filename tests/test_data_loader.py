"""Tests de la couche données : aucun appel réseau, données déterministes."""

import json

import numpy as np
import pandas as pd
import pytest

from src.data import config, loader
from src.data.loader import DataError, normalize_prices

T = config.TICKERS  # ["^GSPC", "MSFT", "GOOGL"]


@pytest.fixture
def prices():
    dates = pd.to_datetime(["2026-01-05", "2026-01-06", "2026-01-07", "2026-01-08"])
    return pd.DataFrame(
        {
            "^GSPC": [6000.0, 6060.0, 6030.0, 6090.0],
            "MSFT": [400.0, 404.0, 408.0, 404.0],
            "GOOGL": [300.0, 297.0, 303.0, 306.0],
        },
        index=dates,
    )


def test_normalize_keeps_format(prices):
    out = normalize_prices(prices)
    assert list(out.columns) == T
    assert out.index.name == "Date"
    assert out.index.is_monotonic_increasing
    assert out.dtypes.eq(float).all()
    pd.testing.assert_frame_equal(out, prices[T].rename_axis("Date"), check_freq=False)


def test_normalize_sorts_and_removes_duplicates(prices):
    shuffled = pd.concat([prices.iloc[[2, 0, 3, 1]], prices.iloc[[1]] * 2])
    out = normalize_prices(shuffled)
    assert len(out) == 4
    assert out.index.is_monotonic_increasing
    assert out.loc["2026-01-06", "MSFT"] == 808.0  # le dernier doublon est conservé


def test_normalize_removes_timezone_and_time(prices):
    tz = prices.copy()
    tz.index = (tz.index + pd.Timedelta(hours=16)).tz_localize("America/New_York")
    out = normalize_prices(tz)
    assert out.index.tz is None
    assert out.index[0] == pd.Timestamp("2026-01-05")


def test_invalid_prices_become_nan(prices):
    bad = prices.astype(object)
    bad.loc["2026-01-06", "MSFT"] = -1
    bad.loc["2026-01-07", "GOOGL"] = "n/a"
    out = normalize_prices(bad)
    assert np.isnan(out.loc["2026-01-06", "MSFT"])
    assert np.isnan(out.loc["2026-01-07", "GOOGL"])
    assert len(out) == 4  # les dates sont gardées : l'alignement se fait plus tard


def test_missing_series_raises(prices):
    with pytest.raises(DataError, match="GOOGL"):
        normalize_prices(prices.drop(columns="GOOGL"))


def test_empty_raises():
    with pytest.raises(DataError):
        normalize_prices(pd.DataFrame())
    with pytest.raises(DataError):
        normalize_prices(pd.DataFrame({t: [np.nan] for t in T}, index=[pd.Timestamp("2026-01-05")]))


def test_extract_price_field_from_yfinance_layout(prices):
    raw = pd.concat({"Adj Close": prices, "Close": prices * 1.01}, axis=1)
    pd.testing.assert_frame_equal(loader.extract_price_field(raw), prices, check_names=False)
    with pytest.raises(DataError):
        loader.extract_price_field(raw.drop(columns="Adj Close", level=0))


def test_fetch_yahoo_without_network(monkeypatch, prices):
    import yfinance as yf

    raw = pd.concat({"Adj Close": prices[["GOOGL", "MSFT", "^GSPC"]]}, axis=1)
    monkeypatch.setattr(yf, "download", lambda *a, **k: raw)
    out = loader.fetch_yahoo()
    assert list(out.columns) == T

    monkeypatch.setattr(yf, "download", lambda *a, **k: pd.DataFrame())
    with pytest.raises(DataError, match="aucune donnée"):
        loader.fetch_yahoo()


def test_csv_round_trip(tmp_path, prices):
    path = tmp_path / "p.csv"
    loader.save_prices(normalize_prices(prices), path, meta={"source": "test"})
    back = loader.read_prices_csv(path)
    pd.testing.assert_frame_equal(back, normalize_prices(prices), check_freq=False)
    assert json.loads(path.with_suffix(".json").read_text())["source"] == "test"


def test_load_prices_uses_sample_when_no_download(tmp_path, prices):
    sample = tmp_path / "sample.csv"
    loader.save_prices(prices, sample)
    data = loader.load_prices(raw_path=tmp_path / "absent.csv", sample_path=sample)
    assert data.source == "ECHANTILLON"
    assert "pas des données LIVE" in data.description


def test_load_prices_prefers_download(tmp_path, prices):
    raw, sample = tmp_path / "raw.csv", tmp_path / "sample.csv"
    loader.save_prices(prices, raw, meta={"downloaded_at_utc": "2026-12-07T10:00:00+00:00"})
    loader.save_prices(prices * 2, sample)
    data = loader.load_prices(raw_path=raw, sample_path=sample)
    assert data.source == "LIVE"
    assert "2026-12-07" in data.description
    assert data.prices.iloc[0]["MSFT"] == 400.0


def test_load_prices_nothing_available(tmp_path):
    with pytest.raises(DataError, match="introuvable"):
        loader.load_prices(raw_path=tmp_path / "a.csv", sample_path=tmp_path / "b.csv")


def test_quality_report_counts_missing(prices):
    p = prices.copy()
    p.loc["2026-01-06", "GOOGL"] = np.nan
    rep = loader.quality_report(normalize_prices(p))
    assert rep.loc["GOOGL", "dates_manquantes"] == 1
    assert rep.loc["GOOGL", "observations"] == 3
    assert rep.loc["MSFT", "dates_manquantes"] == 0


def test_committed_sample_is_valid():
    """L'échantillon versionné doit couvrir environ un an pour les 3 séries."""
    df = loader.read_prices_csv(config.SAMPLE_PRICES)
    assert len(df) > 200
    assert df.notna().all().all()
