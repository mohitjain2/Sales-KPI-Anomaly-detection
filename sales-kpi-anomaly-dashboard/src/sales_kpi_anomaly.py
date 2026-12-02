"""
General Project 2: Sales Revenue KPI Dashboard & Anomaly Detection (retail / e-commerce)
Synthetic daily sales by channel -> revenue KPIs, top channel, and anomaly-day
detection (weekday-adjusted z-score). Same skills as a toll KPI scorecard.
"""
import os, numpy as np, pandas as pd, datetime as dt
np.random.seed(67)
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","outputs"); os.makedirs(OUT, exist_ok=True)

start=dt.date(2026,6,1); days=120
channels=["Web","Mobile App","Marketplace","Retail Store"]
ch_w={"Web":1.0,"Mobile App":1.3,"Marketplace":0.8,"Retail Store":0.7}
rows=[]
for d in range(days):
    date=start+dt.timedelta(days=d); wd=date.weekday()
    wk=1.15 if wd>=5 else 1.0
    promo_day=np.random.rand()<0.06
    for ch in channels:
        base=1200*ch_w[ch]*wk
        orders=max(0,int(np.random.normal(base,base*0.12)*(1.6 if promo_day else 1.0)))
        aov=max(5,np.random.normal(48,6))
        rows.append([date.isoformat(),wd,ch,orders,round(orders*aov,2)])
df=pd.DataFrame(rows,columns=["Date","Weekday","Channel","Orders","Revenue"])
df.to_csv(os.path.join(OUT,"daily_sales.csv"),index=False)

total_rev=df["Revenue"].sum(); total_orders=int(df["Orders"].sum())
by_ch=df.groupby("Channel")["Revenue"].sum().sort_values(ascending=False)
top_ch=by_ch.index[0]; top_share=by_ch.iloc[0]/by_ch.sum()*100
daily=df.groupby(["Date","Weekday"])["Revenue"].sum().reset_index()
daily["Expected"]=daily.groupby("Weekday")["Revenue"].transform("mean")
daily["Z"]=((daily["Revenue"]-daily["Expected"])/(daily["Revenue"]-daily["Expected"]).std()).round(2)
anom=daily[daily["Z"].abs()>2]
by_ch.round(0).to_csv(os.path.join(OUT,"revenue_by_channel.csv"))
daily.to_csv(os.path.join(OUT,"daily_kpi.csv"),index=False)

print("=== GENERAL PROJECT 2 (Sales KPI & Anomaly) ===")
print(f"Period: {days} days | Orders: {total_orders:,} | Revenue: ${total_rev:,.0f} | AOV ${total_rev/total_orders:.0f}")
print(f"Top channel: {top_ch} ({top_share:.0f}% of revenue)")
print(f"Anomaly days flagged (|z|>2, weekday-adjusted): {len(anom)}")
