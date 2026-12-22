"""facts()/scores()/choose() against the lab's fe/Q on past evenings, lab's raw inputs"""
import sys,json,time; R=str(__import__("pathlib").Path(__file__).resolve().parents[4])+"/"; sys.path[:0]=[R+"src",R+"scripts/research/round19/us_factory"]
import ridge2 as r2, numpy as np, pandas as pd, duckdb, re
from edgewise.forwardtest import insider_score as I, us_filings as uf
D=r2.D; days=r2.days; T=r2.T; Q=np.load(D/"Q.npz"); z=np.load(D/"meta.npz",allow_pickle=True); YS=z["YS"]; SRC=z["SRC"]; ciks=r2.ciks; col={c:j for j,c in enumerate(ciks)}
b=pd.read_parquet(D/"buys.parquet"); b=b[b.val.notna()&(b.val>0)&(b.kd>="2025-01-01")]; et=b.kd.dt.tz_convert("America/New_York").dt.tz_localize(None); b["k"]=np.searchsorted(days,et.values.astype("datetime64[D]"),side="right")
ev=pd.read_parquet(D/"ev.parquet"); ev=ev[ev.k>=T-700]; ev["ins"]=[x if isinstance(x,str) else None for x in ev.ins]; ev["ins"]=ev.ins.astype(object).where(ev.ins.notna(),None)
n=pd.Series(1,r2.f.k).groupby(level=0).sum(); ds=lambda k:str(days[k])
sf=lambda x:(lambda a,b="1":float(a)/float(b))(*re.split(r"[:/]",str(x))[:2])
def inputs(k):
    x=b[b.k==k]; rows=[]
    for r in x.itertuples():
        j=col.get(r.cik)
        if j is None or not SRC[j]: continue
        rows.append(dict(cik=r.cik,ins=r.ins if isinstance(r.ins,str) else None,kd=r.kd.isoformat(),ed0="" if pd.isna(r.ed0) else str(r.ed0)[:10],ed1="" if pd.isna(r.ed1) else str(r.ed1)[:10],sh=r.sh,px=float(r.px),val=r.val,own=float(r.own),dir=bool(r.dir),off=bool(r.off),ten=bool(r.ten),sym=str(YS[j]),ceo="CEO" in (r.role or "") or "CFO" in (r.role or "")))
    syms=sorted({r["sym"] for r in rows}|{"IWM"}); c=duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2"); c.register("w",pd.DataFrame({"sym":syms})); lo,hi=ds(k-330),ds(k-1)
    y=c.execute(f"select sym,d,o open,h high,l low,c as close,v volume from '{D}/yh.parquet' join w using(sym) where d>='{lo}' and d<='{hi}' order by sym,d").df()
    sp=c.execute(f"select symbol sym,report_date::date d,split_factor f from '{D}/defeatbeta/data/US/stock_split_events.parquet' s join w on s.symbol=w.sym where report_date>='{lo}'").df(); dv=c.execute(f"select symbol sym,report_date::date d,amount::double a from '{D}/defeatbeta/data/US/stock_dividend_events.parquet' s join w on s.symbol=w.sym where report_date>='{lo}'").df()
    bars={}
    for s,g in y.groupby("sym"):
        g=g.drop_duplicates("d").set_index(pd.DatetimeIndex(g.drop_duplicates("d").d)).drop(columns=["sym","d"]); g["div"]=0.0; g["split"]=0.0
        for a in dv[dv.sym==s].itertuples():
            if pd.Timestamp(a.d) in g.index: g.loc[pd.Timestamp(a.d),"div"]+=a.a
        for a in sp[sp.sym==s].itertuples():
            i=g.index.searchsorted(pd.Timestamp(a.d))
            if i<len(g): g.iloc[i,g.columns.get_loc("split")]=sf(a.f)
            else: g.attrs["late"]=1
        bars[s]=g
    cs=sorted({r["cik"] for r in rows}); c.register("k",pd.DataFrame({"cik":cs}))
    cat=c.execute(f"select cik,form,fd from '{D}/cat.parquet' join k using(cik) where fd>='{ds(k-60)}' and fd<'{ds(k)}'").df(); cat=cat[cat.form.isin(I.WANTED)]
    sh=c.execute(f"""select substr(source_folder,4,10) cik, filed::date::varchar f, max(try_cast(val_dec as double)) n from '{D}/facts/EntityCommonStockSharesOutstanding.parquet' join k on substr(source_folder,4,10)=k.cik where unit='shares' and try_cast(val_dec as double)>1e5 and date_diff('day',"end"::date,filed::date)<200 group by 1,2 order by 1,2""").df()
    co={i:{"filings":[list(a) for a in cat[cat.cik==i][["form","fd"]].astype(str).values.tolist()],"covers":[[a.f,a.n] for a in sh[sh.cik==i].itertuples()][-12:]} for i in cs}
    e=ev[(ev.k<k)&(ev.k>=k-22)]; o=ev[(ev.p>=1)&(ev.trd60>.3)&(ev.k<k)&(ev.k>=k-270)].sort_values("k")
    st={"recent":[[ds(r.k),r.cik,r.ins,float(r.val),bool(r.off),bool(r.ten),bool(r.dir)] for r in e.itertuples()],"bought":{f"{r.cik}|{r.ins}":ds(r.k) for r in o.itertuples()},"events":{ds(i):int(n.get(i,0)) for i in range(k-262,k)},"kept":{f"{h}|{t}":{} for h in I.HOLD for t in I.TOP}}
    return pd.Timestamp(days[k-1]),rows,st,bars,co
