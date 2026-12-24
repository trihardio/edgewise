"""Shared loader: prices of every Nasdaq-100 member since 2010 (ndx_rotation), QQQ opens, and the event table joined to a price column."""
import numpy as np, pandas as pd, sys
from pathlib import Path
H = Path(__file__).resolve().parent; D = H / "data"; R22 = H.parent; RS = R22.parent
z = np.load(R22 / "ndx_rotation/data/ndx.npz", allow_pickle=True); days = z["days"]; T = len(days); K = len(z["key"]); M = z["M"]; key = z["key"].astype(str); nm = z["name"].astype(str)
R = np.nan_to_num(z["R"].astype("f8")); O = z["O"].astype("f8"); P = z["P"].astype("f8"); DV = z["DV"].astype("f8"); qqq, spy, bil = z["qqq"], z["spy"], z["bil"]; yr = days.astype("datetime64[Y]").astype(int) + 1970
ON = np.where(np.isfinite(O), (1 + R) * O - 1, np.nan); ID = np.where(np.isfinite(O), 1 / O - 1, np.nan)      # close to open, open to close
YH = {k: k for k in "ASML BIDU CCEP CHKP FER INFY JD NTES NXPI QGEN SHOP TCOM TEVA TRI VOD".split()} | {"CTRP": "TCOM", "RIMM": "BB"}
FT = dict(VIAB="92553P201", SHPG="82481R106", GOLD="752344309", MICC="L6388F110", VIP="92719A106")
def ix(d, side="left"): return int(np.searchsorted(days, np.datetime64(str(d)[:10]), side=side))
def etf_oc(s):
    """open-to-close and close-to-open returns of an ETF from Yahoo's adjusted bars"""
    u = np.load(RS / "round19/rescue_stocks/data/us.npz", allow_pickle=True); j = list(u["sym"].astype(str)).index(s); d = u["day"].astype("datetime64[D]"); i = pd.Index(d).get_indexer(days)
    o, c = u["O"][:, j].astype("f8"), u["C"][:, j].astype("f8"); idr = c / o - 1; onr = np.r_[np.nan, o[1:] / c[:-1] - 1]; return onr[i], idr[i]
def events():
    v = pd.read_parquet(D / "events.parquet"); m = pd.read_parquet(R22 / "ndx_rotation/data/map.parquet"); out = []
    for r in v.itertuples():
        x = m[(m.tk == r.t) & ((m.a if r.side == "add" else m.b).astype(str).str[:10] == r.eff)]
        if x.empty: x = m[(m.tk == r.t)]
        n = -1
        if len(x):
            x = x.iloc[0]; k = YH.get(r.t) or FT.get(r.t) or (str(int(x.j)) if x.j == x.j else None)
            if r.t in ("FOXA", "FOX", "NWSA"): k = "FOXA" if r.eff > "2019-03-19" else None
            if k in key: n = int(np.flatnonzero(key == k)[0])
        out.append(n)
    v["n"] = out; v["e"] = [ix(d) for d in v.eff]; v["a"] = [ix(d, "right") if d else -1 for d in v.ann.fillna("")]; return v      # a = first session after the notice day; e = first session with the new list
