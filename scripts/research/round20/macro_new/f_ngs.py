import xls, net, pandas as pd
o = xls.read(net.RAW / "ngs.xls"); print({k: len(v) for k, v in o.items()})
for k, v in o.items():
    if len(v) < 5000: continue
    r = sorted({a for a, _ in v}); print(k, r[0], r[-1]); 
    for a in r[:2] + r[-2:]: print([(c, v[a, c]) for (q, c) in v if q == a][:14])
    d = pd.DataFrame({c: pd.Series({a: v[a, c] for (a, q) in v if q == c}) for c in sorted({c for _, c in v})}); d = d[d[0].between(30000, 60000)]; d.index = pd.Timestamp("1899-12-30") + pd.to_timedelta(d[0], unit="D"); print(d.shape, d.tail(2).to_string())
    d = d.drop(columns=0); d.columns = [str(c) for c in d.columns]; d.index.name = "week"; d.to_parquet(net.D / "ngs.parquet"); break
