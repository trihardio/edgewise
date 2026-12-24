from fs import *; import glob
x = pd.read_parquet(ME.parents[3] / "data/cache/brief/idx_official.parquet", columns=["date","code","open","close","prev","volume","value","high","low","bid","offer"]); x["date"]=pd.to_datetime(x.date)
j=list(COLS).index("IDX:BBRI")
for d in ("2024-03-05","2025-08-05","2026-12-21"):
    t=at(d); o=x[(x.date==IDX[t])&(x.code=="BBRI")]; print(o.to_string(index=False)); print(IDX[t].date(),{k:float(m(k)[t,j]) for k in ("O","H","L","C","R","tick","v20")}, "VW",float(d_("VW")[t,j]))
# where the official open is there, is the panel's open the same?
pos={s[4:]:k for k,s in enumerate(COLS)}; y=x[(x.open>0)&x.code.isin(pos)&x.date.isin(IDX)]; a=IDX.get_indexer(y.date); b=y.code.map(pos).to_numpy(); O,C,R=m("O"),m("C"),m("R")
po=O[a,b]/C[a,b]*y.close.to_numpy(); e=po/y.open.to_numpy()-1; u=m("U")[a,b]
for q in range(2021,2027):
    k=(YR[a]==q)&u; print(q,k.sum(),"panel open = official open %",round(100*np.mean(np.abs(e[k])<.002),1),"mean abs diff %",round(100*np.nanmean(np.abs(e[k])),2), "official open==prev %",round(100*np.mean(y.open.to_numpy()[k]==y.prev.to_numpy()[k]),1))
z=x[x.date>="2021-12-01"]; print(z.groupby(z.date.dt.year).apply(lambda g: pd.Series(dict(bid0=(g.bid<=0).mean(),off0=(g.offer<=0).mean(),nan=g.bid.isna().mean()))).round(2))
