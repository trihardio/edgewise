"""1-minute cache of earlier rounds to one 5-minute open/close file a symbol."""
import pandas as pd, net
C = net.D.parents[4] / "data/cache/lit_amd/raw"
for s in ("EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "ES", "NQ"):
    o = []
    for f in sorted(C.glob(f"{s}_1m_*.parquet")):
        if int(f.stem[-4:]) < 2016: continue
        d = pd.read_parquet(f, columns=["time", "open", "close"]).set_index("time"); q = d.resample("5min"); o.append(pd.DataFrame(dict(open=q.open.first(), close=q.close.last())).dropna().astype("float32"))
    d = pd.concat(o); d.index = pd.to_datetime(d.index, utc=True).tz_localize(None); d = d[~d.index.duplicated()].sort_index(); d.to_parquet(net.D / f"m5_{s}.parquet"); print(s, len(d), d.index[0], d.index[-1])
