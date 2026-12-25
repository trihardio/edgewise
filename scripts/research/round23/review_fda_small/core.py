"""Reviewer's own rebuild of Drug News Short: raw panel + 8-K clock -> events -> one account. Shares nothing with the lab's code."""
import json, numpy as np, pandas as pd, duckdb, warnings
from pathlib import Path
warnings.simplefilter("ignore"); np.seterr(all="ignore")
ME = Path(__file__).resolve().parent; RS = ME.parents[1]; F = RS / "round19/us_factory/data"; U = RS / "round20/us_text/data"; D8 = RS / "round22/review_us_dead/data"; N22 = RS / "round22/nasdaq_small/data"; LAB = RS / "round23/fda_small"
z = np.load(F / "meta.npz", allow_pickle=True); days, ciks, LAST, SRC, END, YS = (z[k] for k in ("days", "ciks", "LAST", "SRC", "END", "YS")); T, N = len(days), len(ciks)
q = np.load(D8 / "p2.npz"); ps = np.full(N, -1); ps[q["js"]] = np.arange(len(q["js"])); LS = LAST.copy(); LS[q["js"]] = q["last"]
A = {k: np.load(F / f"{k}.npy", mmap_mode="r") for k in ("R", "P", "O", "DV", "MC")}; A2 = {k: np.load(D8 / f"p2_{k}.npy", mmap_mode="r") for k in ("R", "P", "O", "DV", "MC", "HS")}
FEE = np.load(U / "fee3.npy", mmap_mode="r"); HSP = np.load(N22 / "HS.npy", mmap_mode="r"); HSM = np.load(N22 / "hsmed.npy")
sic = pd.read_parquet(LAB / "data/sic.parquet"); SIC = pd.Series(sic.sic.values, sic.cik.values).reindex([str(c) for c in ciks]).fillna(0).astype(int).values
DRUG = ((SIC >= 2833) & (SIC <= 2836)) | (SIC == 8731)
_c = {}
def S(j):
    """one stock: close path C (total return, last print carried), open/close, nominal price, $ volume, cap, half-spread, fee; all length T"""
    if j in _c: return _c[j]
    s = SRC[j] == 0; g = lambda k: np.array((A2 if s else A)[k][:, ps[j] if s else j], "f8")
    r, p, o, dv, mc = (g(k) for k in ("R", "P", "O", "DV", "MC")); pr = np.isfinite(p); r = np.where(pr, np.nan_to_num(r), np.nan_to_num(r))
    w = dict(r=r, C=np.exp(np.cumsum(np.log1p(np.maximum(r, -.99)))), p=p, o=o, dv=dv, mc=mc, pr=pr, dv20=pd.Series(dv).rolling(20, min_periods=5).median().values)
    if s and False: pass
    _c[j] = w; return w
def etf(name):
    y = json.loads((RS / f"round22/wildcard/data/yh_{name}.json").read_text()); y = y["chart"]["result"][0]; q = y["indicators"]["quote"][0]; t = pd.to_datetime(np.array(y["timestamp"]), unit="s", utc=True).tz_convert("America/New_York").tz_localize(None).values.astype("datetime64[D]")
    d = pd.DataFrame({"o": q["open"], "c": q["close"], "a": y["indicators"]["adjclose"][0]["adjclose"]}, t).astype(float); d = d[~d.index.duplicated()].reindex(days); return (d.o / d.c).fillna(1).values, d.a.ffill().bfill().values   # open/close, total-return close
XO, XC = etf("XBI")
def last_price(w, k, n=5):
    for i in range(k, max(k - n, -1), -1):
        if w["pr"][i]: return i
    return -1
def clock(et, cut=9 * 60 + 25):
    """first session whose opening comes after acceptance (New York time)"""
    et = pd.DatetimeIndex(et); d = et.values.astype("datetime64[D]"); late = (et.hour * 60 + et.minute).values >= cut
    return np.where(late, np.searchsorted(days, d, side="right"), np.searchsorted(days, d, side="left"))
def facts(e):
    """facts of the evening before and the opening of session k"""
    out = []
    for j, g in e.groupby("j"):
        w = S(j)
        for i, k in zip(g.index, g.k):
            f = dict(i=i, p0=np.nan)
            if 25 < k < T and k <= LS[j]:
                a = last_price(w, k - 1)
                if a >= 0:
                    f.update(p0=w["p"][a], mc=w["mc"][k - 1] if np.isfinite(w["mc"][k - 1]) else w["mc"][a], dv=w["dv20"][k - 1], fee=float(FEE[k - 1, j]) if FEE.shape == (T, N) else np.nan, hs=float(HSP[k - 1, j]) if HSP.shape == (T, N) else np.nan)
                    if w["pr"][k] and np.isfinite(w["o"][k]): f.update(op=w["o"][k] * w["p"][k], gap=w["C"][k] * w["o"][k] / w["C"][a] - 1, oc=w["o"][k])
            out.append(f)
    return e.join(pd.DataFrame(out).set_index("i"))
