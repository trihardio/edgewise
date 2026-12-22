"""Is the venue's coin the same coin as the Binance perp? Compare the venue's close on its first day with the perp's close at that hour."""
import warnings; warnings.filterwarnings("ignore")
import time, requests
from venue import *
E=events(); v=pd.read_csv(R/"scripts/research/round19/events/data/venue_first.csv",parse_dates=["first"]); V={(a[0].upper(),c):f for a,c,f in v.itertuples(index=False)}
s=requests.Session(); s.headers["User-Agent"]="python-requests"; out=[]
def get(u,**p):
    for k in range(4):
        r=s.get(u,params=p,timeout=30)
        if r.status_code==200: return r.json()
        time.sleep(1+k)
KR={2020:1180,2021:1145,2022:1290,2023:1305,2024:1365,2025:1420,2026:1450}
for e in E.itertuples():
    c=base(e.sym); f=V[e.ven,c]; m=float(re.match(r"^(1000000|1000|1M)?",e.sym).group(1).replace("1M","1000000") if re.match(r"^(1000000|1000|1M)[A-Z]",e.sym) else 1)
    if e.ven=="C":
        z=None
        for q in ("USD","USDC"):
            z=get(f"https://api.exchange.coinbase.com/products/{c}-{q}/candles",granularity=86400,start=f.isoformat(),end=(f+pd.Timedelta(hours=23)).isoformat())
            if z: break
        px=z[-1][4] if z else np.nan; tc=f+pd.Timedelta(days=1); lo=f
    else:
        b="https://api.upbit.com/v1" if e.ven=="U" else "https://api.bithumb.com/v1"; tc=f+pd.Timedelta(days=1)
        z=get(b+"/candles/days",market="KRW-"+c,count=1,to=(f+pd.Timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%S")+("Z" if e.ven=="U" else ""))
        px=z[0]["trade_price"]/KR[f.year] if z else np.nan
        if z and z[0]["candle_date_time_utc"][:10]!=str(f.date()): tc=pd.Timestamp(z[0]["candle_date_time_utc"])+pd.Timedelta(days=1)
    k=T0.searchsorted(tc)-1; out.append((T0[e.i],e.ven,e.sym,f,tc,px*m/float(cl[k,e.j]))); time.sleep(.13)
d=pd.DataFrame(out,columns="t ven sym first cmp ratio".split()); d.to_csv(D/"collide.csv",index=False)
b=d[(d.ratio-1).abs()>.2]; print(len(d),d.ratio.isna().sum(),d.ratio.median()); print(b.to_string())
