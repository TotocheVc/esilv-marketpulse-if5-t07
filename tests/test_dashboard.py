"""Tests du dashboard, sans navigateur : on lit le texte des composants Dash."""

import numpy as np
import pandas as pd
import pytest

from src.analytics import performance
from src.app.dashboard import (
    build_figure,
    build_kpi_cards,
    build_results,
    create_app,
    select_period,
)
from src.data import config, loader

INDEX = "^GSPC"


@pytest.fixture
def summary():
    # Mêmes colonnes que performance.summary_table, une ligne par série
    return pd.DataFrame(
        {
            "performance": [0.0781, 0.0092, -0.0602],
            "ecart_vs_indice": [0.0, -0.0689, -0.1383],
            "volatilite_annuelle": [0.12, 0.25, 0.305],
            "max_drawdown": [-0.05, -0.1234, -0.2],
        },
        index=[INDEX, "MSFT", "GOOGL"],
    )


def card_texts(summary, ticker):
    """Renvoie les textes affichés dans la carte d'une série."""
    cards = {card.id: card for card in build_kpi_cards(summary).children}
    return [element.children for element in cards[f"kpi-{ticker}"].children]


def test_one_card_per_series_with_index_last(summary):
    ids = [card.id for card in build_kpi_cards(summary).children]
    assert ids == ["kpi-MSFT", "kpi-GOOGL", "kpi-^GSPC"]


@pytest.mark.parametrize(
    ("ticker", "expected"),
    [("MSFT", "+0.92%"), ("GOOGL", "-6.02%"), (INDEX, "+7.81%")],
)
def test_performance_is_a_signed_percentage(summary, ticker, expected):
    assert f"Performance cumulée : {expected}" in card_texts(summary, ticker)


@pytest.mark.parametrize(("ticker", "expected"), [("MSFT", "-6.89 pp"), ("GOOGL", "-13.83 pp")])
def test_spread_is_in_percentage_points(summary, ticker, expected):
    assert f"Écart vs S&P 500 : {expected}" in card_texts(summary, ticker)


def test_index_shows_a_dash_instead_of_a_spread(summary):
    assert "Écart vs S&P 500 : —" in card_texts(summary, INDEX)


def test_volatility_and_drawdown_are_displayed(summary):
    assert "Volatilité ann. : 25.00% | Max drawdown : -12.34%" in card_texts(summary, "MSFT")


def test_spread_comes_from_the_table_without_recalculation(summary):
    # Valeur volontairement différente de l'écart entre les deux performances
    summary.loc["MSFT", "ecart_vs_indice"] = 0.5
    assert "Écart vs S&P 500 : +50.00 pp" in card_texts(summary, "MSFT")


# --- Source des données et messages d'erreur (issue #15) ---


@pytest.fixture
def prices():
    dates = pd.to_datetime(["2026-01-05", "2026-01-06", "2026-01-07", "2026-01-08"])
    return pd.DataFrame(
        {
            INDEX: [100.0, 105.0, 104.0, 110.0],
            "MSFT": [50.0, 55.0, 54.0, 60.0],
            "GOOGL": [200.0, 190.0, 170.0, 180.0],
        },
        index=dates,
    )


def page_text(component):
    """Tous les textes d'un composant Dash et de ses enfants, mis bout à bout."""
    if isinstance(component, str):
        return component
    if isinstance(component, (list, tuple)):
        return " ".join(page_text(child) for child in component)
    return page_text(getattr(component, "children", None) or "")


def open_page(monkeypatch, load_prices):
    """Construit l'application avec une fausse fonction de chargement et renvoie son texte."""
    monkeypatch.setattr(loader, "load_prices", load_prices)
    return page_text(create_app().layout)


@pytest.mark.parametrize("source", ["LIVE : Yahoo Finance", "ÉCHANTILLON hors ligne"])
def test_page_shows_the_data_source(monkeypatch, prices, source):
    text = open_page(monkeypatch, lambda: (prices, source))
    assert f"Source des données : {source}" in text


