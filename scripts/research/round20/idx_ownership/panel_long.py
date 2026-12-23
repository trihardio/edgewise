"""Yahoo panel 2009-2021 in the same shape as panel.py (names still listed when fetched: flatters any long, use for design and ranks)."""
import sys, numpy as np, pandas as pd, panel
sys.path.insert(0, str(panel.R19))
def load(): 
    m = {k: pd.read_parquet(panel.D / f"L_{k}.parquet") for k in ("O","C","H","L","adj","traded","lock_up","lock_dn","value","val20","close")}
    for k in ("traded","lock_up","lock_dn"): m[k] = m[k] > .5
    m["mkt"] = pd.read_parquet(panel.D / "L_mkt.parquet").mkt; return m
if __name__ == "__main__":
    import ix
    m = ix.load_long("2021-11-23"); a = m["C"].index >= "2009-01-01"; print(len(m["C"].index[a]), m["C"].shape, (m["val20"] > 5e9).sum(axis=1).resample("YE").last().to_dict())
    m["close"] = m["C"]
    for k in ("O","C","H","L","adj","traded","lock_up","lock_dn","value","val20","close"): m[k][a].astype("float32").to_parquet(panel.D / f"L_{k}.parquet")
    m["mkt"][a].to_frame("mkt").to_parquet(panel.D / "L_mkt.parquet")
