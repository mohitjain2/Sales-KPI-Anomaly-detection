"""Build a self-contained HTML KPI dashboard from the Sales KPI project outputs."""
import csv, os, json, datetime as dt

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","outputs")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","dashboard","Sales_KPI_Dashboard.html")

# channel revenue
chan = []
with open(os.path.join(BASE, "revenue_by_channel.csv")) as f:
    for r in csv.DictReader(f):
        chan.append((r["Channel"], float(r["Revenue"])))
chan.sort(key=lambda x: -x[1])
total_rev = sum(c[1] for c in chan)

# daily kpi
days = []
with open(os.path.join(BASE, "daily_kpi.csv")) as f:
    for r in csv.DictReader(f):
        days.append(dict(date=r["Date"], rev=float(r["Revenue"]), z=float(r["Z"])))
anom = [d for d in days if abs(d["z"]) > 2]

# orders from daily_sales
orders = 0
with open(os.path.join(BASE, "daily_sales.csv")) as f:
    for r in csv.DictReader(f):
        orders += int(r["Orders"])
aov = total_rev / orders
top = chan[0]

# ---------- SVG: daily revenue line with anomaly markers ----------
W, H, PADL, PADR, PADT, PADB = 900, 300, 60, 20, 20, 40
xs = len(days)
mx = max(d["rev"] for d in days); mn = min(d["rev"] for d in days)
def X(i): return PADL + (W-PADL-PADR) * i/(xs-1)
def Y(v): return PADT + (H-PADT-PADB) * (1-(v-mn)/(mx-mn))
pts = " ".join(f"{X(i):.1f},{Y(d['rev']):.1f}" for i,d in enumerate(days))
gridlines = ""
for g in range(5):
    v = mn + (mx-mn)*g/4; y = Y(v)
    gridlines += f'<line x1="{PADL}" y1="{y:.1f}" x2="{W-PADR}" y2="{y:.1f}" class="grid"/>'
    gridlines += f'<text x="{PADL-8}" y="{y+4:.1f}" class="ytick">${v/1e3:.0f}K</text>'
anom_marks = ""
for d in anom:
    i = days.index(d)
    anom_marks += f'<circle cx="{X(i):.1f}" cy="{Y(d["rev"]):.1f}" r="5" class="anom"/>'
# month ticks
xticks = ""
for i,d in enumerate(days):
    if d["date"].endswith("-01"):
        mlabel = dt.date.fromisoformat(d["date"]).strftime("%b")
        xticks += f'<text x="{X(i):.1f}" y="{H-PADB+20:.1f}" class="xtick">{mlabel}</text>'

# ---------- SVG: channel bar chart ----------
BW, BH = 490, 230
bmax = max(c[1] for c in chan)
bars = ""; labels = ""
bar_w = 70; gap = 34; x0 = 70
colors = ["#0F3460","#2a5a8a","#5a86b3","#9fb9d4"]
for i,(name,val) in enumerate(chan):
    bh = (BH-50) * val/bmax
    x = x0 + i*(bar_w+gap); y = BH-30-bh
    bars += f'<rect x="{x}" y="{y:.1f}" width="{bar_w}" height="{bh:.1f}" rx="3" fill="{colors[i]}"/>'
    bars += f'<text x="{x+bar_w/2}" y="{y-6:.1f}" class="bval">${val/1e6:.1f}M</text>'
    labels += f'<text x="{x+bar_w/2}" y="{BH-12}" class="blabel">{name}</text>'

