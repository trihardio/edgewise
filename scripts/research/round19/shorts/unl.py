from base import *
L=Lab(); E=pd.read_csv(HERE/"out/unlock_events.csv",parse_dates=["day"]); E["day"]=E.day.dt.tz_localize("UTC")
Q=(L.age>180)&(L.qv.rank(axis=1,ascending=False)<=60); alt=L.net.where(Q).mean(axis=1).fillna(0)
ex=(-(L.net.where(L.live))).add(alt,axis=0)      # short coin, long alt basket, per day at open-to-open
raw=-(L.net.where(L.live)); X=ex.cumsum(); idx=L.o.index
def win(k,d,a,b):
    i=idx.get_indexer([d])[0]
    if i+a<1 or i+b>=len(idx) or i<0: return np.nan
    s=ex[k].iloc[i+a:i+b]; return s.sum() if s.notna().all() else np.nan
E["age"]=[L.age[k].get(d,np.nan) for k,d in zip(E.key,E.day)]; E["qv"]=[L.qv[k].get(d,np.nan) for k,d in zip(E.key,E.day)]
E=E[(E.qv>1e6)&E.age.notna()]; print(len(E))
W=[(-30,-14),(-14,0),(-7,0),(-3,0),(0,3),(0,7),(0,14),(0,30),(-14,14)]
rows=[]
for lo,hi in ((.005,.01),(.01,.02),(.02,.05),(.05,.15),(.15,50)):
    for per,(a0,z0) in {"d":("2020","2024-07"),"f":("2024-07","2027")}.items():
        e=E[(E.cliff>=lo)&(E.cliff<hi)&(E.day>=a0)&(E.day<z0)&(E.age>60)]
        r=[f"{lo}-{hi}",per,len(e)]
        for a,b in W:
            v=pd.Series([win(k,d,a,b) for k,d in zip(e.key,e.day)],e.day.values).dropna(); g=v.groupby(level=0).mean()
            r.append(f"{v.mean()*100:+.1f}({g.mean()/g.std()*len(g)**.5:+.1f})")
        rows.append(r)
print(pd.DataFrame(rows,columns=["cliff","per","n"]+[f"{a},{b}" for a,b in W]).to_string(index=False))
# control: any day same coins
e=E[E.age>60]; ks=e.key.unique(); print("ctrl per day all days of these coins bps d/f",[round(ex.loc[a:b,ks].where(L.age[ks]>60).stack().mean()*1e4,1) for a,b in (("2020","2024-06"),("2024-07","2026-12"))])
