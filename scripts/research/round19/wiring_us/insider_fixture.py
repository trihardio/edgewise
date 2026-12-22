"""Writes tests/fixtures/round19/insider_score.npz from the lab's files."""
import sys,json,gzip
OUT=str(__import__("pathlib").Path(__file__).resolve().parents[4]/"tests/fixtures/round19")+"/"
exec(open(__import__("pathlib").Path(__file__).with_name("insider_parity.py")).read().split('if __name__')[0])
arr={}; meta=[]
for m_,d in enumerate(("2026-05-20","2026-11-13")):
    k=int(np.searchsorted(days,np.datetime64(d))); day,rows,st,bars,co=inputs(k); L,q,hs=lab(k); keep=set(L.index)
    rows=[r for r in rows if r["cik"] in keep]; st["recent"]=[x for x in st["recent"] if x[1] in keep]; st["bought"]={w:v for w,v in st["bought"].items() if w[:10] in keep}; syms=sorted({r["sym"] for r in rows}|{"IWM"})
    f=I.facts(day,json.loads(json.dumps(rows)),json.loads(json.dumps(st)),{s:bars[s] for s in syms},co); x=f[["x_"+c for c in r2.names]]; assert (x.loc[L.index].values-L.values).__abs__().max()<1e-3, abs(x.loc[L.index].values-L.values).max()
    idx=bars["IWM"].index; B_=np.stack([bars[s].reindex(idx)[["open","high","low","close","volume","div","split"]].to_numpy("float32") for s in syms]); arr[f"bars{m_}"]=B_; arr[f"days{m_}"]=idx.values.astype("datetime64[D]").astype("int32")
    arr[f"facts{m_}"]=L.values.astype("float32"); meta.append({"day":str(day.date()),"syms":syms,"rows":rows,"state":st,"companies":{c:co[c] for c in keep},"ciks":list(L.index),"hs":[None if np.isnan(v) else float(v) for v in hs],"q":{str(h):[float(v) for v in q[h]] for h in I.HOLD}})
arr["meta"]=np.array(json.dumps(meta)); np.savez_compressed(OUT+"insider_score.npz",**arr)
import os; print(os.path.getsize(OUT+"insider_score.npz"))
