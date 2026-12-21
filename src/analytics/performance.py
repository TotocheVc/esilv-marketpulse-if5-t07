"""Couche analytics : comparaison de MSFT et GOOGL avec le S&P 500.

Chaque fonction reçoit le tableau de prix de la couche données
(une ligne par date, une colonne par ticker) et applique une seule formule.
"""

import numpy as np
import pandas as pd

TRADING_DAYS = 252  # nombre de jours de bourse dans une année


class AnalyticsError(Exception):
    """Erreur levée quand il n'y a pas assez de données pour comparer."""


def count_missing(prices):
    """Nombre de dates sans prix, pour chaque série."""
    return prices.isna().sum()


def align_series(prices):
    """Garde uniquement les dates où les trois séries ont un prix.

    On n'invente aucune valeur : une date incomplète est retirée.
    """
    aligned = prices.dropna().sort_index()
    if len(aligned) < 2:
        raise AnalyticsError(
            f"Seulement {len(aligned)} date(s) commune(s) aux séries : comparaison impossible."
        )
    return aligned


def filter_period(prices, start=None, end=None):
    """Garde les dates entre start et end (incluses). None = pas de limite."""
    return prices.sort_index().loc[start:end]


def daily_returns(prices):
    """Rendement quotidien : r(t) = P(t) / P(t-1) - 1.

    La première date n'a pas de veille, donc pas de rendement : on la retire.
    """
    returns = prices / prices.shift(1) - 1
    return returns.iloc[1:]


def rebase_100(prices):
    """Base 100 : B(t) = 100 * P(t) / P(première date). Toutes les courbes partent de 100."""
    return 100 * prices / prices.iloc[0]


def cumulative_return(prices):
    """Performance sur la période : P(dernière date) / P(première date) - 1."""
    return prices.iloc[-1] / prices.iloc[0] - 1


def relative_performance(prices, benchmark):
    """Performance de chaque série moins celle de l'indice.

    Exemple : 0.05 = 5 points de % de mieux que l'indice (l'indice vaut 0).
    """
    perf = cumulative_return(prices)
    return perf - perf[benchmark]


def relative_curve(prices, benchmark):
    """Écart de base 100 avec l'indice, date par date (en points)."""
    base = rebase_100(prices)
    return base.sub(base[benchmark], axis=0)


def annualized_volatility(prices):
    """Volatilité annuelle : écart-type des rendements quotidiens x racine(252)."""
    return daily_returns(prices).std() * np.sqrt(TRADING_DAYS)


def max_drawdown(prices):
    """Pire baisse depuis le plus haut précédent (ex. -0.30 = -30 %)."""
    highest_so_far = prices.cummax()
    return (prices / highest_so_far - 1).min()


def correlation_with(prices, benchmark):
    """Corrélation des rendements quotidiens de chaque série avec ceux de l'indice."""
    returns = daily_returns(prices)
    return returns.corrwith(returns[benchmark])


def summary_table(prices, benchmark):
    """Tableau des indicateurs, une ligne par série."""
    return pd.DataFrame(
        {
            "prix_debut": prices.iloc[0],
            "prix_fin": prices.iloc[-1],
            "performance": cumulative_return(prices),
            "ecart_vs_indice": relative_performance(prices, benchmark),
            "volatilite_annuelle": annualized_volatility(prices),
            "max_drawdown": max_drawdown(prices),
            "correlation_indice": correlation_with(prices, benchmark),
        }
    )
