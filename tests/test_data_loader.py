"""Tests de la couche données. Aucun appel à Internet : les données sont fabriquées."""

import numpy as np
import pandas as pd
import pytest

from src.data import config, loader
from src.data.loader import DataError, clean_prices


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


def test_clean_keeps_good_data(prices):
    out = clean_prices(prices)
    assert list(out.columns) == ["^GSPC", "MSFT", "GOOGL"]
    assert out.index.name == "Date"
    assert len(out) == 4


def test_clean_puts_columns_in_order(prices):
    out = clean_prices(prices[["GOOGL", "^GSPC", "MSFT"]])
    assert list(out.columns) == ["^GSPC", "MSFT", "GOOGL"]


def test_clean_sorts_dates_and_removes_duplicates(prices):
    messy = pd.concat([prices.iloc[[2, 0, 3, 1]], prices.iloc[[1]] * 2])
    out = clean_prices(messy)
    assert len(out) == 4
    assert out.index.is_monotonic_increasing
    assert out.loc["2026-01-06", "MSFT"] == 808.0  # le dernier doublon est gardé


def test_bad_prices_become_missing(prices):
    bad = prices.astype(object)
    bad.loc["2026-01-06", "MSFT"] = -1
    bad.loc["2026-01-07", "GOOGL"] = "n/a"
    out = clean_prices(bad)
    assert np.isnan(out.loc["2026-01-06", "MSFT"])
    assert np.isnan(out.loc["2026-01-07", "GOOGL"])
    assert len(out) == 4  # les dates sont gardées : l'alignement se fait dans analytics


def test_missing_series_raises_error(prices):
    with pytest.raises(DataError, match="GOOGL"):
        clean_prices(prices.drop(columns="GOOGL"))


def test_empty_data_raises_error():
    with pytest.raises(DataError):
        clean_prices(pd.DataFrame())


def test_download_without_internet(monkeypatch, prices):
    # On remplace yf.download par une fausse fonction qui renvoie le format de Yahoo
    fake_answer = pd.concat({"Adj Close": prices, "Close": prices}, axis=1)
    monkeypatch.setattr(loader.yf, "download", lambda *args, **kwargs: fake_answer)
    out = loader.download_prices()
    assert list(out.columns) == ["^GSPC", "MSFT", "GOOGL"]

    monkeypatch.setattr(loader.yf, "download", lambda *args, **kwargs: pd.DataFrame())
    with pytest.raises(DataError):
        loader.download_prices()


def test_save_then_read_gives_same_data(tmp_path, prices):
    path = tmp_path / "prices.csv"
    loader.save_prices(prices, path)
    back = loader.read_prices(path)
    assert np.allclose(back.values, prices.values)
    assert list(back.index) == list(prices.index)


def test_load_uses_sample_when_nothing_downloaded(tmp_path, prices):
    sample = tmp_path / "sample.csv"
    loader.save_prices(prices, sample)
    _, source = loader.load_prices(raw_path=tmp_path / "absent.csv", sample_path=sample)
    assert source.startswith("ÉCHANTILLON")


def test_load_prefers_downloaded_data(tmp_path, prices):
    raw, sample = tmp_path / "raw.csv", tmp_path / "sample.csv"
    loader.save_prices(prices, raw)
    loader.save_prices(prices * 2, sample)
    data, source = loader.load_prices(raw_path=raw, sample_path=sample)
    assert source.startswith("LIVE")
    assert data.loc["2026-01-05", "MSFT"] == 400.0


def test_load_fails_when_no_file(tmp_path):
    with pytest.raises(DataError, match="introuvable"):
        loader.load_prices(raw_path=tmp_path / "a.csv", sample_path=tmp_path / "b.csv")


def test_committed_sample_covers_one_year():
    data = loader.read_prices(config.SAMPLE_PRICES)
    assert len(data) > 200
    assert data.notna().all().all()
