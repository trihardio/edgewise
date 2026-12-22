"""Writes tests/fixtures/round19/lockup_fade.npz from the lab's files."""
import json,os
exec(open(__import__("pathlib").Path(__file__).with_name("lockup_parity.py")).read().split('if __name__')[0])
OUT=str(__import__("pathlib").Path(__file__).resolve().parents[4]/"tests/fixtures/round19")+"/"; rules=K.config()["picks"]["2026"]; a0=int(np.searchsorted(days,np.datetime64("2019-06-01"))); a1=int(np.searchsorted(days,np.datetime64("2020-06-30")))
C2=C[(C.e-15>=a0)&(C.e-15<=a1)&(C.ret>.1)]; syms=[]; arr={}; meta=[]; jy=set(C2.j)
for r in C2.itertuples():
    s=str(YS[r.j]); d=pd.Timestamp(days[r.e-16]); b=asof(s,d)[["close","volume","div","split"]]; x=asof(s,pd.Timestamp(days[min(r.e+4,T-1)]))
    arr[s+"_d"]=x.index.values.astype("datetime64[D]").astype("int32"); arr[s]=x[["close","volume","div","split"]].to_numpy("float32"); meta.append({"cik":r.cik,"sym":s,"filed":str(r.d)[:10],"covers":cov.get(r.cik,[])})
i=bars["IWM"]; i=i[(i.index>=days[a0-3])&(i.index<=days[a1+30])]; arr["IWM_d"]=i.index.values.astype("datetime64[D]").astype("int32"); arr["IWM"]=i[["close","volume","div","split"]].to_numpy("float32")
tr=[]; q=[]
for v in rules:
    t=B.trades(v["back"],v["out"],v["filter"],v["turnover"]); t=t[t.j.isin(jy)&(t.ent>=a0)&(t.ent<=a1)]; tr+=[[str(YS[j]),K.label(v),ds(e),ds(x)] for e,j,x in zip(t.ent,t.j,t.ex)]; s,det,_=B.book(t,w=.25,slots=4,detail=True); q.append(s)
l=pd.concat(q,axis=1).mean(axis=1).loc[days[a0]:days[a1+25]]
arr["ret"]=l.values; arr["ret_d"]=l.index.values.astype("datetime64[D]").astype("int32"); arr["meta"]=np.array(json.dumps({"ipos":meta,"trades":tr})); np.savez_compressed(OUT+"lockup_fade.npz",**arr); print(len(meta),len(tr),os.path.getsize(OUT+"lockup_fade.npz"),((1+l).prod()-1))
