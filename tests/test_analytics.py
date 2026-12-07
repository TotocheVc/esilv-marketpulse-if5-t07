"""Tests de la couche analytics. Les résultats attendus sont calculés à la main."""

import numpy as np
import pandas as pd
import pytest

from src.analytics import performance as perf
from src.analytics.performance import AnalyticsError

INDEX = "^GSPC"


@pytest.fixture
def prices():
    # Entre la première et la dernière date : indice +10 %, MSFT +20 %, GOOGL -10 %
    dates = pd.to_datetime(["2026-01-05", "2026-01-06", "2026-01-07", "2026-01-08"])
    return pd.DataFrame(
        {
            INDEX: [100.0, 105.0, 104.0, 110.0],
            "MSFT": [50.0, 55.0, 54.0, 60.0],
            "GOOGL": [200.0, 190.0, 170.0, 180.0],
        },
        index=dates,
    )


@pytest.fixture
def prices_with_holes(prices):
    """L'indice n'a pas de prix le 06/01, GOOGL n'en a pas le 07/01."""
    p = prices.copy()
    p.loc["2026-01-06", INDEX] = np.nan
    p.loc["2026-01-07", "GOOGL"] = np.nan
    return p


# --- Dates manquantes et alignement ---


def test_count_missing(prices_with_holes):
    missing = perf.count_missing(prices_with_holes)
    assert missing[INDEX] == 1
    assert missing["MSFT"] == 0
    assert missing["GOOGL"] == 1


def test_align_keeps_only_common_dates(prices_with_holes):
    aligned = perf.align_series(prices_with_holes)
    assert list(aligned.index) == list(pd.to_datetime(["2026-01-05", "2026-01-08"]))
    assert aligned.notna().all().all()


def test_align_fails_with_less_than_two_dates(prices):
    p = prices.copy()
    p.loc["2026-01-06":, "MSFT"] = np.nan
    with pytest.raises(AnalyticsError):
        perf.align_series(p)


def test_filter_period(prices):
    out = perf.filter_period(prices, "2026-01-06", "2026-01-07")
    assert len(out) == 2
    assert len(perf.filter_period(prices)) == 4


# --- Base 100, rendements, performances ---


def test_base_100_starts_at_100(prices):
    base = perf.rebase_100(prices)
    assert (base.iloc[0] == 100).all()
    assert base.iloc[-1][INDEX] == pytest.approx(110)
    assert base.iloc[-1]["MSFT"] == pytest.approx(120)
    assert base.iloc[-1]["GOOGL"] == pytest.approx(90)


def test_daily_returns(prices):
    r = perf.daily_returns(prices)
    assert len(r) == 3  # pas de rendement pour la première date
    assert r.loc["2026-01-06", INDEX] == pytest.approx(0.05)  # 105 / 100 - 1
    assert r.loc["2026-01-06", "MSFT"] == pytest.approx(0.10)  # 55 / 50 - 1


def test_returns_multiply_to_total_performance(prices):
    # (1 + r1) x (1 + r2) x (1 + r3) - 1 doit redonner la performance totale
    r = perf.daily_returns(prices)
    assert np.allclose((1 + r).prod() - 1, perf.cumulative_return(prices))


def test_cumulative_return(prices):
    c = perf.cumulative_return(prices)
    assert c[INDEX] == pytest.approx(0.10)
    assert c["MSFT"] == pytest.approx(0.20)
    assert c["GOOGL"] == pytest.approx(-0.10)


def test_relative_performance(prices):
    gap = perf.relative_performance(prices, INDEX)
    assert gap[INDEX] == 0
    assert gap["MSFT"] == pytest.approx(0.10)  # +10 points de mieux que l'indice
    assert gap["GOOGL"] == pytest.approx(-0.20)  # 20 points de moins que l'indice


def test_relative_curve(prices):
    curve = perf.relative_curve(prices, INDEX)
    assert (curve.iloc[0] == 0).all()
    assert curve.iloc[-1]["MSFT"] == pytest.approx(10)
    assert curve.iloc[-1]["GOOGL"] == pytest.approx(-20)


def test_whole_chain_with_missing_dates(prices_with_holes):
    aligned = perf.align_series(prices_with_holes)
    assert (perf.rebase_100(aligned).iloc[0] == 100).all()
    assert perf.relative_performance(aligned, INDEX)["MSFT"] == pytest.approx(0.10)


# --- Indicateurs facultatifs ---


def test_volatility_is_zero_for_regular_growth():
    dates = pd.bdate_range("2026-01-05", periods=10)
    p = pd.DataFrame({INDEX: 100 * 1.01 ** np.arange(10)}, index=dates)  # +1 % chaque jour
    assert perf.annualized_volatility(p)[INDEX] == pytest.approx(0, abs=1e-12)


def test_max_drawdown(prices):
    dd = perf.max_drawdown(prices)
    assert dd["GOOGL"] == pytest.approx(-0.15)  # de 200 à 170
    assert dd[INDEX] == pytest.approx(104 / 105 - 1)


def test_correlation_of_index_with_itself_is_one(prices):
    assert perf.correlation_with(prices, INDEX)[INDEX] == pytest.approx(1.0)


def test_summary_table(prices):
    table = perf.summary_table(prices, INDEX)
    assert list(table.index) == [INDEX, "MSFT", "GOOGL"]
    assert table.loc["MSFT", "performance"] == pytest.approx(0.20)
    assert table.loc["GOOGL", "ecart_vs_indice"] == pytest.approx(-0.20)
