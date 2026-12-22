"""Exchange facts (foreign flow, trade count, ticket size, negotiated trades, closing queue, new shares) from 2020 and the monthly profit table from
2021, as day-ranks on the rows of long.parquet. Loader and dating rule: round18/idx_new/xlib.py (month M is used from session 10 of month M+1)."""
import sys, pathlib, warnings
sys.dont_write_bytecode = True; warnings.filterwarnings("ignore")
ME = pathlib.Path(__file__).resolve().parent; D = ME / "data"; sys.path.insert(0, str(ME.parents[1] / "round18/idx_new"))
import xlib; import numpy as np, pandas as pd
END = pd.Timestamp("2026-12-22")
def main(end=END, long="long.parquet", out="xlong.parquet"):
    m = xlib.load(end); f = xlib.facts(m, end); S = lambda d, n: d.rolling(n, min_periods=n).sum()
    b = pd.read_parquet(xlib.ROOT / "data/cache/brief/idx_official.parquet", columns=["date", "code", "bid_vol", "offer_vol"], filters=[("date", "<", end)]); b["date"] = pd.to_datetime(b.date).astype("datetime64[ns]")
    for k in ("bid_vol", "offer_vol"): m[k] = m[k].combine_first(b.drop_duplicates(["date", "code"]).pivot(index="date", columns="code", values=k)).reindex(index=m["R"].index, columns=m["R"].columns)
    q = (m["bid_vol"] - m["offer_vol"]) / (m["bid_vol"] + m["offer_vol"]).replace(0, np.nan); f["queue1"], f["queue20"] = q, q.rolling(20, min_periods=12).mean()
    f["flow_accel"] = f["fnet_val5"] - f["fnet_val60"]
    for k in ("mom120", "vol60", "dist52"): f.pop(k)
    z = np.load(D / "px.npz"); idx = pd.DatetimeIndex(z["idx"]); cols = pd.Index([c[4:] for c in z["cols"]]); L = pd.read_parquet(D / long, columns=["i", "j"]); i, j = L.i.to_numpy(), L.j.to_numpy(); U = np.zeros((len(idx), len(cols)), bool); U[i, j] = True
    T = {}
    for k, v in f.items(): a = v.reindex(index=idx[idx < end], columns=cols).to_numpy("float32"); a = np.vstack([a, np.full((len(idx) - len(a), len(cols)), np.nan, "float32")]); a[~U] = np.nan; T["q_" + k] = pd.DataFrame(a).rank(axis=1, pct=True).to_numpy("float32")[i, j]
    net = ((m["fbuy"] - m["fsell"]).fillna(0) * m["R"]).sum(axis=1); mf = (S(net, 20) / S(m["value"].fillna(0).sum(axis=1), 20)); T["m_flow20"] = mf.reindex(idx).to_numpy("float32")[i]; T["m_flowrel"] = (mf - mf.rolling(250, min_periods=120).median()).reindex(idx).to_numpy("float32")[i]
    X = pd.DataFrame(T); X.to_parquet(D / out); y = idx.year.to_numpy()[i]; print(X.shape, "known share by year:"); print(X.notna().groupby(y).mean().loc[2019:, ["q_fnet_val20", "q_issue250", "q_queue20", "q_ep", "q_sue", "m_flowrel"]].round(2))
if __name__ == "__main__": main()
