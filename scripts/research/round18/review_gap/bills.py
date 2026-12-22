"""The book against 3-month Treasury bills (FRED DTB3, discount rate turned into a yield). Writes out_bills_<mode>.txt"""
import sys, numpy as np, pandas as pd, bt
mode=sys.argv[1]; D=bt.Data(mode); L=[]
b=pd.read_csv(bt.H/"cache/dtb3.csv",index_col=0,parse_dates=True).iloc[:,0]; b=pd.to_numeric(b,errors="coerce").dropna()/100
b=365*b/(360-91*b); b.index=b.index.tz_localize("UTC")
def rep(nm,**k):
    d,tr=bt.run(D,**k); r=d.E.resample("D").last(); r=(r/r.shift(1).fillna(1e5)-1); y=(b.shift(1).reindex(r.index,method="ffill"))/365; idle=(1-(d.spot/d.E).resample("D").mean())*y
    f=lambda x,m=None: (1+x).groupby(x.index.year).prod().sub(1).mul(100).round(2).to_dict()  # noqa: E731
    a=lambda x: ((1+x).prod()**(365.25/len(x))-1)*100  # noqa: E731
    L.append(f"{nm}: {a(r):.2f}%/yr, bills {a(y):.2f}%/yr, difference {a(r)-a(y):+.2f}; with bill interest on idle cash {a(r+idle):.2f}%/yr\n   book {f(r)}\n   bills {f(y)}\n   book+idle {f(r+idle)}")
    m=(r-y); L.append(f"   months ahead of bills {((1+m).resample('ME').prod()>1).mean()*100:.0f}% ; by quarter excess % "+" ".join(f"{str(i.year)[2:]}Q{i.quarter}:{v*100:+.1f}" for i,v in m.resample("QE").sum().items()))
    c=(d.margin_eq/d.short.where(d.short>0)); L.append(f"   futures-wallet equity / short notional, hourly with every coin at its hour high: min {c.min():.3f} on {c.idxmin():%F}, 1st percentile {c.quantile(.01):.3f}; spot share of account mean {(d.spot/d.E).mean():.2f} max {(d.spot/d.E).max():.2f}")
rep("1x cost"); rep("2x cost",k=2.0); rep("no crash exit",crash=False)
print("\n".join(L)); (bt.H/f"out_bills_{mode}.txt").write_text("\n".join(L)+"\n")
