# Running KPIs: a Plotly + Dash dashboard

A small interactive KPI dashboard built with **Plotly** and **Dash**, on my own Strava running data (127 runs, May 2025 to Nov 2026).

**Live: [strava-dash-kpi.onrender.com](https://strava-dash-kpi.onrender.com/)** (free tier, so the first load can take about 30 seconds)

![The dashboard](screenshot.png)

Pick a period (30 / 90 / 365 days or all time) and everything updates through one Dash callback:

- **KPI cards**: distance, runs, average pace, longest run, climbing
- **Weekly distance** bar chart
- **Fitness, fatigue and form** lines (training load model)
- **Every run**: distance vs pace scatter, with hover detail

## Run it

```bash
pip install -r requirements.txt
python app.py        # http://127.0.0.1:8050
pytest               # smoke tests for the KPI and chart logic
```

## How it works

- `data.json` is the output of my [Strava pipeline](https://github.com/Jnyambok/My-Strava-Running-Stats) (Python, BigQuery, dbt). This repo only does the presentation layer.
- `app.py` loads it with pandas, computes KPIs, builds Plotly `go.Figure` charts and wires them to one `dcc.RadioItems` input through a Dash callback.
- `server = app.server` exposes the Flask app, so it can be deployed with gunicorn (Render, Fly, etc.).

## Limits

Data is a static snapshot (refreshed by copying a new `data.json`), and styling is one inline CSS block. Fine for a small KPI view; a larger app would move to `assets/` and a database.
