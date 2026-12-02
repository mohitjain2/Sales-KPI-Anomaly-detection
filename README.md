# Sales KPI Dashboard & Anomaly Detection

An end-to-end analytics project: compute sales KPIs across channels, flag
anomalous days with a weekday-adjusted z-score, and render a self-service
HTML dashboard. Built in Python and SQL-style pandas on a synthetic dataset,
fully reproducible.

## Dashboard

![Dashboard preview](docs/dashboard_preview.png)

The built dashboard is included at
[`dashboard/Sales_KPI_Dashboard.html`](dashboard/Sales_KPI_Dashboard.html) —
open it in any browser.

## What it does

1. Generates **120 days** of synthetic daily sales across four channels
   (Web, Mobile App, Marketplace, Retail Store), with weekend uplift and
   occasional promo-day spikes.
2. Computes KPIs: total revenue, orders, average order value, revenue by channel.
3. Detects **anomaly days** using a **weekday-adjusted z-score** (each day
   compared to the mean for its weekday, so normal weekend swings are not
   flagged as anomalies).
4. Renders a self-service HTML dashboard with KPI tiles, a daily-revenue trend
   with anomaly markers, and channel breakdowns.

## Results (from the generated run)

| Metric | Value |
| --- | --- |
| Period | 120 days |
| Orders | 591,883 |
| Revenue | $28,362,538 |
| Average order value | $48 |
| Top channel | Mobile App (35% of revenue) |
| **Anomaly days flagged** | **7 (\|z\| > 2, weekday-adjusted)** |

### Revenue by channel

| Channel | Revenue | Share |
| --- | --- | --- |
| Mobile App | $9,804,564 | 35% |
| Web | $7,365,115 | 26% |
| Marketplace | $5,946,147 | 21% |
| Retail Store | $5,246,712 | 18% |

Figures are deterministic (fixed random seed); the values above come directly
from the generated `outputs/`.

## Run it

```bash
pip install -r requirements.txt
python src/sales_kpi_anomaly.py     # computes KPIs + anomalies -> outputs/
python src/build_dashboard.py       # builds dashboard/Sales_KPI_Dashboard.html
```

Outputs written to `outputs/`:
- `daily_sales.csv` — raw daily sales by channel
- `revenue_by_channel.csv` — revenue totals by channel
- `daily_kpi.csv` — daily revenue, expected value, and z-score

## Tech

Python, pandas, NumPy. Self-contained HTML/SVG dashboard (no external
dependencies). The KPI layer is designed to drop straight into Power BI or
Tableau from the same `outputs/` CSVs.

## Repo structure

```
sales-kpi-anomaly-dashboard/
├── src/
│   ├── sales_kpi_anomaly.py     # data + KPIs + anomaly detection
│   └── build_dashboard.py       # renders the HTML dashboard
├── dashboard/Sales_KPI_Dashboard.html
├── docs/dashboard_preview.png
├── outputs/                     # generated on run (gitignored)
├── requirements.txt
├── LICENSE
└── README.md
```

## Push to GitHub

```bash
git init
git add .
git commit -m "Sales KPI dashboard & anomaly detection"
git branch -M main
git remote add origin https://github.com/<your-username>/sales-kpi-anomaly-dashboard.git
git push -u origin main
```

> Data is synthetic and generated locally; no real sales data is used.
