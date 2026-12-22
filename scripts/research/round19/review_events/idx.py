"""Own rebuild of the IDX event book from the exchange's daily summaries and the idx.id title feed."""
import warnings; warnings.filterwarnings("ignore")
import pathlib, itertools, numpy as np, pandas as pd
R=pathlib.Path(__file__).resolve().parents[4]; D=pathlib.Path(__file__).parent/"data"; EV=R/"scripts/research/round19/events/data"
def tick(p): return np.select([p<200,p<500,p<2000,p<5000],[1,2,5,10],25)
def load():
    x=pd.read_parquet(R/"data/cache/brief/idx_official.parquet",columns=["date","code","prev","open","high","low","close","value"]); x["date"]=x.date.astype("datetime64[ns]"); x=x[x.code.str.len()==4].drop_duplicates(["date","code"],keep="last")
    m={c:x.pivot(index="date",columns="code",values=c).astype(float) for c in ("prev","open","high","low","close","value")}; ok=(m["value"].fillna(0)>0).sum(axis=1)>100; m={k:v[ok] for k,v in m.items()}
    m["tr"]=m["value"].fillna(0)>0; c=m["close"].where(m["close"]>0).ffill(); f=(m["prev"].where(m["prev"]>0)/c.shift()).where(lambda z:(z-1).abs()>1e-4,1.).fillna(1.)   # exchange's own reference price carries splits and rights
    m["cum"]=f.cumprod(); m["c"]=c; m["adj"]=c/m["cum"]; m["ma100"]=m["adj"].rolling(100,min_periods=60).mean(); m["v20"]=m["value"].fillna(0).rolling(20,min_periods=10).median(); m["f"]=f
    up=m["high"]/m["prev"]; dn=m["low"]/m["prev"]; one=m["high"]==m["low"]; m["lu"]=one&(up>1.05); m["ld"]=one&(dn<.935)
    r=m["adj"].pct_change(fill_method=None).clip(-.35,.35).where(m["v20"].shift()>1e9).mean(axis=1).fillna(0); ix=(1+r).cumprod(); m["gate"]=(ix>ix.rolling(100).mean()); m["mkt"]=r
    return m
def feed():
    a=pd.concat([pd.read_parquet(f,columns=["TglPengumuman","code","JudulPengumuman"]) for f in sorted((EV/"idx_ann").glob("*.parquet"))]); a["t"]=pd.to_datetime(a.TglPengumuman); a["title"]=a.JudulPengumuman.fillna(""); return a[["t","code","title"]].sort_values("t")
def fills(m,ts):
    Dt=m["close"].index; d=ts.dt.normalize()+pd.to_timedelta(((ts-ts.dt.normalize())>pd.Timedelta("8h45min")).astype(int),unit="D"); return Dt.searchsorted(d.values,"left")
def first(a,days): 
    p=a.groupby("code").t.shift(); return a[~((a.t-p)<pd.Timedelta(days=days))]
def sigP(m,a,ma=.05,minv=1e9,gate=False,pat="Rencana Penyampaian Laporan Keuangan"):
    e=first(a[a.title.str.contains(pat,case=False)],90); out=[]; Dt=m["close"].index
    for c,i in zip(e.code,fills(m,e.t)):
        if c not in m["close"].columns or i>=len(Dt) or i<1: continue
        if m["adj"][c].iat[i-1]>(1+ma)*m["ma100"][c].iat[i-1] and m["v20"][c].iat[i-1]>=minv and (not gate or m["gate"].iat[i-1]): out.append((i,c,"P",10**6))
    return out
def sigS(m,a):
    t=a.title.str.lower(); q=a[t.str.contains("stock split|pemecahan (?:nilai nominal )?saham|pemecahan nilai nominal")&~t.str.contains("reverse|penggabungan")]; e=first(q,120); out=[]
    for c,i in zip(e.code,fills(m,e.t)):
        if c not in m["close"].columns or i>=len(m["close"]) or i<1 or not m["v20"][c].iat[i-1]>=.5e9: continue
        f=m["f"][c].values[i:i+400]; x=np.where(f<.75)[0]; out.append((i,c,"S",i+x[0] if len(x) else 10**6))
    return out
def sigH(m,y=.08,before=60):
    v=pd.read_parquet(R/"scripts/research/round14/w1_idx_bear/cache/divs.parquet",columns=["day","sym","dividend"]); v=v[v.dividend>0]; v["code"]=v.sym.str.replace("IDX:",""); Dt=m["close"].index; out=[]
    for c,g in v.groupby("code"):
        if c not in m["close"].columns: continue
        ex=pd.DatetimeIndex(g.day).astype("datetime64[ns]"); last=-99
        for d,a in zip(ex,g.dividend):
            t=d+pd.Timedelta(days=364-before); i=Dt.searchsorted(t)
            if i<25 or i>=len(Dt) or (Dt[i]-t).days>20 or i-last<30: continue
            k=min(Dt.searchsorted(d),len(Dt)-1); fa=m["cum"][c].iat[i]/m["cum"][c].iat[k] if d>=Dt[0] else m["cum"][c].iat[i]; p=m["c"][c].iat[i-1]
            if y<=a*fa/p<=.6 and m["v20"][c].iat[i-1]>=1e9:
                n=ex[(ex>Dt[i])&(ex<Dt[i]+pd.Timedelta(days=120))]; out.append((i,c,"H",Dt.searchsorted(n[0]) if len(n) else 10**6)); last=i
    return out
