"""Calculs de performance : indice de référence + deux instruments.

Entrée : DataFrame « large » produit par src/data/loader.py
(index Date, une colonne de prix ajustés par ticker, NaN si manquant).

Hypothèses :
- comparaison uniquement sur les dates communes aux trois séries (pas d'interpolation) ;
- rendements simples quotidiens r(t) = P(t) / P(t-1) - 1 ;
- annualisation sur 252 jours de bourse.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

TRADING_DAYS = 252


class AnalyticsError(Exception):
    """Données insuffisantes pour calculer une comparaison fiable."""


@dataclass
class AlignmentReport:
    dates_total: int  # dates présentes dans au moins une série
    dates_communes: int  # dates où les trois séries ont un prix
    manquantes_par_serie: dict[str, int]  # dates absentes, par ticker

    @property
    def dates_retirees(self) -> int:
        return self.dates_total - self.dates_communes


def align_series(prices: pd.DataFrame) -> tuple[pd.DataFrame, AlignmentReport]:
    """Garde uniquement les dates où toutes les séries ont un prix."""
    if prices is None or prices.empty:
        raise AnalyticsError("Aucune donnée de prix à comparer.")

    prices = prices.sort_index()
    aligned = prices.dropna(how="any")
    report = AlignmentReport(
        dates_total=int(prices.dropna(how="all").shape[0]),
        dates_communes=int(aligned.shape[0]),
        manquantes_par_serie={c: int(prices[c].isna().sum()) for c in prices.columns},
    )
    if len(aligned) < 2:
        raise AnalyticsError(
            f"Seulement {len(aligned)} date(s) commune(s) aux {prices.shape[1]} séries : "
            "comparaison impossible."
        )
    return aligned, report


def filter_period(prices: pd.DataFrame, start=None, end=None) -> pd.DataFrame:
    """Restreint à [start, end] (bornes incluses, None = pas de borne)."""
    out = prices.sort_index()
    if start is not None:
        out = out[out.index >= pd.Timestamp(start)]
    if end is not None:
        out = out[out.index <= pd.Timestamp(end)]
    return out


def daily_returns(aligned: pd.DataFrame) -> pd.DataFrame:
    """Rendements simples quotidiens ; la première date (sans veille) est retirée."""
    return aligned.pct_change(fill_method=None).iloc[1:]


def rebase_100(aligned: pd.DataFrame) -> pd.DataFrame:
    """Base 100 à la première date : B(t) = 100 * P(t) / P(t0)."""
    return 100 * aligned / aligned.iloc[0]


def cumulative_return(aligned: pd.DataFrame) -> pd.Series:
    """Performance cumulée sur la période : P(T) / P(t0) - 1."""
    return aligned.iloc[-1] / aligned.iloc[0] - 1


def relative_performance(aligned: pd.DataFrame, benchmark: str) -> pd.Series:
    """Écart de performance cumulée de chaque instrument vs l'indice (en décimal).

    Ex. 0.05 = l'instrument a fait 5 points de % de mieux que l'indice.
    """
    perf = cumulative_return(aligned)
    return (perf.drop(benchmark) - perf[benchmark]).rename("ecart_vs_indice")


def relative_curve(aligned: pd.DataFrame, benchmark: str) -> pd.DataFrame:
    """Écart de base 100 dans le temps (instrument - indice), en points de %."""
    b100 = rebase_100(aligned)
    return b100.drop(columns=benchmark).sub(b100[benchmark], axis=0)


def annualized_volatility(aligned: pd.DataFrame) -> pd.Series:
    return daily_returns(aligned).std(ddof=1) * np.sqrt(TRADING_DAYS)


def max_drawdown(aligned: pd.DataFrame) -> pd.Series:
    """Pire baisse depuis un plus haut précédent (valeur négative ou nulle)."""
    return (aligned / aligned.cummax() - 1).min()


def correlation_with(aligned: pd.DataFrame, benchmark: str) -> pd.Series:
    """Corrélation des rendements quotidiens de chaque série avec l'indice."""
    r = daily_returns(aligned)
    return r.corrwith(r[benchmark])


def summary_table(aligned: pd.DataFrame, benchmark: str) -> pd.DataFrame:
    """Tableau des KPI, une ligne par ticker (indice compris)."""
    table = pd.DataFrame(
        {
            "prix_debut": aligned.iloc[0],
            "prix_fin": aligned.iloc[-1],
            "performance": cumulative_return(aligned),
            "ecart_vs_indice": relative_performance(aligned, benchmark),
            "volatilite_annuelle": annualized_volatility(aligned),
            "max_drawdown": max_drawdown(aligned),
            "correlation_indice": correlation_with(aligned, benchmark),
        }
    )
    table.loc[benchmark, "ecart_vs_indice"] = 0.0
    return table.loc[aligned.columns]
