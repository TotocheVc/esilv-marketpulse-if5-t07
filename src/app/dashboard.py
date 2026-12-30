"""Dashboard Dash MarketPulse : MSFT et GOOGL comparés au S&P 500.

Lancement :
    python -m src.app.dashboard
"""

import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

from src.analytics import performance
from src.data import config, loader

COLORS = {
    config.BENCHMARK: "#1f2937",
    config.INSTRUMENT_A: "#2563eb",
    config.INSTRUMENT_B: "#dc2626",
}

TITLE = "MarketPulse — MSFT & GOOGL vs S&P 500"

PERIODS = {1: "1 mois", 3: "3 mois", 6: "6 mois", 12: "1 an"}  # nombre de mois : texte affiché
METRICS = {"base100": "Base 100", "ecart": "Écart avec l'indice"}


def select_period(aligned, months):
    """Garde les derniers mois. La première date gardée devient le départ des calculs."""
    end = aligned.index.max()
    return performance.filter_period(aligned, end - pd.DateOffset(months=months), end)


def build_figure(aligned, metric="base100"):
    """Construit le graphique des trois courbes sur les dates communes.

    metric="base100" : toutes les courbes partent de 100 au début de la période.
    metric="ecart"   : écart avec l'indice en points de %, l'indice reste donc à 0.
    """
    if metric == "ecart":
        curves = performance.relative_curve(aligned, config.BENCHMARK)
        reference = 0
        title = "Écart de performance avec le S&P 500"
        unit = "Écart en points de % (0 = comme l'indice)"
    else:
        curves = performance.rebase_100(aligned)
        reference = 100
        title = "Évolution comparée en base 100 (MSFT, GOOGL vs S&P 500)"
        unit = "Base 100 (100 = début de période)"

    fig = go.Figure()

    for ticker in config.TICKERS:
        label = f"{config.LABELS[ticker]} ({ticker})"
        fig.add_trace(
            go.Scatter(
                x=curves.index,
                y=curves[ticker],
                mode="lines",
                name=label,
                line={"color": COLORS[ticker], "width": 2.5},
                hovertemplate="%{x|%d/%m/%Y}<br>" + label + " : %{y:.2f}<extra></extra>",
            )
        )

    fig.add_hline(y=reference, line_dash="dot", line_color="#9ca3af")
    fig.update_layout(
        title=title,
        xaxis_title="Date (jours de bourse US)",
        yaxis_title=unit,
        legend_title="Instruments",
        hovermode="x unified",
        template="plotly_white",
        margin={"l": 60, "r": 30, "t": 60, "b": 50},
    )
    return fig


def build_kpi_cards(summary):
    """Construit les cartes KPI à partir de performance.summary_table (sans recalcul)."""
    order = [config.INSTRUMENT_A, config.INSTRUMENT_B, config.BENCHMARK]
    cards = []

    for ticker in order:
        row = summary.loc[ticker]
        perf_text = f"{row['performance']:+.2%}"
        if ticker == config.BENCHMARK:
            spread_text = "—"
        else:
            spread_text = f"{row['ecart_vs_indice'] * 100:+.2f} pp"

        vol_text = f"{row['volatilite_annuelle']:.2%}"
        mdd_text = f"{row['max_drawdown']:.2%}"

        cards.append(
            html.Div(
                id=f"kpi-{ticker}",
                style={
                    "flex": "1",
                    "minWidth": "240px",
                    "border": "1px solid #e5e7eb",
                    "borderTop": f"4px solid {COLORS[ticker]}",
                    "borderRadius": "8px",
                    "padding": "16px",
                    "backgroundColor": "#ffffff",
                },
                children=[
                    html.H3(
                        f"{config.LABELS[ticker]} ({ticker})",
                        style={"marginTop": "0", "marginBottom": "10px", "fontSize": "16px"},
                    ),
                    html.P(
                        f"Performance cumulée : {perf_text}",
                        style={"margin": "4px 0", "fontWeight": "600", "fontSize": "18px"},
                    ),
                    html.P(
                        f"Écart vs S&P 500 : {spread_text}",
                        style={"margin": "4px 0", "color": "#374151"},
                    ),
                    html.P(
                        f"Volatilité ann. : {vol_text} | Max drawdown : {mdd_text}",
                        style={"margin": "8px 0 0 0", "fontSize": "13px", "color": "#6b7280"},
                    ),
                ],
            )
        )

    return html.Div(
        id="kpi-cards",
        style={"display": "flex", "gap": "16px", "flexWrap": "wrap", "marginTop": "20px"},
        children=cards,
    )


