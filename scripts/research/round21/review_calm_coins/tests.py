import sys,time;sys.path.insert(0,"scripts/research/round21/review_calm_coins")
from sim import *
rng=np.random.default_rng(7)
uni=sys.argv[1]; m=M(uni); V=pd.read_parquet(R+f"V_{uni}.parquet"); name=lambda v:"/".join(map(str,v)); c0=chain(V)
print("base",stats(c0)); y22=lambda r:r[r.index.year>=2022]
grid=lambda **k:pd.DataFrame({name(v):m.version(*v,**k) for v in GRID})
for k in(1,3,10,120): print("best",k,stats(chain(V,k)))
print("menu without gates",stats(chain(V,pool=[n for n in V if n.endswith("always")]))); print("only bull",stats(chain(V,pool=[n for n in V if n.endswith("bull")])))
w=c0[c0.index.year!=2024]; print("without 2024",stats(w),"without best 10 days",stats(c0.drop(c0.nlargest(10).index)))
mo=(1+c0).groupby([c0.index.year,c0.index.month]).prod()-1; print("months positive",round((mo>0).mean(),2),"days with a position",round((c0!=0).mean(),2))
b=m.D["close"]["BTCUSDT"].pct_change().reindex(c0.index); U=m.D["close"].pct_change(fill_method=None)
ew=pd.Series([np.nanmean(U.values[i][m.U[100][i]]) for i in range(len(m.idx))],index=m.idx).reindex(c0.index)
def reg(y,X):
    X=np.column_stack([np.ones(len(y))]+X);be,*_=np.linalg.lstsq(X,y,rcond=None);e=y-X@be;L=28;S=X*e[:,None];G=S.T@S
    for l in range(1,L+1): A=S[l:].T@S[:-l];G+=(1-l/(L+1))*(A+A.T)
    i=np.linalg.inv(X.T@X);se=np.sqrt(np.diag(i@G@i));return "alpha %.1f%%/y t %.2f betas %s"%(be[0]*36500,be[0]/se[0],be[1:].round(3))
print("chain on btc",reg(c0.values,[b.values])," on btc+coins",reg(c0.values,[b.values,ew.values]),"mean only",reg(c0.values,[]))
W=V[[n for n in V if n.endswith("bull")]].mean(axis=1); print("all 24 bull mean",stats(y22(W)),reg(y22(W).values,[b.values,ew.values]))
print("== every start day (4 accounts, shifted 0-6 days)",flush=True); A=[]
for o in range(7):
    v=V if o==0 else grid(off=o); c=chain(v); A.append(c); print(o,stats(c),flush=True)
A=pd.concat(A,axis=1).mean(axis=1); print("average of the 7",stats(A)); A.rename("ret").to_csv(R+f"chain_{uni}_allstarts.csv",index_label="date")
print("accounts reset to equal daily",stats(chain(grid(comb="mean")))); print("costs x2, stop 2% worse",stats(chain(grid(cm=2.0,sl=.02))),flush=True)
print("no funding",stats(chain(grid(rate=0.0)))); B=[name(v) for v in GRID if v[4]=="bull" and v[3]]
print("bull+stop versions, long side only / short side only"); 
for sd in(1,-1):
    v=pd.DataFrame({n:m.version(*g,side=sd) for n,g in zip([name(v) for v in GRID],GRID) if n in B}); print(sd,stats(y22(v.mean(axis=1))),reg(y22(v.mean(axis=1)).values,[b.values]))
print("== luck: gate moved in time (circular), mean of the 12 bull+stop versions, Sharpe 2022-26",flush=True)
base=y22(V[B].mean(axis=1)); keep=m.bull.copy(); on=m.t0; R0=[]
for sh in rng.integers(60,len(keep)-on-60,24):
    m.bull=np.r_[keep[:on],np.roll(keep[on:],sh)]; r=y22(pd.concat([m.version(*g) for g in GRID if name(g) in B],axis=1).mean(axis=1)); R0.append(r.mean()/r.std()*365**.5)
m.bull=keep; print("real",round(base.mean()/base.std()*365**.5,2),"shifted",np.sort(R0).round(2),flush=True)
print("== luck: random coins, same gate, stop, counts (90/100/.4)"); R1=[]
for z in range(24):
    def rp(i,w,u,sw):
        a,bb=m.picks(i,w,u,sw);x=rng.permutation(np.r_[a,bb]) if 0 else rng.permutation(m.U[u][i]);return x[:len(a)],x[len(a):len(a)+len(bb)]
    r=y22(m.version(90,100,.4,.5,"bull",pick=rp)); R1.append(r.mean()/r.std()*365**.5)
r=y22(V["90/100/0.4/0.5/bull"]); print("real",round(r.mean()/r.std()*365**.5,2),"random",np.sort(R1).round(2))
