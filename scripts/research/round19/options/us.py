"""US volatility: VIX futures (Cboe settlements, REAL quotes), Cboe option-strategy indexes, vol ETPs. Panel + sweeps."""
import sys, itertools, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
H = Path(__file__).resolve().parent; C = H / "data/cboe"
def cb(s):
    d = pd.read_csv(C / f"{s}.csv"); d.index = pd.to_datetime(d.iloc[:, 0]); return pd.to_numeric(d.iloc[:, -1], errors="coerce").rename(s)
def panel():
    v = pd.read_parquet(H / "../us_leverage/data/vxst.parquet"); y = pd.read_parquet(H / "data/yahoo.parquet"); y = y.set_index(["Date", "t"])
    P = pd.DataFrame(index=v.index); P[["vx", "vxon", "f1", "f2"]] = v[["vx", "vx_on", "f1", "f2"]]
    for s in "VIX VIX3M VIX9D VIX6M VVIX SKEW CNDR BXMD PUTY WPUT PPUT CLL CMBO BFLY PUT BXM VXTH".split(): P[s] = cb(s).reindex(P.index)
    old = pd.read_csv(H / "../../../../data/cache/learn/optionsflow/index-VIX3M.csv") if False else None
    for t in ("SPY", "TLT", "SVXY", "VXX", "VIXY", "UVXY", "SVIX", "VIXM", "SVOL", "TAIL"):
        a = y["Adj Close"].xs(t, level="t"); o = y["Open"].xs(t, level="t"); c = y["Close"].xs(t, level="t")
        P[t] = a.reindex(P.index); P[t + "_id"] = (c / o - 1).reindex(P.index); P[t + "_r"] = a.pct_change().reindex(P.index)
    P["rf"] = (y["Close"].xs("^IRX", level="t").reindex(P.index).ffill() / 100 / 252).shift(1).fillna(0)
    return P
def stats(r, rf=None):
    r = r.dropna(); e = (1 + r).cumprod(); n = len(r) / 252; x = r - (rf.reindex(r.index) if rf is not None else 0)
    return dict(cagr=round((e.iloc[-1] ** (1 / n) - 1) * 100, 1), sh=round(x.mean() / x.std() * 252 ** .5, 2), dd=round((1 - e / e.cummax()).max() * 100, 1), vol=round(r.std() * 252 ** .5 * 100, 1))
COST, ROLL = 0.0010, 0.0001   # a side of notional; daily roll cost on notional
def book(w, P, lag=1, cm=1.0, fill="settle", capture=False):
    """w: signed notional in the short-term VIX futures index decided at close t. fill 'open': old weight overnight, new weight from the open."""
    w = w.fillna(0)
    if fill == "open": on = P.vxon.fillna(0); idr = (1 + P.vx) / (1 + on) - 1; g = w.shift(2).fillna(0) * on + w.shift(1).fillna(0) * idr   # w known t-1 close, live from t open
    else: g = w.shift(1 + lag).fillna(0) * P.vx.fillna(0)
    hold = w.shift(1 if fill == "open" else 1 + lag).fillna(0)
    return g - (hold.diff().abs().fillna(0) * COST + hold.abs() * ROLL) * cm
if __name__ == "__main__":
    P = panel(); print(P.shape, P.index[0].date(), P.index[-1].date()); 
    s = P["VIX"] / P["VIX3M"]; f = P.f1 / P.f2
    print("corr VXX", P[["vx", "VXX_r", "VIXY_r"]].corr().round(3).iloc[0].to_dict())
    for nm, sig in {"always": pd.Series(1., P.index), "f1<f2": (f < 1).astype(float), "VIX<f1": (P.VIX < P.f1).astype(float), "VIX<VIX3M": (s < 1).astype(float), "VIX/3M<.92": (s < .92).astype(float),
                    "f1/f2<.95": (f < .95).astype(float)}.items():
        for fill in ("settle", "open"):
            r = book(-0.4 * sig, P, fill=fill) + P.rf; print(f"{nm:12s} {fill:7s}", stats(r["2007":], P.rf), stats(r["2007":"2017"], P.rf), stats(r["2019":], P.rf))
    r = P.SPY_r; print("SPY", stats(r["2007":], P.rf), stats(r["2019":], P.rf))
    for t in "PUT BXM BXMD CNDR PUTY WPUT PPUT CLL CMBO BFLY VXTH".split(): print(t, stats(P[t].dropna().pct_change()["2007":], P.rf), stats(P[t].dropna().pct_change()["2019":], P.rf))