html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sales KPI Dashboard</title>
<style>
:root{{--bg:#f4f6fa;--card:#ffffff;--ink:#1A1A2E;--accent:#0F3460;--gray:#555;--line:#e2e8f0;--anom:#e4572e;}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:'Segoe UI',Calibri,system-ui,sans-serif;background:var(--bg);color:var(--ink);}}
.wrap{{max-width:1000px;margin:0 auto;padding:20px 16px 40px;}}
header{{background:var(--accent);color:#fff;border-radius:12px;padding:18px 22px;margin-bottom:16px;}}
header h1{{margin:0;font-size:20px;letter-spacing:.3px;}}
header p{{margin:4px 0 0;font-size:13px;opacity:.85;}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:16px;}}
.kpi{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;}}
.kpi .label{{font-size:11px;text-transform:uppercase;letter-spacing:.6px;color:var(--gray);}}
.kpi .val{{font-size:24px;font-weight:700;margin-top:4px;color:var(--accent);}}
.kpi .sub{{font-size:11px;color:var(--gray);margin-top:2px;}}
.panels{{display:grid;grid-template-columns:1fr;gap:16px;}}
.panel{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;}}
.panel h2{{margin:0 0 10px;font-size:13px;text-transform:uppercase;letter-spacing:.6px;color:var(--accent);}}
.row{{display:grid;grid-template-columns:1.3fr 1fr;gap:16px;}}
svg{{width:100%;height:auto;display:block;}}
.grid{{stroke:var(--line);stroke-width:1;}}
.ytick,.xtick{{fill:var(--gray);font-size:11px;}} .ytick{{text-anchor:end;}} .xtick{{text-anchor:middle;}}
.line{{fill:none;stroke:var(--accent);stroke-width:2;}}
.anom{{fill:var(--anom);stroke:#fff;stroke-width:1.5;}}
.bval{{fill:var(--ink);font-size:12px;font-weight:700;text-anchor:middle;}}
.blabel{{fill:var(--gray);font-size:11px;text-anchor:middle;}}
.legend{{font-size:11px;color:var(--gray);margin-top:6px;}}
.dot{{display:inline-block;width:9px;height:9px;border-radius:50%;background:var(--anom);margin-right:5px;vertical-align:middle;}}
.foot{{font-size:11px;color:var(--gray);margin-top:16px;text-align:center;}}
@media(max-width:720px){{.kpis{{grid-template-columns:repeat(2,1fr)}}.row{{grid-template-columns:1fr}}}}
</style></head><body><div class="wrap">
<header><h1>Sales Performance &amp; Anomaly Monitoring</h1>
<p>120-day view across 4 sales channels &middot; weekday-adjusted anomaly detection</p></header>

<div class="kpis">
<div class="kpi"><div class="label">Total Revenue</div><div class="val">${total_rev/1e6:.1f}M</div><div class="sub">120 days</div></div>
<div class="kpi"><div class="label">Orders</div><div class="val">{orders/1000:.0f}K</div><div class="sub">{orders:,} total</div></div>
<div class="kpi"><div class="label">Avg Order Value</div><div class="val">${aov:.0f}</div><div class="sub">per order</div></div>
<div class="kpi"><div class="label">Anomaly Days</div><div class="val">{len(anom)}</div><div class="sub">|z| &gt; 2, flagged</div></div>
</div>

<div class="panels">
<div class="panel"><h2>Daily Revenue &amp; Flagged Anomalies</h2>
<svg viewBox="0 0 {W} {H}" role="img" aria-label="Daily revenue line chart">
{gridlines}<polyline class="line" points="{pts}"/>{anom_marks}{xticks}
</svg>
<div class="legend"><span class="dot"></span>Anomaly day (revenue beyond 2 SD of its weekday norm)</div>
</div>

<div class="row">
<div class="panel"><h2>Revenue by Channel</h2>
<svg viewBox="0 0 {BW} {BH}" role="img" aria-label="Revenue by channel bar chart">{bars}{labels}</svg>
</div>
<div class="panel"><h2>Channel Mix</h2>
{"".join(f'<div style="margin:8px 0"><div style="display:flex;justify-content:space-between;font-size:13px"><span>{n}</span><span style="font-weight:700">{v/total_rev*100:.0f}%</span></div><div style="height:8px;background:#eef2f7;border-radius:4px;margin-top:3px"><div style="height:8px;width:{v/total_rev*100:.0f}%;background:{colors[i]};border-radius:4px"></div></div></div>' for i,(n,v) in enumerate(chan))}
<div class="sub" style="font-size:11px;color:var(--gray);margin-top:10px">Top channel: <b>{top[0]}</b> at {top[1]/total_rev*100:.0f}% of revenue</div>
</div>
</div>
</div>
<div class="foot">Built from a reproducible Python + SQL pipeline &middot; figures computed from the project dataset</div>
</div></body></html>"""

with open(OUT, "w") as f:
    f.write(html)
print("dashboard written:", OUT)
print(f"rev ${total_rev:,.0f} | orders {orders:,} | aov ${aov:.0f} | anomalies {len(anom)} | top {top[0]} {top[1]/total_rev*100:.0f}%")
