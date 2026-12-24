"""Survivor-free US price panel of round 19 (12,842 issuers, 2009-12 to 2026-12-21), ticker+date -> column, ETF opens."""
import numpy as np, pandas as pd, re
from pathlib import Path
H = Path(__file__).resolve().parent; D = H / "data"; RS = H.parents[1]; U = RS / "round19/us_factory/data"
z = np.load(U / "meta.npz"); days = z["days"]; T = len(days); ciks = z["ciks"].astype(str); LAST, SRC, END = z["LAST"], z["SRC"], z["END"]
R, P, O, DV, DV20, MC = (np.load(U / f"{k}.npy", mmap_mode="r") for k in ("R", "P", "O", "DV", "DV20", "MC")); N = R.shape[1]; yr = days.astype("datetime64[Y]").astype(int) + 1970; CK = {k: j for j, k in enumerate(ciks)}
tk = pd.read_parquet(U / "tk.parquet"); tk["t"] = tk.tk.str.replace(r"[^A-Z]", "", regex=True); tk["a"] = pd.to_datetime(tk.a); tk["b"] = pd.to_datetime(tk.b); tk = tk[tk.cik.isin(CK)]; _g = dict(list(tk.groupby("t")))
def col(t, d, slack=120):
    """column of the issuer that used ticker t around day d (closest spell wins, more prints break ties)"""
    x = _g.get(re.sub(r"[^A-Z]", "", t)); d = pd.Timestamp(d)
    if x is None: return -1
    gap = np.maximum(np.maximum((x.a - d).dt.days, (d - x.b).dt.days), 0); x = x[gap <= slack]
    return -1 if x.empty else CK[x.assign(g=gap).sort_values(["g", "n"], ascending=[True, False]).cik.iloc[0]]
def ix(d, side="left"): return int(np.searchsorted(days, np.datetime64(str(d)[:10]), side=side))
_u = None
def etf(s):
    """total return, close-to-open, open-to-close on the panel's days (Yahoo adjusted bars)"""
    global _u
    if _u is None: _u = np.load(RS / "round19/rescue_stocks/data/us.npz", allow_pickle=True); _u = {k: _u[k] for k in ("day", "sym", "O", "C")}
    j = list(_u["sym"].astype(str)).index(s); i = pd.Index(_u["day"].astype("datetime64[D]")).get_indexer(days); o, c = _u["O"][:, j].astype("f8"), _u["C"][:, j].astype("f8")
    r = np.r_[np.nan, c[1:] / c[:-1] - 1]; return [np.nan_to_num(x[i]) for x in (r, np.r_[np.nan, o[1:] / c[:-1] - 1], c / o - 1)]
def legs(j, a, b):
    """R, night and day legs of one column over days a..b-1 (a missing open puts the whole move in the night: it cannot be bought)"""
    r = np.nan_to_num(np.asarray(R[a:b, j], "f8")); o = np.asarray(O[a:b, j], "f8"); o = np.where(np.isfinite(o) & (o > .3) & (o < 3), o, 1.); return r, (1 + r) * o - 1, 1 / o - 1
