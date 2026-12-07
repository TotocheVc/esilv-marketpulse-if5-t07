"""Tests de src/analytics : séries déterministes, valeurs calculées à la main."""

import numpy as np
import pandas as pd
import pytest

from src.analytics import performance as perf
from src.analytics.performance import AnalyticsError

B = "^GSPC"


@pytest.fixture
def prices():
    # Indice : +10 % ; A : +20 % ; B : -10 % entre la première et la dernière date.
    dates = pd.to_datetime(["2026-01-05", "2026-01-06", "2026-01-07", "2026-01-08"])
    return pd.DataFrame(
        {
            B: [100.0, 105.0, 104.0, 110.0],
            "MSFT": [50.0, 55.0, 54.0, 60.0],
            "GOOGL": [200.0, 190.0, 170.0, 180.0],
        },
        index=dates,
    )


@pytest.fixture
def misaligned(prices):
    """Indice sans le 06/01 (ex. jour non coté) et GOOGL sans le 07/01 (donnée absente)."""
    p = prices.copy()
    p.loc["2026-01-06", B] = np.nan
    p.loc["2026-01-07", "GOOGL"] = np.nan
    extra = pd.DataFrame(
        {B: [np.nan], "MSFT": [61.0], "GOOGL": [np.nan]}, index=[pd.Timestamp("2026-01-09")]
    )
    return pd.concat([p, extra])


# --- Alignement -------------------------------------------------------------


def test_align_keeps_common_dates_only(misaligned):
    aligned, rep = perf.align_series(misaligned)
    assert list(aligned.index) == list(pd.to_datetime(["2026-01-05", "2026-01-08"]))
    assert aligned.notna().all().all()
    assert rep.dates_total == 5
    assert rep.dates_communes == 2
    assert rep.dates_retirees == 3
    assert rep.manquantes_par_serie == {B: 2, "MSFT": 0, "GOOGL": 2}


def test_align_unsorted_input(prices):
    aligned, _ = perf.align_series(prices.iloc[::-1])
    assert aligned.index.is_monotonic_increasing


def test_align_too_few_common_dates(prices):
    p = prices.copy()
    p.loc[p.index[1:], "MSFT"] = np.nan
    with pytest.raises(AnalyticsError, match="1 date"):
        perf.align_series(p)


def test_align_empty():
    with pytest.raises(AnalyticsError):
        perf.align_series(pd.DataFrame())


def test_filter_period(prices):
    out = perf.filter_period(prices, "2026-01-06", "2026-01-07")
    assert list(out.index.day) == [6, 7]
    assert len(perf.filter_period(prices)) == 4


# --- Base 100, rendements, performances -------------------------------------


def test_rebase_100_starts_at_100(prices):
    b = perf.rebase_100(prices)
    assert (b.iloc[0] == 100).all()
    assert b.loc["2026-01-08", B] == pytest.approx(110)
    assert b.loc["2026-01-08", "MSFT"] == pytest.approx(120)
    assert b.loc["2026-01-08", "GOOGL"] == pytest.approx(90)


def test_daily_returns(prices):
    r = perf.daily_returns(prices)
    assert len(r) == 3  # pas de rendement pour la première date
    assert r.loc["2026-01-06", B] == pytest.approx(0.05)
    assert r.loc["2026-01-06", "MSFT"] == pytest.approx(0.10)
    assert r.loc["2026-01-07", "GOOGL"] == pytest.approx(170 / 190 - 1)


def test_returns_compound_to_cumulative(prices):
    """Cohérence : le produit des (1 + r) redonne la performance cumulée."""
    r = perf.daily_returns(prices)
    pd.testing.assert_series_equal((1 + r).prod() - 1, perf.cumulative_return(prices))


def test_cumulative_and_relative(prices):
    c = perf.cumulative_return(prices)
    assert c[B] == pytest.approx(0.10)
    assert c["MSFT"] == pytest.approx(0.20)
    assert c["GOOGL"] == pytest.approx(-0.10)

    rel = perf.relative_performance(prices, B)
    assert list(rel.index) == ["MSFT", "GOOGL"]
    assert rel["MSFT"] == pytest.approx(0.10)  # +10 points vs l'indice
    assert rel["GOOGL"] == pytest.approx(-0.20)  # -20 points vs l'indice


def test_relative_curve(prices):
    curve = perf.relative_curve(prices, B)
    assert list(curve.columns) == ["MSFT", "GOOGL"]
    assert (curve.iloc[0] == 0).all()
    assert curve.iloc[-1]["MSFT"] == pytest.approx(10)
    assert curve.iloc[-1]["GOOGL"] == pytest.approx(-20)


def test_full_pipeline_on_misaligned(misaligned):
    """Sur dates communes (05/01 et 08/01) : mêmes résultats que sur ces deux dates seules."""
    aligned, _ = perf.align_series(misaligned)
    assert perf.rebase_100(aligned).iloc[0].eq(100).all()
    assert perf.relative_performance(aligned, B)["MSFT"] == pytest.approx(0.10)


# --- Indicateurs facultatifs -----------------------------------------------


def test_volatility_zero_for_constant_growth():
    p = pd.DataFrame(
        {B: 100 * 1.01 ** np.arange(10)}, index=pd.bdate_range("2026-01-05", periods=10)
    )
    assert perf.annualized_volatility(p)[B] == pytest.approx(0, abs=1e-12)


def test_volatility_formula(prices):
    expected = perf.daily_returns(prices)[B].std(ddof=1) * np.sqrt(252)
    assert perf.annualized_volatility(prices)[B] == pytest.approx(expected)


def test_max_drawdown(prices):
    dd = perf.max_drawdown(prices)
    assert dd["GOOGL"] == pytest.approx(170 / 200 - 1)  # -15 %
    assert dd[B] == pytest.approx(104 / 105 - 1)
    assert (dd <= 0).all()


def test_correlation_with_benchmark(prices):
    c = perf.correlation_with(prices, B)
    assert c[B] == pytest.approx(1.0)
    assert (c.abs() <= 1 + 1e-12).all()


def test_summary_table(prices):
    t = perf.summary_table(prices, B)
    assert list(t.index) == [B, "MSFT", "GOOGL"]
    assert t.loc[B, "ecart_vs_indice"] == 0
    assert t.loc["MSFT", "performance"] == pytest.approx(0.20)
    assert t.loc["GOOGL", "ecart_vs_indice"] == pytest.approx(-0.20)
    assert t.loc["MSFT", "prix_debut"] == 50 and t.loc["MSFT", "prix_fin"] == 60
