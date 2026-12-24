import sys; sys.path.insert(0,str(__import__("pathlib").Path(__file__).resolve().parents[1]))
from gx1 import *
P=GP("crypto"); f=P.raw["funding"]; l=P.raw["last_funding_rate"]*3; m=f.notna()&l.notna(); a,b=f.to_numpy()[m.to_numpy()],l.to_numpy()[m.to_numpy()]
print(len(P.cols),"funding real v last*3: n",len(a),"mean",a.mean().round(6),b.mean().round(6),"corr",np.corrcoef(a,b)[0,1].round(2),"ratio of abs sums",(np.abs(a).sum()/np.abs(b).sum()).round(2))
r=P.raw["o"].shift(-1)/P.raw["o"]-1; k=(P.raw["sum"]>0)&np.isfinite(P.ret); q=np.corrcoef(r.to_numpy()[k.to_numpy()&np.isfinite(r.to_numpy())],P.ret[k.to_numpy()&np.isfinite(r.to_numpy())])[0,1]; print("corr of daily returns, candles v mark",round(q,3))
x=np.abs(np.nan_to_num(P.ret)); i=np.argwhere(x>1)[:15]; print([(P.cols[j],str(P.idx[t].date()),round(float(P.ret[t,j]),1),int(P.med1[t,j]) if P.med1[t,j]==P.med1[t,j] else 0) for t,j in i])
print("trading by year",{y:int((np.isfinite(P.ret[P.idx.year==y])).sum(1).mean()) for y in (2023,2024,2025,2026)},"median volume",{y:int(np.nanmedian(P.med1[P.idx.year==y])) for y in (2023,2024,2025,2026)})
