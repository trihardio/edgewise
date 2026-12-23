"""(1) breadth by yields: is a weak market with falling yields different? (2) a constant-maturity 10-year rupiah bond from the ADB yields, and its trend."""
from dial import *
F,Y,cash,idx=load(); R=rank(feats(F,Y)); B=books(idx); un=pd.read_parquet(D/"gate1_10_ret.parquet")["none"].astype(float).reindex(idx); mix=B[["leaders","neural","trend","rescue"]].mean(axis=1); W=pd.read_parquet(D/"types_weekly.parquet")
sh=lambda x:x.mean()/x.std()*243**.5
for yn in ("y60","y20","idr60"):
    b=np.ceil(rank(F.br50.ewm(span=5).mean()).shift(2)*3); y=np.ceil(R[yn].shift(2)*3); print("==",yn,"rows breadth third (1 weak), columns",yn,"third (3 = yields or dollar falling); % a year/Sharpe")
    for n,r in (("next100",F.bs),("ungated leaders",un),("book mix",mix)):
        r=r["2008":].dropna(); print(f"{n:16s}"," || ".join(" ".join(f"{r[(b.reindex(r.index)==i)&(y.reindex(r.index)==j)].mean()*24300:4.0f}/{sh(r[(b.reindex(r.index)==i)&(y.reindex(r.index)==j)]):4.1f}" for j in (1,2,3)) for i in (1,2,3)))
    bw,yw=np.ceil(rank(F.br50.ewm(span=5).mean())*3).reindex(W.index),np.ceil(R[yn]*3).reindex(W.index); 
    for n in ("ret20 bottom","ret60 bottom","ret20 top","beta top"): print(f"{n:14s} %/week"," || ".join(" ".join(f"{100*W[n][(bw==i)&(yw==j)].mean():5.2f}" for j in (1,2,3)) for i in (1,2,3)))
# bond: yields as published (undo the two-day lag for the return, keep it for the signal)
a=pd.read_csv(D/"adb.csv",parse_dates=["date"]); a=a[a.s=="10yr"].drop_duplicates("date").set_index("date").v; a=a[a.index.dayofweek<5]
yy=a/100; dy=yy.diff(); n=pd.Series(a.index,a.index).diff().dt.days
def price(c,y,m=10.): k=np.arange(1,21); return (c/2*(1+y/2)**-k).sum()+(1+y/2)**-20.
br=pd.Series([np.nan]+[price(yy.iloc[i-1],yy.iloc[i])-1+yy.iloc[i-1]*n.iloc[i]/365*.9 for i in range(1,len(yy))],a.index).fillna(0)
print("daily autocorr of yield changes",[round(float(dy["2010":].autocorr(l)),2) for l in (1,2,3,5)],"by era lag1",[round(float(dy[s:e].autocorr(1)),2) for s,e in (("2010","2014"),("2015","2019"),("2020","2026"))])
cb=cash.reindex(br.index).fillna(0); print(line("bond held",br["2008":]),yrs(br["2008":])); print(line("cash",cb["2008":]+1e-9))
for n_ in (20,50,100,200):
    s=(a<a.rolling(n_).mean())*1.
    for lag in (2,4): p=s.shift(lag).fillna(0); z=(p*br+(1-p)*cb-p.diff().abs().fillna(0)*.002)["2008":]; print(line(f"bond when yield<ma{n_} lag{lag}",z),"over cash Sh",met(z-cb["2008":])["sh"],"moves/yr",round(float(p["2008":].diff().abs().sum()/19),1), {k:v for k,v in yrs(z).items() if k in(2013,2015,2018,2020,2022,2026)})