def test_page_counts_missing_prices(monkeypatch, prices):
    prices.loc["2026-01-06", "GOOGL"] = np.nan
    text = open_page(monkeypatch, lambda: (prices, "LIVE"))
    assert "3 dates communes, 1 date(s) retirée(s)" in text
    assert "S&P 500 : 0, Microsoft : 0, Alphabet (A) : 1" in text


def test_missing_file_shows_a_message(monkeypatch, tmp_path):
    absent = tmp_path / "absent.csv"
    text = open_page(monkeypatch, lambda: (loader.read_prices(absent), "LIVE"))
    assert "Impossible d'afficher la comparaison" in text
    assert "Fichier introuvable" in text


def test_damaged_file_shows_a_message(monkeypatch, tmp_path):
    empty = tmp_path / "vide.csv"
    empty.write_text("")
    text = open_page(monkeypatch, lambda: (loader.read_prices(empty), "LIVE"))
    assert "Impossible d'afficher la comparaison" in text


def test_not_enough_common_dates_shows_a_message(monkeypatch, prices):
    text = open_page(monkeypatch, lambda: (prices.iloc[:1], "LIVE"))
    assert "Impossible d'afficher la comparaison" in text
    assert "Seulement 1 date(s) commune(s)" in text


def test_app_opens_with_the_committed_sample(monkeypatch):
    text = open_page(monkeypatch, lambda: (loader.read_prices(config.SAMPLE_PRICES), "ÉCHANTILLON"))
    assert "251 dates communes, 0 date(s) retirée(s)" in text
    assert "Impossible" not in text


# --- Choix de la période et de la métrique (issue #13) ---


@pytest.fixture
def one_year():
    """Un an de prix fabriqués : l'indice gagne 1 par jour, MSFT gagne 2, GOOGL perd 1."""
    dates = pd.bdate_range("2025-12-01", "2026-11-30")
    days = np.arange(len(dates))
    return pd.DataFrame(
        {INDEX: 1000.0 + days, "MSFT": 1000.0 + 2 * days, "GOOGL": 1000.0 - days}, index=dates
    )


@pytest.mark.parametrize(
    ("months", "first_day"),
    [(1, "2026-10-30"), (3, "2026-08-31"), (6, "2026-06-01"), (12, "2025-12-01")],
)
def test_period_starts_n_months_before_the_last_date(one_year, months, first_day):
    # Le 30/08 et le 30/05 tombent un week-end : on démarre au jour de bourse suivant
    window = select_period(one_year, months)
    assert window.index.min() == pd.Timestamp(first_day)
    assert window.index.max() == pd.Timestamp("2026-11-30")


@pytest.mark.parametrize("months", [1, 3, 6, 12])
def test_base_100_restarts_at_100_for_each_period(one_year, months):
    figure = build_figure(select_period(one_year, months), "base100")
    assert [curve.y[0] for curve in figure.data] == pytest.approx([100, 100, 100])


def test_spread_metric_agrees_with_the_kpi(one_year):
    window = select_period(one_year, 3)
    index_curve, msft_curve, _ = build_figure(window, "ecart").data
    expected = performance.relative_performance(window, INDEX)["MSFT"] * 100
    assert msft_curve.y[-1] == pytest.approx(expected)
    assert set(index_curve.y) == {0.0}


def test_kpis_follow_the_period(one_year):
    # Sur 1 an, l'indice passe de 1000 à 1260 ; sur 1 mois, de 1239 à 1260
    assert "Performance cumulée : +26.00%" in page_text(build_results(one_year, 12, "base100"))
    assert "Performance cumulée : +1.69%" in page_text(build_results(one_year, 1, "base100"))


def test_period_without_enough_dates_shows_a_message(prices):
    far_apart = prices.iloc[[0, 1]].set_index(pd.to_datetime(["2026-01-05", "2026-11-30"]))
    text = page_text(build_results(far_apart, 1, "base100"))
    assert "Impossible d'afficher la comparaison" in text
