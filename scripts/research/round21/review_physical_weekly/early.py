"""Untouched years: inspections against the season on the same futures, 1986-1994, from round 19's price file."""
from core import *
M19=H.parents[1]/"round19/macro/data"
px=pd.read_parquet(M19/"e_px.parquet",columns=MK).astype(float); ch=pd.read_parquet(M19/"e_chg.parquet",columns=MK).astype(float); r=(ch/px.ffill(limit=10).shift(1).abs())["1983":]; r=r[r.index.dayofweek<5]; r.index=r.index.astype("datetime64[ns]")
B=Fut(); print("same prices as the lab's file after 1990:",{c:round(r[c]["1990":].corr(B.r[c]),4) for c in MK})
print("first day",r.notna().idxmax().astype(str).to_dict())
Z=Fut.__new__(Fut); Z.r=r; Z.m=B.m; Z.days=r.index; Z.live=r.notna()&(r.abs().rolling(20,min_periods=1).sum()>0); Z.vol=r.ewm(span=60,min_periods=40).std()*ANN
Z.c=pd.DataFrame(np.outer(np.full(len(r),3.),B.m.costbp.values/1e4),r.index,MK); Z.roll=Z.c*(2*B.m.ryr.values/252)
V=versions(dayset=Z.days)
for k in ("insp4","insp13","insp26","insp52","inspB"):
    y=Z.pnl(Z.weight(V[k])); yg=Z.pnl(Z.weight(V[k]),0.); s=lambda q:round(q.mean()/q.std()*ANN,2)
    print(k,str(y.ne(0).idxmax())[:10],{f"{a}-{b}":(s(yg[a:b]),s(y[a:b])) for a,b in (("1986","1989"),("1990","1993"),("1986","1994"),("1995","2009"))},"(gross, net)")
