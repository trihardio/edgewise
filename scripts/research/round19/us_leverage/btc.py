"""Add a bitcoin trend sleeve (1x fund, or 2x fund with 10%/yr drag). Filled one full day late. Bitcoin joins after 3 years of data (2018)."""
import uni
from uni import *
from stack import ew
b=A["BTC-USD"].dropna(); b=b.reindex(P.index); P["BTC"]=b.pct_change(fill_method=None); I["BTC"]=(1+P["BTC"].fillna(0)).cumprod()
lib.R["BTC1"]=P["BTC"]-.0025/252; lib.R["BTC2"]=(2*P["BTC"]-P["cash"]-.10/252).clip(lower=-.95)
for k in("BTC1","BTC2"): lib.ON[k]=lib.R[k]; lib.ID[k]=0.
o,(d,p)=engine(["NDX","SOX","SPX","LTB","GLD"],["NDX","SOX","SPX"],sub(["NDX","SOX","SPX","LTB","GLD"],["NDX","SOX","SPX"],"NDX"))
px=I["BTC"].where(P["BTC"].notna()); tr=sum((px>px.rolling(n).mean())*1. for n in(20,50,100,200))/4; hold=px.notna()*1.
rows=[]; res={}
for nm,s in(("trend",tr),("hold",hold)):
    e=(s*(.2/ew(P["BTC"],32))).fillna(0); e=e.where(e.index>="2018",0)
    for cap,fund in((1.,"BTC1"),(2.,"BTC2")):
        U2=["NDX","SOX","SPX","LTB","GLD","BTC"]; CAPM=pd.Series({**{u:3. for u in U2},"GLD":2.,"BTC":cap}); FUND["BTC"]=fund
        for m in(stack,s5,ens): m.U=U2; m.CAPM=CAPM; m.RU=P[U2]; m.FUND=FUND
        for share in(0,.2,.35):
          for k,tv in((2,.5),(4,.8)):
            E=((d+p)/2*(1-share)).assign(BTC=e*share); w=ens.cap_book(E,k,tv); r=run_open(w)[0]; z=st(r,"2018"); n=f"btc {nm} x{cap:.0f} share{share} k{k}"; res[n]=r; rows.append(("btc",n,"2018",z)); print(n.ljust(30),list(z.values()),years(r["2018":]).round(0).astype(int).tolist(),"w",round(w[fund]["2018":].mean(),2))
log(rows)
