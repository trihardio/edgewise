from olib import *
for c in ("BTC", "ETH"):
    o = pd.read_parquet(S.H / f"data/smile_{c}.parquet"); print(c, o.kind.value_counts().to_dict()); C = S.coin(c); e = o[o.kind == "e"]; w = pd.Series(C.ix[e.day]).dt.dayofweek; print(w.value_counts().to_dict(), "taus on Fridays", e.tau[w.to_numpy() == 4].value_counts().head(5).to_dict()); m = o[o.kind == "m"]; w = pd.Series(C.ix[m.day]).dt.dayofweek; print("marks by weekday", w.value_counts().to_dict(), m.columns.tolist())