def book(m,sig,slots=20,cap0=1e8,trail=.25,hold={"P":90,"S":60,"H":60},mult=1.,unknown="close",skip=()):
    n=len(m["close"]); cols={c:k for k,c in enumerate(m["close"].columns)}; A={k:m[k].values for k in ("open","high","low","close","prev","tr","lu","ld","v20","adj","cum","c")}; by={}
    for s in sorted(sig): by.setdefault(s[0],[]).append(s)
    cash=cap0; pos=[]; eq=np.full(n,np.nan); prev=cap0; T=[]
    def px(i,j,side): 
        o=A["open"][i,j]
        if o>0: return o
        return A["close"][i,j] if unknown=="close" else (A["high"][i,j] if side>0 else A["low"][i,j])
    for i in range(n):
        for p in pos:                                                   # split and rights factor: hold the same money through a reference change
            f=A["cum"][i,p["j"]]/p["cum"]; 
            if f!=1: p["q"]/=f; p["cum"]=A["cum"][i,p["j"]]
        keep=[]
        for p in pos:
            j=p["j"]; can=A["tr"][i,j] and not A["ld"][i,j]
            if p["go"] and can: o=px(i,j,-1); o-=tick(o)*mult; cash+=p["q"]*o*(1-.0025*mult); T.append((p["i"],i,p["c"],p["k"],p["q"]*o*(1-.0025*mult)/p["cost"]-1)); continue
            keep.append(p)
        pos=keep
        for s in by.get(i,[]):
            _,c,k,ex=s; j=cols[c]
            if (i,c) in skip or len(pos)>=slots or any(p["c"]==c for p in pos) or not A["tr"][i,j] or A["lu"][i,j]: continue
            o=px(i,j,1); o+=tick(o)*mult; z=min(prev/slots,.05*A["v20"][i-1,j],cash); q=int(z/(o*(1+.0015*mult))//100)*100
            if q<=0: continue
            cost=q*o*(1+.0015*mult); cash-=cost; pos.append(dict(i=i,j=j,c=c,k=k,ex=ex,q=q,cost=cost,cum=A["cum"][i,j],hi=0,go=False))
        keep=[]
        for p in pos:
            j=p["j"]; a=A["adj"][i,j]; p["hi"]=max(p["hi"],a)
            if p["k"]!="P" and i>=p["ex"]-1 and i>p["i"] and A["tr"][i,j] and not A["ld"][i,j]:
                o=A["close"][i,j]; o-=tick(o)*mult; cash+=p["q"]*o*(1-.0025*mult); T.append((p["i"],i,p["c"],p["k"],p["q"]*o*(1-.0025*mult)/p["cost"]-1)); continue
            if i-p["i"]>=hold[p["k"]]-1 or (p["k"]=="P" and a<=p["hi"]*(1-trail)): p["go"]=True
            keep.append(p)
        pos=keep; prev=eq[i]=cash+sum(p["q"]*A["c"][i,p["j"]] for p in pos)
    ix=m["close"].index; return pd.Series(eq,index=ix).pct_change().fillna(0),pd.DataFrame(T,columns="i o code k ret".split()).assign(t=lambda d:ix[d.i])
def st(r): e=(1+r).cumprod(); return dict(cagr=round(100*(e.iloc[-1]**(365.25/((r.index[-1]-r.index[0]).days+1))-1),1),sh=round(r.mean()/r.std()*245**.5,2),dd=round(100*(e/e.cummax()-1).min(),1))
yr=lambda r:((1+r).groupby(r.index.year).prod()-1).mul(100).round(1).to_dict()
if __name__=="__main__":
    m=load(); a=feed(); P=sigP(m,a); S=sigS(m,a); H=sigH(m); print("signals P",len(P),"S",len(S),"H",len(H))
    for nm,s in (("P",P),("S",S),("H",H),("P+S+H",P+S+H),("P gate",sigP(m,a,gate=True)),("P gate+S+H",sigP(m,a,gate=True)+S+H)):
        r,t=book(m,s); x=r["2023-07":]; w=t[t.t>="2023-07"]; print(nm,"2023-07+",st(x),"2024-26",st(r["2024":]),yr(x),"n",len(w),"mean %.1f med %.1f"%(100*w.ret.mean(),100*w.ret.median()))
    r,t=book(m,P+S+H); r["2024":].rename("ret").rename_axis("date").to_csv(D/"idx_fixed.csv"); t.to_csv(D/"idx_trades.csv",index=False); w=t[t.t>="2024"].sort_values("ret",ascending=False); print(w.head(12)[["t","code","k","ret"]].round(2).to_string(index=False))
    for nm,k in (("2x costs",dict(mult=2.)),("unknown open at day's worst price",dict(unknown="worst"))): x=book(m,P+S+H,**k)[0]["2024":]; print(nm,st(x),yr(x))
    top={(z.i,z.code) for z in w.head(10).itertuples()}; x=book(m,P+S+H,skip=top)[0]["2024":]; print("best 10 removed",st(x),yr(x)); print("market",st(m["mkt"]["2024":]),yr(m["mkt"]["2024":]))
