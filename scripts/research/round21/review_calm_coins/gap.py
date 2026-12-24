"""Why my rebuild and the lab differ on the same start day; then: act a day late; leverage."""
import sys;sys.path.insert(0,"scripts/research/round21/review_calm_coins")
from sim import *
import glob
Lb=pd.concat([pd.read_parquet(f"scripts/research/round21/calm_coins/data/gated_vol{w}.parquet") for w in(30,90,180)],axis=1); Lb=Lb[Lb.index>="2020-07-01"]
V=pd.read_parquet(R+"V_lab.parquet"); mp={}
for v in GRID: mp["/".join(map(str,v))]=next(c for c in Lb if c.split("|")[0]==f"vol{v[0]}" and int(c.split("|")[1])==v[1] and float(c.split("|")[2])==v[2] and float(c.split("|")[3])==v[3] and c.split("|")[4]==v[4])
Lm=pd.DataFrame({k:Lb[c] for k,c in mp.items()}).reindex(V.index)
co=pd.Series({k:V[k].corr(Lm[k]) for k in V}); an=lambda X:(1+X[X.index.year>=2022]).prod()**(365/(X.index.year>=2022).sum())-1
g=pd.Series([k.split("/")[-1] for k in V],V.columns); d=(an(V)-an(Lm))*100
print("corr by gate",co.groupby(g).min().round(3).to_dict(),"mean cagr mine-lab by gate",d.groupby(g).mean().round(2).to_dict())
def pick(S,P):
    o=[]
    for y in range(2022,2027):
        p=S[S.index.year<y]; c=(p.mean()/p.std()).nlargest(5).index; o.append(P.loc[P.index.year==y,c].mean(axis=1))
    return pd.concat(o)
for n,S,P in(("lab picks, lab returns",Lm,Lm),("lab picks, my returns",Lm,V),("my picks, lab returns",V,Lm),("my picks, my returns",V,V)): print(n,stats(pick(S,P)))
m=M("lab"); name=lambda v:"/".join(map(str,v))
sh=lambda a:np.r_[a[:1],a[:-1]]
for w in m.vol: m.vol[w]=sh(m.vol[w])
m.liq=sh(m.liq); m.age=sh(m.age); m.bull=sh(m.bull); m.bullok=sh(m.bullok); m.ab=sh(m.ab); m.U={u:[m.univ(i,u) for i in range(len(m.idx))] for u in(100,200)}
print("one day late",stats(chain(pd.DataFrame({name(v):m.version(*v) for v in GRID}))),flush=True)
c=pd.read_csv(R+"corrected_all.csv",index_col=0,parse_dates=True).ret
print("corrected",stats(c),"1.5x",stats(1.5*c)); mo=(1+c).resample("ME").prod()-1; print("months up",round((mo>0).mean(),2),"t",round(c.mean()/c.std()*len(c)**.5,2))
c.to_csv("scripts/research/round21/review_calm_coins/returns_calm_in_bulls_corrected.csv",index_label="date")
