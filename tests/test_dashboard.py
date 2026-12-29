"""Tests des cartes KPI du dashboard, avec un tableau écrit à la main."""

import pandas as pd
import pytest

from src.app.dashboard import build_kpi_cards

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
