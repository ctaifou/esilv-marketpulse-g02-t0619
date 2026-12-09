"""MarketPulse Dash dashboard (TD11).

Regle d'architecture : le dashboard AFFICHE le snapshot, il ne l'acquiert
pas et ne recalcule aucun rendement. Le snapshot est construit une seule
fois dans create_app() ; les callbacks ne changent que la presentation
(theme, visibilite du benchmark, export).

Lancement depuis la racine du depot :
    python src/dashboard.py   ->  http://127.0.0.1:8050
"""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import plotly.graph_objects as go  # noqa: E402
from dash import Dash, Input, Output, dcc, html  # noqa: E402

from src.main import build_market_snapshot  # noqa: E402

THEMES = {
    "dark": {
        "background": "#0f172a",
        "card": "#1e293b",
        "text": "#e2e8f0",
        "muted": "#94a3b8",
        "border": "#334155",
        "instrument": "#38bdf8",
        "benchmark": "#f59e0b",
        "plotly_template": "plotly_dark",
        "button_label": "Light Mode",
        "button_bg": "#e2e8f0",
        "button_text": "#0f172a",
    },
    "light": {
        "background": "#f8fafc",
        "card": "#ffffff",
        "text": "#0f172a",
        "muted": "#475569",
        "border": "#cbd5e1",
        "instrument": "#0369a1",
        "benchmark": "#b45309",
        "plotly_template": "plotly_white",
        "button_label": "Dark Mode",
        "button_bg": "#0f172a",
        "button_text": "#f8fafc",
    },
}


def theme_from_clicks(n_clicks):
    """Parite du compteur : impair -> dark, pair -> light (n_clicks=1 au depart)."""
    return "dark" if (n_clicks or 0) % 2 == 1 else "light"


# ---------------------------------------------------------------- figure
def create_base_100_figure(snapshot, theme_name="dark", show_benchmark=True):
    """Graphique base 100 : instrument (+ benchmark optionnel) et repere 100."""
    theme = THEMES[theme_name]
    inst = snapshot["instrument_base_100"]
    bench = snapshot["benchmark_base_100"]

    dates = [row["date"] for row in inst]
    assert dates == [row["date"] for row in bench], "Series non alignees"

    hover = "Date : %{x}<br>Base 100 : %{y:.2f}<extra>%{fullData.name}</extra>"

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates, y=[row["value"] for row in inst],
        name=snapshot["instrument"], mode="lines",
        line={"color": theme["instrument"], "width": 2},
        hovertemplate=hover,
    ))
    if show_benchmark:
        fig.add_trace(go.Scatter(
            x=dates, y=[row["value"] for row in bench],
            name=snapshot["benchmark"], mode="lines",
            line={"color": theme["benchmark"], "width": 2},
            hovertemplate=hover,
        ))
    fig.add_hline(y=100, line_dash="dot", line_color=theme["muted"])

    fig.update_layout(
        template=theme["plotly_template"],
        paper_bgcolor=theme["card"],
        plot_bgcolor=theme["card"],
        font={"color": theme["text"]},
        title="Base 100 · comparaison",
        hovermode="x unified",
        margin={"l": 40, "r": 20, "t": 50, "b": 40},
        legend={"orientation": "h", "y": 1.08, "x": 1, "xanchor": "right"},
    )
    # Bonus 2 : selecteur de periode (n'affecte pas les KPI).
    fig.update_xaxes(
        type="date",
        rangeslider_visible=True,
        rangeselector=dict(
            buttons=[
                dict(count=7, label="7 j", step="day", stepmode="backward"),
                dict(step="all", label="Tout"),
            ],
            bgcolor=theme["border"],
            font={"color": theme["text"]},
        ),
    )
    return fig


# ---------------------------------------------------------------- rendu
def card_style(theme):
    return {
        "backgroundColor": theme["card"],
        "color": theme["text"],
        "border": f"1px solid {theme['border']}",
        "borderRadius": "10px",
        "padding": "14px 18px",
        "flex": "1",
        "minWidth": "180px",
    }


def render_header(snapshot, theme_name):
    theme = THEMES[theme_name]
    return html.Div(
        [
            html.H2("MarketPulse", style={"margin": "0"}),
            html.Span(
                f"{snapshot['provider']} | {snapshot['lookback']} | "
                f"{snapshot['interval']}",
                style={"color": theme["muted"]},
            ),
        ],
        style={"display": "flex", "gap": "16px", "alignItems": "baseline"},
    )


def _kpi(title, value, subtitle, theme):
    return html.Div(
        [
            html.Div(title, style={"color": theme["muted"], "fontSize": "13px"}),
            html.Div(value, style={"fontSize": "24px", "fontWeight": "600"}),
            html.Div(subtitle, style={"color": theme["muted"], "fontSize": "12px"}),
        ],
        style=card_style(theme),
    )


def render_kpis(snapshot, theme_name):
    """Trois KPI du snapshot + quatrieme carte : periode observee."""
    theme = THEMES[theme_name]
    series = snapshot["instrument_base_100"]
    return html.Div(
        [
            _kpi(snapshot["instrument"], f"{snapshot['instrument_return']:+.2f} %",
                 snapshot["instrument_name"], theme),
            _kpi(snapshot["benchmark"], f"{snapshot['benchmark_return']:+.2f} %",
                 snapshot["benchmark_name"], theme),
            _kpi("Relative performance",
                 f"{snapshot['relative_performance']:+.2f} pts",
                 f"{snapshot['instrument']} vs {snapshot['benchmark']}", theme),
            _kpi("Période observée", f"{len(series)} dates",
                 f"{series[0]['date']} → {series[-1]['date']}", theme),
        ],
        style={"display": "flex", "gap": "12px", "flexWrap": "wrap"},
    )


