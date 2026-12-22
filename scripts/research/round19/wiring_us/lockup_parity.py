"""lockup_fade.orders() and play() against the lab's lockbook trades and book. Run: python heavy.py python wiring_us/lockup_parity.py"""
import sys; R=str(__import__("pathlib").Path(__file__).resolve().parents[4])+"/"; sys.path[:0]=[R+"src",R+"scripts/research/round19/us_factory"]
import lockbook as B, numpy as np, pandas as pd, duckdb, copy
from edgewise.forwardtest import lockup_fade as K, us_filings as uf, stock_book as sb
D=B.D; days=B.days; T=B.T; ds=lambda k:str(days[k]); z=np.load(D/"meta.npz",allow_pickle=True); YS=z["YS"]; cik=B.ciks
C=B.C[B.C.yh&(B.C.e<T-5)]; allC=pd.read_parquet(D/"ipo.parquet")
c=duckdb.connect(); c.execute("set memory_limit='900MB'; set threads=2"); c.register("w",pd.DataFrame({"sym":[str(YS[j]) for j in C.j]+["IWM"]}))
c.register("k",pd.DataFrame({"cik":C.cik.values}))
Y=c.execute(f"select sym,d,o open,h high,l low,c as close,v volume from '{D}/yh.parquet' join (select distinct sym from w) using(sym) where d>='2013-01-01' order by sym,d").df().drop_duplicates(["sym","d"])
import re
sf=lambda x:(lambda a,b="1":float(a)/float(b))(*re.split(r"[:/]",str(x))[:2])
sp=c.execute(f"select symbol sym,report_date::date d,split_factor f from '{D}/defeatbeta/data/US/stock_split_events.parquet' s join (select distinct sym from w) w on s.symbol=w.sym").df(); dv=c.execute(f"select symbol sym,report_date::date d,sum(amount::double) a from '{D}/defeatbeta/data/US/stock_dividend_events.parquet' s join (select distinct sym from w) w on s.symbol=w.sym group by 1,2").df()
bars={}
for s,g in Y.groupby("sym"):
    g=g.set_index(pd.DatetimeIndex(g.d)).drop(columns=["sym","d"]); g["div"]=0.0; g["split"]=0.0
    for a in dv[dv.sym==s].itertuples():
        if pd.Timestamp(a.d) in g.index: g.loc[pd.Timestamp(a.d),"div"]=a.a
    for a in sp[sp.sym==s].itertuples():
        i=g.index.searchsorted(pd.Timestamp(a.d))
        if 0<i<len(g): g.iloc[i,g.columns.get_loc("split")]=sf(a.f)
    bars[s]=g
sh=c.execute(f"""select substr(source_folder,4,10) cik, filed::date::varchar f, max(try_cast(val_dec as double)) n from '{D}/facts/EntityCommonStockSharesOutstanding.parquet' join k on substr(source_folder,4,10)=k.cik where unit='shares' and try_cast(val_dec as double)>1e5 and date_diff('day',"end"::date,filed::date)<200 group by 1,2 order by 1,2""").df()
cov={i:list(zip(g.f,g.n)) for i,g in sh.groupby("cik")}
ipos={r.cik:{"filed":str(r.d)[:10],"sym":str(YS[r.j]),"name":r.cik} for r in C.itertuples()}
def asof(sym,d):
    b=bars[sym]; f=b.split[(b.index>d)&(b.split>0)].prod(); b=b[b.index<=d].copy(); b[["open","high","low","close"]]*=f; b["volume"]/=f; return b
if __name__=="__main__":
    jy={int(j) for j in C.j}
    for y0,y1,rules in (("2014-01-01","2026-12-21",K.config()["picks"]["2026"]),("2019-01-01","2026-12-21",[dict(back=20,out=3,filter="both",turnover=2e6),dict(back=10,out=0,filter="either",turnover=2e6)])):
        a0,a1=[int(np.searchsorted(days,np.datetime64(x))) for x in (y0,y1)]; O={}; at={}
        for ck,x in ipos.items():
            for v in rules:
                i=K.expiry(x["filed"])-v["back"]; at.setdefault(i,set()).add(ck)
        for i in sorted(at):
            e=uf.sessions()[i]; 
            if not pd.Timestamp(y0)<=e<=pd.Timestamp(y1): continue
            t=K.coming({c_:ipos[c_] for c_ in at[i]},e,rules); d=uf.sessions()[i-1]
            for o in K.orders(d,ipos,t,{ipos[q]['sym']:asof(ipos[q]['sym'],d) for q in t},cov,.05): O.setdefault(str(e.date()),[]).append(o)
        mine={(o["sym"].split("|")[0],o["sym"].split("|")[1],dt,o["exit"]) for dt,q in O.items() for o in q}
        lab=set()
        for v in rules:
            t=B.trades(v["back"],v["out"],v["filter"],v["turnover"]); t=t[(t.ent>=a0)&(t.ent<=a1)&t.j.isin(jy)]
            lab|={(str(YS[j]),K.label(v),ds(e),ds(x)) for e,j,x in zip(t.ent,t.j,t.ex) if x<T-1}
        print(y0,"lab signals",len(lab),"mine",len(mine),"same",len(lab&mine)); print(" only lab",sorted(lab-mine)[:8]); print(" only mine",sorted(mine-lab)[:8])
        if y0[:4]!="2014": continue
        # the account, against the lab's book for the same five versions, both flat at the start, Yahoo names only
        L=copy.deepcopy(sb.BLANK); L["equity"]=L["peak"]=L["cash"]=1e5; K.CLOCK=K.sb.replace(K.CLOCK,halt_pct=99) if hasattr(K.sb,"replace") else __import__("dataclasses").replace(K.CLOCK,halt_pct=99)
        fr={s:b.assign(r=K.growth(b)) for s,b in bars.items()}
        for i in range(a0,T-1):
            d=pd.Timestamp(days[i]); L["orders"]+=O.get(ds(i),[]); need={o["sym"].split("|")[0] for o in L["orders"]}|{k.split("|")[0] for k in L["positions"]}
            K.play(L,{s:fr[s].loc[d] for s in need if d in fr[s].index},float(fr["IWM"].r.get(d,0)),ds(i))
        m=pd.Series({pd.Timestamp(x["day"]):x["ret_pct"]/100 for x in L["days"]})
        q=[]
        for v in rules:
            t=B.trades(v["back"],v["out"],v["filter"],v["turnover"]); t=t[t.j.isin(jy)&(t.ent>=a0)]; q.append(B.book(t,w=.25,slots=4))
        l=pd.concat(q,axis=1).mean(axis=1).reindex(m.index); st=B.stats
        print("account mine",st(m),"lab",st(l),"corr",round(m.corr(l),4),"largest daily gap %",round(100*(m-l).abs().max(),3)); print({y:(round(100*((1+m[m.index.year==y]).prod()-1),1),round(100*((1+l[l.index.year==y]).prod()-1),1)) for y in range(2014,2027)})
