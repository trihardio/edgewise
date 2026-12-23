"""Compact daily IDX panel 2020-01-02 on (exchange summaries, dead names in): prices from round 19's ix.load, plus who traded.
W = wide float32 frames in one npz-like dict of parquet files. Run once; everything else calls load()."""
import pathlib, sys
import numpy as np, pandas as pd
H = pathlib.Path(__file__).parent; ROOT = H.parents[3]; D = H / "data"; R19 = H.parents[1] / "round19/events"
KEYS = ["O", "C", "H", "L", "adj", "traded", "lock_up", "lock_dn", "value", "val20", "listed", "prev", "ret", "close", "unknown_open", "fac"]
EXTRA = ["fbuy", "fsell", "volume", "freq", "nr_value", "nr_volume", "bid", "offer", "bid_vol", "offer_vol"]

def build():
    sys.path.insert(0, str(R19)); import ix
    m = ix.load(); idx, cols = m["C"].index, m["C"].columns
    for k in KEYS: m[k].astype("float32").to_parquet(D / f"p_{k}.parquet")
    m["mkt"].to_frame("mkt").to_parquet(D / "p_mkt.parquet"); del m
    fs = sorted((H.parents[1] / "round18/idx_new/cache").glob("ss_2*.parquet"))
    a = pd.concat([pd.read_parquet(f) for f in fs]); b = pd.read_parquet(ROOT / "data/cache/brief/idx_official.parquet")
    x = pd.concat([a, b]); del a, b; x["date"] = pd.to_datetime(x.date).astype("datetime64[ns]"); x = x.drop_duplicates(["date", "code"], keep="last")
    for c in EXTRA:
        x.pivot(index="date", columns="code", values=c).astype("float32").reindex(index=idx, columns=cols).to_parquet(D / f"p_{c}.parquet")
    print(len(idx), idx[0], idx[-1], len(cols))

def load(keys=None):
    m = {}
    for k in (keys or KEYS + EXTRA):
        w = pd.read_parquet(D / f"p_{k}.parquet"); m[k] = w > .5 if k in ("traded", "lock_up", "lock_dn", "unknown_open") else w
    m["mkt"] = pd.read_parquet(D / "p_mkt.parquet").mkt; return m

if __name__ == "__main__": build()
