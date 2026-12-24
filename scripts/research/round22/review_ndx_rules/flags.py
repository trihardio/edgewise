"""Own low-weight flags: member value / sum of member values with the 4.5%/48% cap, under 0.10% at two month-ends in a row; then the whole chain without anything from the lab except the December forecast."""
from own import *
import notice as nt
def weights():
    m=pd.read_parquet(D/"mcap.parquet"); m["d"]=pd.to_datetime(m.d); m["me"]=m.d.dt.strftime("%Y-%m"); m=m[m.dv>.1*m.mc]; M=members(); s=SPL(); m=m[~(m.symbol.map(s)>m.d)]; o=[]
    for k,g in m.groupby("me"):
        d=g.d.max(); g=g[g.d>=d-pd.Timedelta(days=4)]; mem=member_on(M,d+pd.Timedelta(days=1)); g=g[g.symbol.isin(mem)].drop_duplicates("symbol").set_index("symbol").mc
        for a in ("GOOG","GOOGL","FOX","FOXA"): 
            if a in g.index: g[a]/=2
        w=g/g.sum(); b=w>.045
        if w[b].sum()>.48: f=.40/w[b].sum(); r=(.60)/(1-w[b].sum()); w=w.where(~b,w*f).where(b,w*r)
        o.append(pd.DataFrame({"me":k,"t":w.index,"w":w.values*1e4,"n":len(w)}))
    return pd.concat(o)
def SPL():
    from picks import SP,factor
    s=SP.copy(); s["f"]=s.split_factor.map(factor); s["d"]=pd.to_datetime(s.report_date); s=s[(s.f<.99)&(s.d>="2012-01-01")]; return s.groupby("symbol").d.max()
if __name__=="__main__":
    w=weights(); w=w[~w.t.isin("KLAC CRWD SNDK SMCI FOX FOXA LBTYA LBTYK".split())]; print("members with a value, by year",w.groupby(w.me.str[:4]).n.mean().round(0).astype(int).to_dict()); p=w.pivot_table(index="me",columns="t",values="w"); f10=(p<10)&(p.shift()<10); f9=(p<9)&(p.shift()<10); F10=set(f10.index[f10.any(axis=1)]); F9=set(f9.index[f9.any(axis=1)])
    lab=FLAG["10bp"]; al=[x for x in p.index if "2015"<=x<"2026-05"]; print("flagged months 2015 on: mine",len([x for x in F10 if x in al]),"lab",len([x for x in lab if x in al]),"both",len([x for x in F10&lab if x in al]))
    print("mine since 2018:"," ".join(f"{k[2:]}:{','.join(f10.columns[f10.loc[k]][:4])}" for k in sorted(F10) if k>="2018")[:1700])
    nt.FLAG["10bp"],nt.FLAG["9bp"]=F10,F9; A=["PDD","ARM","AZN"]
    for ls in (0,1): q=mypicks(ls,0); ref2=q[(q.rk==1)]; c,k,_=chain(q,decs(A),f"all mine, listed classes={ls}"); print("   by year",(100*c.groupby(c.index.str[:4]).sum()).round(1).to_dict())
    chain(labpicks(),decs(),"lab line, my flags"); chain(rerank(labpicks(),A),decs(A),"lab line no ADS, my flags")
