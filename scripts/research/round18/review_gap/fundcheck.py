"""Funding stamps against fresh monthly archive files, stamp lateness, interval mix. Writes out_funding.txt"""
import io, urllib.request, zipfile, numpy as np, pandas as pd, bt
P=bt.H.parents[1]/"round16/p2_data/binance/funding"; sy=pd.read_csv(bt.H/"cache/sealed_syms.csv").sym; rng=np.random.default_rng(3); n=bad=lost=0
for _ in range(40):
    s=sy.iloc[rng.integers(len(sy))]; m=f"{rng.integers(2024,2027)}-{rng.integers(1,11):02d}"
    try: z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(f"https://data.binance.vision/data/futures/um/monthly/fundingRate/{s}/{s}-fundingRate-{m}.zip",timeout=20).read()))
    except Exception: continue
    k=pd.read_csv(z.open(z.namelist()[0])); k["t"]=pd.to_datetime(k.calc_time,unit="ms",utc=True).dt.floor("h"); k=k.set_index("t").last_funding_rate
    f=pd.read_parquet(P/f"{s}.parquet").iloc[:,0]; f.index=pd.DatetimeIndex(f.index).floor("h"); f=f[f.index.strftime("%Y-%m")==m]
    lost+=len(k.index.symmetric_difference(f.index)); j=k.index.intersection(f.index); n+=len(j); bad+=int((abs(k[j]-f[j])>1e-7).sum())
late=[]; iv={}
for s in sy:
    g=P/f"{s}.parquet"
    if not g.exists(): continue
    f=pd.read_parquet(g).index; f=pd.DatetimeIndex(f[f>=pd.Timestamp("2024-01-01",tz="UTC")]).as_unit("ns")
    if len(f)<2: continue
    late.append(((f-f.floor("h")).total_seconds()).max()); h=np.round(np.diff(f.asi8)/3.6e12)
    for a,b in zip(*np.unique(h,return_counts=True)): iv[int(a)]=iv.get(int(a),0)+int(b)
L=[f"archive stamps compared {n}, rate differs {bad}, stamps on one side only {lost}", f"latest stamp after the hour {max(late):.1f}s; hours between stamps since 2024: "+str(dict(sorted(iv.items(),key=lambda x:-x[1])[:8]))]
print("\n".join(L)); (bt.H/"out_funding.txt").write_text("\n".join(L)+"\n")
