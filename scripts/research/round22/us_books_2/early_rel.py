"""Companies whose results come out at least a week earlier than the year before (8-K item 2.02): what follows, for all sizes, and inside Filing Drift's picks."""
from us import *
import fd
W=RR/"round20/us_text/data"
def first(ts,lag=30):
    t=pd.Series(pd.to_datetime(ts)); d=t.values.astype("datetime64[D]"); m=(t.dt.hour*60+t.dt.minute).values; s=np.searchsorted(days,d); trad=(s<T)&(days[np.minimum(s,T-1)]==d); mid,aft=trad&(m+lag>=570)&(m+lag<955),trad&(m+lag>=955); return np.where(aft,s+1,s),~mid
def table():
    k=pd.read_parquet(W/"k8.parquet",columns=["j","et","items","am"]); k=k[k["items"].str.contains("2.02",regex=False)&~k.am.astype(bool)&(k.j>=0)].sort_values(["j","et"]); k["d"]=k.et.values.astype("datetime64[D]"); k=k.drop_duplicates(["j","d"]).reset_index(drop=True)
    key=k.j.values.astype("i8")*100000+k.d.values.astype("datetime64[D]").astype("i8"); want=key-364; dl=np.full(len(k),np.nan)
    a=np.searchsorted(key,want)
    for off in (-1,0):
        q=np.clip(a+off,0,len(k)-1); g=(key-key[q])-364; ok=(k.j.values[q]==k.j.values)&(np.abs(g)<=35); dl=np.where(ok&(np.isnan(dl)|(np.abs(g)<np.abs(np.nan_to_num(dl,nan=99)))),g,dl)
    k["dl"]=dl; dq=np.r_[999,np.diff(key)]; k["since"]=np.where(np.r_[False,k.j.values[1:]==k.j.values[:-1]],dq,999); s,op=first(k.et); k["s"],k["op"]=s,op; return k
def events(k):
    P,O,MC,DV=arr("P"),arr("O"),arr("MC"),arr("DV20"); k=k[(k.s>261)&(k.s<T)&(k.s<=LAST[k.j.values])].copy(); j,s=k.j.values.astype(int),k.s.values.astype(int); k["mc"],k["px"],k["dv"]=(np.array([M[a-1,b] for a,b in zip(s,j)],"f8") for M in (MC,P,DV)); o=np.array([O[a,b] for a,b in zip(s,j)],"f8"); k["eo"]=np.where(k.op&np.isfinite(o)&(o>.5)&(o<2),o,np.nan); k["ok"]=np.array([np.isfinite(RX[a,b]) for a,b in zip(s,j)]); return k[k.ok&(k.px>=2)&(k.mc>=5e7)].reset_index(drop=True)
if __name__=="__main__":
    k=table(); print("releases",len(k),"with a year-ago match",np.isfinite(k.dl).mean().round(2),"early <=-7",(k.dl<=-7).mean().round(3),"late >=7",(k.dl>=7).mean().round(3)); k=events(k); k=k[k.since>45].reset_index(drop=True); B=Book(k.j.values.astype(int),k.s.values,k.eo.values,np.full(len(k),.003),-k.dl.fillna(0).values); k.to_parquet(D/"rel.parquet"); y=yr[k.s.values]
    tt=lambda f,q: f"{len(f):5d} {100*f.mean():+.2f} v {100*q.mean():+.2f} t{(f.mean()-q.mean())/np.sqrt(f.var()/len(f)+q.var()/len(q)):+.1f}"
    for H in (5,21,63):
        F=B.fwd(H)
        for bn,(lo,hi) in {"50-300":(5e7,3e8),"300-2000":(3e8,2e9),"2bn+":(2e9,1e14)}.items():
            p=(k.mc>=lo)&(k.mc<hi)&np.isfinite(F)&np.isfinite(k.dl)&(y>=2012); z=lambda m:(F[p&m],F[p&~m]); print(H,bn,"<=-14",tt(*z(k.dl<=-14)),"| <=-7",tt(*z(k.dl<=-7)),"| -6..-3",tt(*z((k.dl>-7)&(k.dl<=-3))),"| >=7",tt(*z(k.dl>=7)),"| >=14",tt(*z(k.dl>=14)),flush=True)
    L,_=fd.load(); BB=fd.book(L); 
    ks=k.sort_values(["j","s"]); key=ks.j.values.astype("i8")*10000+ks.s.values; q=L["j"].astype("i8")*10000+np.maximum(L["i"],0); a=np.searchsorted(key,q,"right")-1; a0=np.maximum(a,0); m=(a>=0)&(ks.j.values[a0]==L["j"])&(q-key[a0]<=30); dl=np.where(m,ks.dl.values[a0],np.nan); np.save(D/"fd_reldl.npy",dl); F=BB.fwd(21)
    for bn,(lo,hi) in BANDS.items():
        for c in (0,.9,.95,.97,.98):
            p=L["ok"]&(L["mc"]>=lo)&(L["mc"]<hi)&(L["g"]>c)&np.isfinite(F)&(yr[np.maximum(L["i"],0)]>=2014); z=lambda x:(F[p&x],F[p&~x]); print("FD picks",bn,c,"release early <=-7",tt(*z(dl<=-7)),"| <=-5",tt(*z(dl<=-5)),"| >=7",tt(*z(dl>=7)),flush=True)
