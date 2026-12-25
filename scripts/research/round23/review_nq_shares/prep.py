"""Review of nq_shares: sessions of 78 five-minute bars for QQQ and SPY from LSE's raw files, plus Yahoo's daily bars as a second source."""
import numpy as np, pandas as pd, yfinance as yf
from pathlib import Path
H=Path(__file__).resolve().parent; RAW=H.parent/"nq_shares/data"
for s in ("QQQ","SPY"):
    y=yf.download(s,start="2016-12-01",end="2026-12-26",auto_adjust=False,actions=True,progress=False)
    y.columns=[c[0] if isinstance(c,tuple) else c for c in y.columns]; y.index=pd.to_datetime(y.index).tz_localize(None)
    y.to_parquet(H/f"data/{s}_yahoo.parquet")
    out=[]
    for yr in range(2016,2027):
        p=next((q for q in (RAW/f"{s}_1m_{yr}.parquet",RAW/f"{s}_5m_{yr}.parquet") if q.exists()),None)
        d=pd.read_parquet(p,columns=["time","open","high","low","close","volume"])
        t=pd.to_datetime(d["time"],utc=True).dt.tz_convert("America/New_York"); m=(t.dt.hour*60+t.dt.minute).to_numpy()
        ok=(m>=570)&(m<960); d=d[ok]; t=t[ok]; m=m[ok]
        d=d.assign(day=t.dt.date.to_numpy(),k=(m-570)//5,off=(m-570)%5)
        d["pv"]=(d.high+d.low+d.close)/3*d.volume
        dup=d.duplicated(["day","k","off"]).sum()
        g=d.groupby(["day","k"]).agg(o=("open","first"),h=("high","max"),l=("low","min"),c=("close","last"),v=("volume","sum"),pv=("pv","sum"))
        if "1m" in p.name: g["o1"]=d[d.off==1].groupby(["day","k"]).open.first()
        else: g["o1"]=np.nan
        out.append(g); print(s,yr,p.name,len(g),"dups",dup,"nonpos",int((d[["open","high","low","close"]]<=0).any(axis=1).sum()),"zero vol",int((d.volume<=0).sum()))
    g=pd.concat(out).reset_index(); days=sorted(g.day.unique())
    A={c:g.pivot(index="day",columns="k",values=c).reindex(columns=range(78)).to_numpy(float) for c in ("o","h","l","c","v","pv","o1")}
    n=(~np.isnan(A["c"])).sum(1); D=pd.DatetimeIndex(pd.to_datetime(days))
    np.savez(H/f"data/{s}.npz",days=D.strftime("%Y-%m-%d").to_numpy().astype("U10"),n=n,**A)
    print(s,"sessions",len(D),"full",(n==78).sum(),"odd days",[(str(a),int(b)) for a,b in zip(days,n) if b!=78][:60])
    miss=[x.date().isoformat() for x in y.index if x not in set(D) and x>=D[0]]; extra=[x.date().isoformat() for x in D if x not in set(y.index)]
    print("in Yahoo not LSE",miss,"in LSE not Yahoo",extra)
    j=pd.DataFrame({"o":A["o"][:,0],"c":pd.DataFrame(A["c"]).ffill(axis=1).iloc[:,-1].to_numpy()},index=D).join(y[["Open","Close"]],how="inner")
    for a,b in (("o","Open"),("c","Close")):
        e=(j[a]/j[b]-1)*1e4; print(s,a,"vs Yahoo bp by year abs mean/max",{k:(round(v.abs().mean(),2),round(v.abs().max(),1),round(v.mean(),2)) for k,v in e.groupby(e.index.year)})
    print("last price",j.tail(1).to_string()); print("dividends",(y["Dividends"]>0).sum(),y["Dividends"].sum(),"splits",y["Stock Splits"].abs().sum())
