from lib import *
m=load(); f=feats(m); y=m["C"].index.year
r=m["ret"]
print(m["C"].shape, m["C"].index.min(), m["C"].index.max())
tk=cost(m)
rows=[]
for yy in range(2003,2020):
    k=y==yy
    L=m["liq"][k]
    rows.append(dict(y=yy,sess=k.sum(),liq=L.sum(axis=1).mean(),mid=m["mid"][k].sum(axis=1).mean(),
      tick=100*np.nanmean(tk[k].where(L).to_numpy()),flat=((m["H"]==m["L"])[k].where(L)).stack().mean(),
      oc=((m["O"]==m["C"])[k].where(L)).stack().mean(), big=(r[k].abs().where(L)>0.36).sum().sum(),
      ew=100*((1+r[k].where(m["liq"].shift(1)[k].fillna(False).astype(bool)).mean(axis=1)).prod()-1), ihsg=100*(m["X"][k].iloc[-1]/m["X"][k].iloc[0]-1), bull=m["bull"][k].mean(), br=m["br50"][k].mean()))
print(pd.DataFrame(rows).round(2).to_string(index=False))