def render_latest_table(snapshot, theme_name, n=5):
    """Bonus 3 : les n dernieres dates communes."""
    theme = THEMES[theme_name]
    cell = {"padding": "6px 12px", "borderBottom": f"1px solid {theme['border']}",
            "textAlign": "right"}
    pairs = list(zip(snapshot["instrument_base_100"],
                     snapshot["benchmark_base_100"]))[-n:]
    header = html.Tr([html.Th("Date", style={**cell, "textAlign": "left"}),
                      html.Th(snapshot["instrument"], style=cell),
                      html.Th(snapshot["benchmark"], style=cell)])
    rows = [
        html.Tr([html.Td(a["date"], style={**cell, "textAlign": "left"}),
                 html.Td(f"{a['value']:.2f}", style=cell),
                 html.Td(f"{b['value']:.2f}", style=cell)])
        for a, b in pairs
    ]
    return html.Div(
        [html.Div("Dernières observations (base 100)",
                  style={"color": theme["muted"], "marginBottom": "8px"}),
         html.Table([header, *rows], style={"borderCollapse": "collapse",
                                            "width": "100%"})],
        style=card_style(theme),
    )


def snapshot_to_csv(snapshot):
    """Bonus 4 : CSV des series base 100 deja presentes dans le snapshot."""
    lines = [f"date,{snapshot['instrument']},{snapshot['benchmark']}"]
    for a, b in zip(snapshot["instrument_base_100"],
                    snapshot["benchmark_base_100"]):
        lines.append(f"{a['date']},{a['value']:.4f},{b['value']:.4f}")
    return "\n".join(lines) + "\n"


def button_style(theme):
    return {
        "backgroundColor": theme["button_bg"],
        "color": theme["button_text"],
        "border": "none",
        "borderRadius": "6px",
        "padding": "8px 14px",
        "cursor": "pointer",
    }


# ---------------------------------------------------------------- app
def create_app(snapshot=None):
    """Construit l'app. Le snapshot est calcule UNE seule fois ici."""
    if snapshot is None:
        snapshot = build_market_snapshot()

    app = Dash(__name__, title="MarketPulse")
    initial = theme_from_clicks(1)

    # Les controles (bouton, checklist, export) sont HORS de header-container
    # pour que leur etat (n_clicks, value) ne soit jamais reinitialise.
    app.layout = html.Div(
        id="page",
        children=[
            html.Div(
                [
                    html.Div(id="header-container",
                             children=render_header(snapshot, initial)),
                    html.Div(
                        [
                            dcc.Checklist(
                                id="visible-series",
                                options=[{"label": " Benchmark",
                                          "value": "benchmark"}],
                                value=["benchmark"],
                                inline=True,
                            ),
                            html.Button("Exporter CSV", id="export-btn",
                                        style=button_style(THEMES[initial])),
                            html.Button(THEMES[initial]["button_label"],
                                        id="theme-toggle-btn", n_clicks=1,
                                        style=button_style(THEMES[initial])),
                            dcc.Download(id="export-csv"),
                        ],
                        style={"display": "flex", "gap": "12px",
                               "alignItems": "center"},
                    ),
                ],
                style={"display": "flex", "justifyContent": "space-between",
                       "alignItems": "center", "flexWrap": "wrap",
                       "gap": "12px"},
            ),
            html.Div(id="kpi-container",
                     children=render_kpis(snapshot, initial),
                     style={"marginTop": "16px"}),
            html.Div(
                dcc.Graph(id="base-100-graph",
                          figure=create_base_100_figure(snapshot, initial)),
                id="graph-container",
                style={"marginTop": "16px"},
            ),
            html.Div(id="table-container",
                     children=render_latest_table(snapshot, initial),
                     style={"marginTop": "16px"}),
        ],
    )

    @app.callback(
        Output("page", "style"),
        Output("header-container", "children"),
        Output("kpi-container", "children"),
        Output("graph-container", "style"),
        Output("base-100-graph", "figure"),
        Output("table-container", "children"),
        Output("theme-toggle-btn", "children"),
        Output("theme-toggle-btn", "style"),
        Output("export-btn", "style"),
        Output("visible-series", "style"),
        Input("theme-toggle-btn", "n_clicks"),
        Input("visible-series", "value"),
    )
    def update_view(n_clicks, selected_values):
        theme_name = theme_from_clicks(n_clicks)
        theme = THEMES[theme_name]
        show_benchmark = "benchmark" in (selected_values or [])
        page_style = {
            "backgroundColor": theme["background"],
            "color": theme["text"],
            "minHeight": "100vh",
            "padding": "24px",
            "fontFamily": "system-ui, sans-serif",
        }
        graph_style = {"marginTop": "16px",
                       "border": f"1px solid {theme['border']}",
                       "borderRadius": "10px", "overflow": "hidden"}
        return (
            page_style,
            render_header(snapshot, theme_name),
            render_kpis(snapshot, theme_name),
            graph_style,
            create_base_100_figure(snapshot, theme_name, show_benchmark),
            render_latest_table(snapshot, theme_name),
            theme["button_label"],
            button_style(theme),
            button_style(theme),
            {"color": theme["text"]},
        )

    @app.callback(
        Output("export-csv", "data"),
        Input("export-btn", "n_clicks"),
        prevent_initial_call=True,
    )
    def export_csv(_n_clicks):
        return dict(content=snapshot_to_csv(snapshot),
                    filename="marketpulse.csv")

    return app


def main():
    app = create_app()
    app.run(debug=False, host="127.0.0.1", port=8050)


if __name__ == "__main__":
    main()
