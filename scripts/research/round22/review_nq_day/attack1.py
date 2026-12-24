from rebuild import *
import warnings; warnings.filterwarnings("ignore")
X=panel(); P=[c for c in X if "band_all" not in c]
def book(X,P=P,ys=range(2020,2027)):
    W=weights(X[P],ys); Y=X[X.index.year>=ys[0]][P]; w=W.loc[Y.index.year].set_index(Y.index); return Y*w
def line(t,b):
    r=b.sum(axis=1); s=stats(r); q=stats(r[r.index.year>=2023]); print(t.ljust(34),s["cagr"],s["sharpe"],s["dd"],"| 23-26",q["cagr"],q["sharpe"],q["dd"],"| 2026",s["years"][2026])
B=book(X); base=B.sum(axis=1); line("base",B)
H=pd.to_datetime(["2020-03-09","2020-03-12","2020-03-16","2020-03-18"]); print("halt days\n",(B.loc[H]*100).round(2).to_string())
Z=X.copy(); Z.loc[H,[c for c in P if "night" not in c]]=0; line("no day trades on halt days",book(Z))
print("top contributions"); t=base.sort_values(ascending=False)
print((t.head(12)*100).round(2).to_dict())
for n in (10,20,50): r=base.copy(); r[t.index[:n]]=0; s=stats(r); print("without best",n,s["cagr"],s["sharpe"])
N=B[["night_NQ","night_ES"]].sum(axis=1); print("night best",(N.sort_values().tail(8)*100).round(2).to_dict(),"worst",(N.sort_values().head(6)*100).round(2).to_dict())
for y0,y1,l in ((2020,2020,"2020"),(2020,2022,"20-22"),(2021,2022,"21-22"),(2023,2026,"23-26")):
    q=base[(base.index.year>=y0)&(base.index.year<=y1)]; print(l,"t-stat",round(q.mean()/q.std()*len(q)**.5,2),"n",len(q),"active",(q!=0).sum())
# market exposure
for m in ("NQ","ES"):
    g=np.load(HERE/f"data/{m}.npz",allow_pickle=True); f=g["full"]; c=pd.Series(g["C" if "C" in g else "c"][f][:,-1],index=pd.to_datetime(g["days"][f])); j=pd.Series(np.nancumsum(g["jump"]),index=pd.to_datetime(g["days"]))
    X["bh_"+m]=(np.exp(np.log(c)-j.reindex(c.index))).pct_change().fillna(0)
Y=X[X.index.year>=2020]; bh=(Y.bh_NQ+Y.bh_ES)/2; print("buy hold 50/50",stats(bh))
for l,r in (("book",base),("day",base-N),("night",N)):
    for y0 in (2020,2023):
        a=r[r.index.year>=y0]; b=bh[bh.index.year>=y0]; be=a.cov(b)/b.var(); e=a-be*b; print(l,y0,"beta",round(be,2),"corr",round(a.corr(b),2),"alpha %/yr",round(e.mean()*25200,1),"alpha SR",round(e.mean()/e.std()*252**.5,2))
Y[["bh_NQ","bh_ES"]].to_csv(HERE/"data/bh.csv")
