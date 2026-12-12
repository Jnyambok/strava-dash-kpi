"""Running KPI dashboard: Plotly + Dash on my Strava export (data.json)."""
import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

ORANGE, INK, GREY = "#fc4c02", "#222", "#8a8a8a"

raw = json.loads((Path(__file__).parent / "data.json").read_text())
runs = pd.DataFrame(raw["runs"]).assign(run_date=lambda d: pd.to_datetime(d.run_date))
fitness = pd.DataFrame(raw["fitness"]).assign(day=lambda d: pd.to_datetime(d.day))
LAST = runs.run_date.max()
PERIODS = {"Last 30 days": 30, "Last 90 days": 90, "Last 365 days": 365, "All time": None}


def fmt_pace(s):
    return f"{int(s // 60)}:{int(s % 60):02d}"


def kpis(df):
    """Return (label, value) pairs for a slice of runs."""
    if df.empty:
        return [("Runs", "0")]
    km = df.distance_km.sum()
    return [
        ("Distance", f"{km:,.0f} km"),
        ("Runs", f"{len(df)}"),
        ("Avg pace", f"{fmt_pace(df.moving_time_min.sum() * 60 / km)} /km"),
        ("Longest run", f"{df.distance_km.max():.1f} km"),
        ("Climbing", f"{df.elevation_gain_m.sum():,.0f} m"),
    ]


def style(fig, title):
    fig.update_layout(
        title=dict(text=title, x=0, font=dict(size=15, color=INK)),
        margin=dict(l=40, r=20, t=50, b=30), height=300,
        plot_bgcolor="white", paper_bgcolor="white", font=dict(color=INK),
        legend=dict(orientation="h", y=1.15, x=1, xanchor="right"),
    )
    fig.update_yaxes(gridcolor="#eee")
    return fig


def build(days):
    start = LAST - pd.Timedelta(days=days) if days else runs.run_date.min()
    df = runs[runs.run_date >= start]
    cards = [
        html.Div([html.Div(label, className="lbl"), html.Div(val, className="val")], className="card")
        for label, val in kpis(df)
    ]

    weekly = df.groupby(df.run_date.dt.to_period("W").dt.start_time).distance_km.sum()
    f1 = style(go.Figure(go.Bar(x=weekly.index, y=weekly.values, marker_color=ORANGE)), "Weekly distance (km)")

    fit = fitness[fitness.day >= start]
    f2 = go.Figure()
    for col, colour in [("fitness", ORANGE), ("fatigue", GREY), ("form", INK)]:
        f2.add_scatter(x=fit.day, y=fit[col], name=col, line=dict(color=colour, width=2))
    style(f2, "Fitness, fatigue and form")

    f3 = go.Figure(go.Scatter(x=df.distance_km, y=df.pace_s_per_km / 60, mode="markers",
                              marker=dict(color=ORANGE, opacity=0.7, size=8),
                              text=df.run_date.dt.strftime("%d %b %Y"), hovertemplate="%{text}<br>%{x} km<extra></extra>"))
    style(f3, "Every run: distance vs pace (min/km)")
    f3.update_yaxes(autorange="reversed")
    return cards, f1, f2, f3


app = Dash(__name__, title="Running KPIs")
server = app.server  # for gunicorn / hosting
app.layout = html.Div([
    html.H1("Running KPIs"),
    html.P("Plotly + Dash on my own Strava export. Pick a period; everything updates."),
    dcc.RadioItems(id="period", options=list(PERIODS), value="All time", inline=True),
    html.Div(id="cards", className="cards"),
    dcc.Graph(id="weekly"), dcc.Graph(id="fitness"), dcc.Graph(id="scatter"),
], style={"maxWidth": "960px", "margin": "0 auto", "padding": "24px", "fontFamily": "system-ui, sans-serif"})

app.index_string = app.index_string.replace(
    "</head>",
    "<style>.cards{display:flex;gap:12px;flex-wrap:wrap;margin:16px 0}"
    ".card{flex:1;min-width:140px;border:1px solid #ddd;border-radius:8px;padding:12px 16px}"
    ".lbl{color:#8a8a8a;font-size:13px}.val{font-size:26px;font-weight:700;color:#fc4c02}"
    "label{margin-right:16px}</style></head>",
)


@app.callback(Output("cards", "children"), Output("weekly", "figure"),
              Output("fitness", "figure"), Output("scatter", "figure"), Input("period", "value"))
def update(period):
    return build(PERIODS[period])


if __name__ == "__main__":
    app.run(debug=True)
