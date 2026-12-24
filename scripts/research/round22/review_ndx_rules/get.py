"""Yahoo daily bars (raw open/close + dividend-adjusted close), one ticker at a time, into data/px/."""
import sys, time, yfinance as yf, pandas as pd
from pathlib import Path
D=Path(__file__).parent/"data"; (D/"px").mkdir(exist_ok=True)
def get(tk,start="2010-06-01"):
    f=D/"px"/f"{tk.replace('/','-')}.parquet"
    if f.exists(): return pd.read_parquet(f)
    try: d=yf.Ticker(tk).history(start=start,auto_adjust=False,actions=True)
    except Exception as e: print(tk,"ERR",str(e)[:80]); d=pd.DataFrame()
    time.sleep(.4)
    if len(d)==0: print(tk,"none",flush=True); return d
    d.index=d.index.tz_localize(None).normalize(); d.columns=[c.lower().replace(" ","_") for c in d.columns]
    d.to_parquet(f); return d
if __name__=="__main__":
    if sys.argv[1]=="leavers":
        t=pd.read_csv(D/"changes.csv",parse_dates=["date"]); t=t[t.date>="2012-01-01"]
        tk=sorted(set(t.rem.dropna())|set(t["add"].dropna()))+["QQQ","SPY","NQ=F","ES=F","TCOM","SATS","LSXMA","FWONA","FWONK","^IRX","SGOV","BIL","^NDX"]
    else: tk=open(sys.argv[1]).read().split()
    for x in tk:
        d=get(x)
        if len(d): print(x,d.index[0].date(),d.index[-1].date(),len(d),flush=True)
