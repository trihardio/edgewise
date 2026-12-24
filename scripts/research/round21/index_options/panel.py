"""Daily panel for the lab: S&P 500 total return, T-bill return, Cboe option indexes, VIX, VIX3M, implied and realised stock correlation, VIX futures."""
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import norm
H = Path(__file__).resolve().parent
U = H.parents[1] / "round19/us_leverage/data"
IDX = "PUT PUTY PUTR BXM BXMD CNDR BFLY CMBO PPUT CLL VXTH WPUT VPD VPN LOVOL".split()
def cboe(s):
    d = pd.read_csv(H / f"data/cboe/{s}.csv"); d.index = pd.to_datetime(d.iloc[:, 0]); x = pd.to_numeric(d.iloc[:, -1], errors="coerce")
    return x[x > 0].groupby(level=0).last().rename(s)
def build():
    u = pd.read_parquet(U / "panel.parquet"); P = pd.DataFrame({"spx": u.SPX, "rf": u.cash}).loc["1986-01-01":]
    for s in ("VIX", "VIX3M", "VIX6M", "VIX9D", "VVIX", "SKEW", "COR1M", "COR3M", "COR6M", "COR1Y", "DSPX", "VIXEQ", "VXN", "RVX"): P[s] = cboe(s).reindex(P.index)
    P["VIX3M"] = P.VIX3M.fillna(u.VIX3M)
    for s in IDX: P[s] = cboe(s).reindex(P.index).pct_change(fill_method=None)
    P.loc[:"1991-12-31", "PUT"] = np.nan
    L = (U / "49_Industry_Portfolios_daily.csv").read_text().splitlines(); i = next(k for k, l in enumerate(L) if l.startswith(",Agric")); rows = []
    for l in L[i + 1:]:
        if not l[:8].isdigit(): break
        if l[:8] >= "19850101": rows.append(l.split(","))
    I = pd.DataFrame(rows).set_index(0).astype("float32"); I.index = pd.to_datetime(I.index); I = I.where(I > -99) / 100
    print("industries", I.shape, I.index[-1].date())
    # average pair correlation from variances: (var of the equal-weight sum of standardised returns) for 21 days
    for n in (21, 63):
        v = np.empty(len(I)) * np.nan; A = I.fillna(0).to_numpy("float64")
        for t in range(n - 1, len(A)):
            c = np.corrcoef(A[t - n + 1:t + 1].T); k = len(c); v[t] = (c.sum() - k) / (k * (k - 1))
        P[f"RC{n}"] = pd.Series(v, I.index).reindex(P.index) * 100
    v = pd.read_parquet(U / "vxst.parquet"); P[["vx", "vx_on", "f1", "f2"]] = v.reindex(P.index)[["vx", "vx_on", "f1", "f2"]]
    for n in (10, 21): P[f"rv{n}"] = np.sqrt((np.log1p(P.spx) ** 2).rolling(n).mean() * 252) * 100
    # model delta of the PUT index: one-month at-the-money put sold on the third Friday, priced with VIX
    lvl = (1 + P.spx).cumprod(); d = P.index; fri = pd.date_range("1986-01-01", "2027-03-01", freq="WOM-3FRI"); roll = [d[d.searchsorted(f, "right") - 1] for f in fri if f <= d[-1]]
    K = lvl.reindex(roll).reindex(d, method="ffill"); nxt = pd.Series(fri[np.minimum(fri.searchsorted(d, "right"), len(fri) - 1)], d); T = ((nxt - d).dt.days.clip(lower=0) + .5) / 365
    s = P.VIX.fillna(20) / 100 * np.sqrt(T); P["pdelta"] = norm.cdf(-(np.log(lvl / K) + s ** 2 / 2) / s); P["roll"] = d.isin(roll)
    P.to_parquet(H / "data/panel.parquet"); return P
def pct(x): return (x.rolling(252, 126).rank(pct=True) + x.rolling(126, 63).rank(pct=True)) / 2
def st(r, rf=None):
    r = r.dropna(); e = (1 + r).cumprod(); x = r - (rf.reindex(r.index) if rf is not None else 0); n = len(r) / 252
    return dict(cagr=round((e.iloc[-1] ** (1 / n) - 1) * 100, 1), sh=round(x.mean() / x.std() * 252 ** .5, 2), dd=round((1 - e / e.cummax()).max() * 100, 1), worst=round(r.min() * 100, 1))
if __name__ == "__main__":
    P = build(); print(P.shape, P.index[-1].date()); print(P.notna().idxmax().dt.date.to_dict()); print(P[["COR1M", "COR3M", "RC21", "RC63", "VIX"]].corr().round(2).to_string())
    print("PUT hedged by model delta vs raw beta", round((P.PUT - P.rf).corr(P.pdelta.shift() * P.spx), 3))
