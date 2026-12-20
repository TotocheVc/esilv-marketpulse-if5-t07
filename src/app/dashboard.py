"""Dashboard Dash MarketPulse : MSFT et GOOGL comparés au S&P 500.

Lancement :
    python -m src.app.dashboard
"""

import plotly.graph_objects as go
from dash import Dash, dcc, html

from src.analytics import performance
from src.data import config, loader

COLORS = {
    config.BENCHMARK: "#1f2937",
    config.INSTRUMENT_A: "#2563eb",
    config.INSTRUMENT_B: "#dc2626",
}


def build_figure(aligned):
    """Construit le graphique des trois courbes en base 100 sur les dates communes."""
    base100 = performance.rebase_100(aligned)
    fig = go.Figure()

    for ticker in config.TICKERS:
        label = f"{config.LABELS[ticker]} ({ticker})"
        fig.add_trace(
            go.Scatter(
                x=base100.index,
                y=base100[ticker],
                mode="lines",
                name=label,
                line={"color": COLORS[ticker], "width": 2.5},
                hovertemplate="%{x|%d/%m/%Y}<br>" + label + " : %{y:.2f}<extra></extra>",
            )
        )

    fig.add_hline(y=100, line_dash="dot", line_color="#9ca3af")
    fig.update_layout(
        title="Évolution comparée en base 100 (MSFT, GOOGL vs S&P 500)",
        xaxis_title="Date (jours de bourse US)",
        yaxis_title="Base 100 (100 = début de période)",
        legend_title="Instruments",
        hovermode="x unified",
        template="plotly_white",
        margin={"l": 60, "r": 30, "t": 60, "b": 50},
    )
    return fig


def create_app():
    """Charge les données et construit l'application Dash."""
    prices, _source = loader.load_prices()
    aligned = performance.align_series(prices)

    start_date = aligned.index.min().strftime("%d/%m/%Y")
    end_date = aligned.index.max().strftime("%d/%m/%Y")
    subtitle = (
        f"Période : {start_date} → {end_date} | "
        "Fréquence : quotidienne | "
        "Unité : Base 100 (clôtures ajustées, dates communes)"
    )

    app = Dash(__name__)
    app.title = "MarketPulse — MSFT & GOOGL vs S&P 500"
    app.layout = html.Div(
        style={
            "maxWidth": "1080px",
            "margin": "0 auto",
            "padding": "24px",
            "fontFamily": "system-ui, -apple-system, sans-serif",
            "color": "#111827",
        },
        children=[
            html.H1(
                "MarketPulse — MSFT & GOOGL vs S&P 500",
                style={"marginBottom": "6px"},
            ),
            html.P(
                subtitle,
                style={"color": "#4b5563", "marginTop": "0", "marginBottom": "20px"},
            ),
            dcc.Graph(id="performance-chart", figure=build_figure(aligned)),
        ],
    )
    return app


def main():
    app = create_app()
    app.run(host="127.0.0.1", port=8050, debug=False)


if __name__ == "__main__":
    main()