def build_period_text(aligned, metric="base100"):
    """Rappelle la période affichée, la fréquence et l'unité."""
    unit = "points de %" if metric == "ecart" else "Base 100"
    start_date = aligned.index.min().strftime("%d/%m/%Y")
    end_date = aligned.index.max().strftime("%d/%m/%Y")
    return html.P(
        f"Période : {start_date} → {end_date} | "
        "Fréquence : quotidienne | "
        f"Unité : {unit} (clôtures ajustées, dates communes)",
        id="period-text",
        style={"color": "#4b5563", "marginTop": "0", "marginBottom": "12px"},
    )


def build_source_label(source):
    """Affiche d'où viennent les prix : vert pour Yahoo, orange pour l'échantillon."""
    is_live = source.startswith("LIVE")
    return html.P(
        f"Source des données : {source}",
        id="data-source",
        style={
            "display": "inline-block",
            "margin": "0 0 16px 0",
            "padding": "6px 12px",
            "borderRadius": "6px",
            "fontWeight": "600",
            "color": "#166534" if is_live else "#9a3412",
            "backgroundColor": "#dcfce7" if is_live else "#ffedd5",
        },
    )


def build_quality_text(prices, aligned):
    """Affiche les prix manquants par série et les dates retirées par l'alignement."""
    missing = performance.count_missing(prices)
    details = ", ".join(f"{config.LABELS[ticker]} : {missing[ticker]}" for ticker in config.TICKERS)
    removed = len(prices) - len(aligned)
    return html.P(
        f"Qualité des données : {len(aligned)} dates communes, {removed} date(s) retirée(s). "
        f"Prix manquants : {details}.",
        id="data-quality",
        style={"marginTop": "20px", "fontSize": "13px", "color": "#6b7280"},
    )


def build_error(error):
    """Message affiché à la place du graphique quand les données sont inutilisables."""
    return html.Div(
        id="data-error",
        style={
            "border": "1px solid #fecaca",
            "borderRadius": "8px",
            "padding": "16px",
            "backgroundColor": "#fef2f2",
            "color": "#991b1b",
        },
        children=[
            html.H3("Impossible d'afficher la comparaison", style={"marginTop": "0"}),
            html.P(str(error)),
            html.P(
                "Supprimer data/raw/prices.csv pour revenir à l'échantillon, "
                "ou relancer python scripts/download_data.py, puis redémarrer le dashboard."
            ),
        ],
    )


def build_controls():
    """Boutons pour choisir la période et la métrique."""
    return html.Div(
        style={"display": "flex", "gap": "32px", "flexWrap": "wrap", "marginBottom": "16px"},
        children=[
            html.Div(
                [
                    html.Strong("Période"),
                    dcc.RadioItems(
                        id="period",
                        options=[
                            {"label": text, "value": months} for months, text in PERIODS.items()
                        ],
                        value=12,
                        inline=True,
                    ),
                ]
            ),
            html.Div(
                [
                    html.Strong("Métrique"),
                    dcc.RadioItems(
                        id="metric",
                        options=[{"label": text, "value": name} for name, text in METRICS.items()],
                        value="base100",
                        inline=True,
                    ),
                ]
            ),
        ],
    )


def build_results(aligned, months, metric):
    """Graphique et indicateurs recalculés sur la période et la métrique choisies."""
    try:
        window = performance.align_series(select_period(aligned, months))
    except performance.AnalyticsError as error:
        return [build_error(error)]

    summary = performance.summary_table(window, config.BENCHMARK)
    return [
        build_period_text(window, metric),
        dcc.Graph(id="performance-chart", figure=build_figure(window, metric)),
        build_kpi_cards(summary),
    ]


def build_page(content):
    """Mise en page commune : le titre, puis le contenu."""
    return html.Div(
        style={
            "maxWidth": "1080px",
            "margin": "0 auto",
            "padding": "24px",
            "fontFamily": "system-ui, -apple-system, sans-serif",
            "color": "#111827",
        },
        children=[html.H1(TITLE, style={"marginBottom": "6px"}), *content],
    )


def create_app():
    """Charge les données et construit l'application Dash.

    Si les données sont absentes, abîmées ou insuffisantes, la page affiche un
    message clair à la place du graphique.
    """
    app = Dash(__name__)
    app.title = TITLE

    try:
        prices, source = loader.load_prices()
        aligned = performance.align_series(prices)
    except (loader.DataError, performance.AnalyticsError, ValueError) as error:
        # ValueError : pandas n'arrive pas à lire le CSV (fichier vide ou abîmé)
        app.layout = build_page([build_error(error)])
        return app

    app.layout = build_page(
        [
            build_source_label(source),
            build_controls(),
            html.Div(id="results"),  # rempli par update_results, dès l'ouverture de la page
            build_quality_text(prices, aligned),
        ]
    )

    @app.callback(
        Output("results", "children"),
        Input("period", "value"),
        Input("metric", "value"),
    )
    def update_results(months, metric):
        return build_results(aligned, months, metric)

    return app


def main():
    app = create_app()
    app.run(host="127.0.0.1", port=8050, debug=False)


if __name__ == "__main__":
    main()
