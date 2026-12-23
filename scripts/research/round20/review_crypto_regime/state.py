"""Independent rebuild, step 1: the "coins move as one" state from raw daily closes. Row D = known at the close of day D (00:00 UTC of D+1)."""
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; R19 = H.parents[1] / "round19"

def panel(src):
    T = R19 / "trend/data"
    if src == "perp":
        c = pd.read_parquet(T / "p4_close.parquet"); q = pd.read_parquet(T / "p4_qv.parquet")
        k = [x for x in c.columns if x.startswith("binance:")]; c, q = c[k], q[k]
        c.columns = q.columns = [x[8:] for x in k]
        d = c.index.normalize(); q = q.groupby(d).sum(min_count=1); c = c[c.index.hour == 20]; c.index = c.index.normalize()
        e = pd.read_parquet(R19 / "flowbook/data/dec_bars.parquet"); e = e[e.index.get_level_values("sym").str.endswith("USDT")]
        c = pd.concat([c, e.close.unstack("sym")]); q = pd.concat([q, e.qv.unstack("sym")])
    else:
        c = pd.read_parquet(T / "spot_close.parquet"); q = pd.read_parquet(T / "spot_qv.parquet")
    c.index = pd.DatetimeIndex(c.index).as_unit("ns"); q.index = pd.DatetimeIndex(q.index).as_unit("ns")
    ix = pd.date_range(c.index[0], c.index[-1], tz="UTC"); return c.reindex(ix).astype("float64"), q.reindex(ix).astype("float64")

def rank(s, n=730, mn=180):
    return s.rolling(n, min_periods=mn).apply(lambda v: (np.sum(v < v[-1]) + .5 * (np.sum(v == v[-1]) + 1)) / len(v), raw=True)

def state(c, q, top=80, minq=2e6, n1=30, nz=20, n3=90, drop=("USDCUSDT", "BUSDUSDT", "TUSDUSDT", "FDUSDUSDT", "USDPUSDT", "DAIUSDT", "PAXUSDT", "USDSUSDT", "USTUSDT", "EURUSDT", "GBPUSDT", "AUDUSDT", "BTCDOMUSDT", "DEFIUSDT")):
    keep = [x for x in c.columns if x not in drop and not x.endswith(("UPUSDT", "DOWNUSDT", "BULLUSDT", "BEARUSDT"))]
    c, q = c[keep], q[keep]; r = c.pct_change(fill_method=None); r = r.where(r.abs() < 5)
    med = q.rolling(30, min_periods=20).median(); age = c.notna().cumsum(); ok = (med >= minq) & (age >= 30) & c.notna()
    m = ok & (med.where(ok).rank(axis=1, ascending=False) <= top)
    sd = r.rolling(30, min_periods=25).std(); zbar = (r / sd).where(m).mean(axis=1)
    def corr(n):
        o = pd.Series(np.nan, r.index); V = r.values; M = m.values
        for i in range(n, len(r)):
            j = M[i]; w = V[i - n + 1:i + 1][:, j]; w = w[:, np.isfinite(w).mean(0) >= .8] if j.any() else w
            if w.shape[1] >= 10: o.iloc[i] = np.nanvar(np.nanmean(w, axis=1), ddof=1) / np.nanvar(w, axis=0, ddof=1).mean()
        return o
    f = pd.DataFrame(dict(corr30=corr(n1), corrz=(zbar ** 2).rolling(nz, min_periods=nz - 2).mean(), corr90=(zbar ** 2).rolling(n3, min_periods=60).mean(), n=m.sum(axis=1)))
    for k in ("corr30", "corrz", "corr90"): f["r_" + k] = rank(f[k])
    f["state"] = f[["r_corr30", "r_corrz", "r_corr90"]].mean(axis=1, skipna=False); return f

if __name__ == "__main__":
    for s in ("perp", "spot"):
        f = state(*panel(s)); f.to_parquet(H / f"data/state_{s}.parquet"); g = f.dropna(subset=["state"])
        print(s, g.index[0].date(), g.index[-1].date(), "last", g.state.iloc[-1].round(3), "share>=.6", (g.state >= .6).groupby(g.index.year).mean().round(2).to_dict(), "n", f.n.groupby(f.index.year).median().to_dict())
    a = pd.concat([pd.read_parquet(H / f"data/state_{s}.parquet").state for s in ("perp", "spot")], axis=1).dropna(); print("perp v spot corr", a.corr().iloc[0, 1].round(3))