def lab(k):
    m=np.asarray(r2.f.k==k); g=pd.DataFrame(r2.F[m],columns=r2.names,index=ciks[r2.f.j[m]]); src=SRC[r2.f.j[m]]==1
    return g[src],{h:pd.Series(Q[str(h)][m],g.index)[src] for h in I.HOLD},pd.Series(r2.f.hs[m].values,g.index)[src]
if __name__=="__main__":
    yr0=2026; tot=[0,0,0,0]; worst=[]; pickn=[0,0]
    for k in [int(np.searchsorted(days,np.datetime64(x))) for x in sys.argv[1:]]:
        t=time.time(); a=inputs(k); f=I.facts(*a); L,q,hs=lab(k); x=f[[f"x_{c}" for c in r2.names]] if len(f) else f; x.columns=[c[2:] for c in x.columns]
        both=[c for c in L.index if c in x.index]; d=(x.loc[both]-L.loc[both]).abs(); tot[0]+=len(L); tot[1]+=len(both); tot[2]+=int((d.max(axis=1)<1e-3).sum())
        sc=I.scores(f,2026); m=I.model()["years"]["2026"]
        for h in I.HOLD:
            for tt in I.TOP:
                A={c for c,v in zip(f.index,sc[h]) if v>m[str(h)]["cut"][tt]}; B={c for c in q[h].index if q[h][c]>=float(tt)}; pickn[0]+=len(A&B); pickn[1]+=len(A|B)
        hh=pd.Series({c:I.half_spread(a[3][f.sym[c]],a[0]) for c in both}); e=(hh-hs.reindex(both)).abs()
        print(ds(k),"lab",len(L),"mine",len(f),"both",len(both),"within 0.001",int((d.max(axis=1)<1e-3).sum()),"worst",{c:round(v,3) for c,v in d.max().sort_values(ascending=False).head(4).items()},"spread diff",round(e.max(),6),"only lab",[c for c in L.index if c not in x.index][:4],"only mine",[c for c in x.index if c not in L.index][:4],round(time.time()-t,1),"s",flush=True)
    print("TOTAL lab",tot[0],"both",tot[1],"equal",tot[2],"| picks same",pickn[0],"of",pickn[1])
