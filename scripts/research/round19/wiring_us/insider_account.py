"""12-setting account through stock_book.play against the lab's sim, both flat at the start"""
import sys; A=sys.argv[1:]; exec(open(__import__("pathlib").Path(__file__).with_name("insider_parity.py")).read().split('if __name__')[0])
import copy, pathlib, sim as SM, edgewise.forwardtest.stock_book as sb, tempfile
SM.SPREAD=True; k0,k1=[int(np.searchsorted(days,np.datetime64(x))) for x in A[:2]]
I.CACHE=pathlib.Path(tempfile.mkdtemp()); 
yh=duckdb.connect(); L=copy.deepcopy(sb.BLANK); L["cash"]=L["equity"]=L["peak"]=I.BOOK.equity0
if len(A)>2: L["cash"]=L["equity"]=L["peak"]=float(A[2])
kept={f"{h}|{t}":{} for h in I.HOLD for t in I.TOP}; fr={}; sel=[]
for k in range(k0-30,k1):
    if k<k0-30: continue
    day,rows,st,bars,co=inputs(k); st["kept"]=kept; f=I.facts(day,rows,st,bars,co); entry=pd.Timestamp(days[k])
    f=f[[c in set(ciks[r2.f.j[r2.f.k==k]]) for c in f.index]] if len(f) else f
    picks=I.choose(f,entry,st,bars); fr|={s:1 for s in [p["sym"] for p in picks]}
    if k<k0: continue
    I._save("state.json",{"through":str(day.date()),"entry":str(entry.date()),"picks":picks})
    if L["last"]:
        ks=set(L["positions"])|{o["sym"] for o in L["orders"]}; names=sorted({x.split("|")[0] for x in ks}); w=pd.DataFrame({"sym":names or ["SPY"]}); yh.register("w",w)
        y=yh.execute(f"select sym,d,o open,h high,l low,c as close,v volume from '{D}/yh.parquet' join w using(sym) where d>='{ds(k-3)}' and d<='{ds(k-1)}' order by sym,d").df().drop_duplicates(["sym","d"])
        y["prev"]=y.groupby("sym").close.shift(1); y=y[y.d==pd.Timestamp(days[k-1])].set_index("sym"); y["div"]=0.0; y["split"]=0.0
        sb.play(I.BOOK,L,{x:y.loc[x.split("|")[0]] for x in ks if x.split("|")[0] in y.index},str(day.date()))
        L["orders"]=[o for o in L["orders"] if o.get("waits")]
    L["last"]=L["last"] or str(day.date()); new=I.decide(day,copy.deepcopy(L)); L["orders"]=[o for o in L["orders"] if o["sym"] not in {n["sym"] for n in new}]+new
mine=pd.Series({pd.Timestamp(x["day"]):x["ret_pct"]/100 for x in L["days"]})
f=r2.f; tr=[]; out=[]
for h in r2.H:
    for t in r2.TOP:
        for s in r2.SL:
            x=SM.cool(f.assign(q=Q[str(h)])[Q[str(h)]>=t]); r,d,e=SM.sim(x,h,s,rank="q",a=k0,b=k1-1,detail=True); out.append(r); d["set"]=f"{h}|{t}|{s}"; tr.append(d)
lab=pd.concat(out,axis=1).mean(axis=1); c=pd.concat([mine,lab],axis=1,keys=["mine","lab"]).dropna(); print(len(c),"days; total mine",round(100*((1+c.mine).prod()-1),2),"lab",round(100*((1+c.lab).prod()-1),2),"corr",round(c.corr().iloc[0,1],4),"largest daily gap",round(100*(c.mine-c.lab).abs().max(),3))
tr=pd.concat(tr); a={(str(YS[j]),s,ds(en),ds(ex)) for j,s,en,ex in zip(tr.j,tr.set,tr.ent,tr.ex)}; b_={(x["sym"].split("|")[0],x["sym"].partition("|")[2],x["opened"],x["closed"]) for x in L["trades"]}
print("closed lots lab",len(a),"mine",len(b_),"same stock, setting, entry and exit",len(a&b_)); print("only lab",sorted(a-b_)[:6]); print("only mine",sorted(b_-a)[:6])
