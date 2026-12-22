"""Rupiah and gold-in-rupiah timing, oil and gas calendar effects, pooled ridge model."""
import numpy as np, pandas as pd, lib as L, roll, book, warnings; warnings.filterwarnings("ignore")
rows = []; pr = lambda n, y, per: (rows.append(L.trial("extra", n, y)), print(f"{n:36s}", " ".join(f"{L.sr(y[a:b]):5.2f}" for a, b in per), "|", {k: float(v) for k, v in L.stat(y).items()}))
ec = pd.read_parquet(L.D / "x_ecb.parquet").ffill(); rt = pd.read_parquet(L.D / "x_rates.parquet"); idx = ec.index
def rate(s): q = rt[s].dropna(); q.index = q.index + pd.Timedelta(days=45 if s != "DTB3" else 1); return q.reindex(idx.union(q.index)).ffill().reindex(idx) / 100
idr, us = rate("IR3TIB01IDM156N"), rate("DTB3"); e = pd.read_parquet(L.D / "etf.parquet")["Adj Close|GLD"].dropna(); per = [("2006", "2012"), ("2013", "2019"), ("2020", "2026")]
def timing(x, k, cost, name, mode="ls"):
    """x: excess daily return of holding the asset. Signal at close t, filled next close."""
    c = x.cumsum(); v = x.ewm(span=60, min_periods=60).std()
    for r, s in {"hold": x * 0 + 1, "200d": np.sign(c - c.rolling(200).mean()), "tsm252": np.sign(x.rolling(252).sum()), "ewmac32": np.sign(c.ewm(span=32).mean() - c.ewm(span=128).mean())}.items():
        if mode == "lf": s = s.clip(lower=0)
        h = s.shift(2).fillna(0); pr(f"{name} {r}", (h * x - h.diff().abs().fillna(0) * cost)["2006":], per)
usd = ec.IDR / ec.USD; x = usd.pct_change() + (us - idr) / 252; print("sane USDIDR", usd["2005":].iloc[[0, -1]].round(0).to_list(), "IDR rate", idr.dropna().iloc[[0, -1]].tolist(), "carry %", round(100 * (idr - us)["2006":].mean(), 1))
timing(x["2005":], 1, .002, "USD against IDR deposit", "ls"); timing(x["2005":], 1, .002, "USD or IDR deposit", "lf")
g = e.reindex(idx).ffill(limit=5); gi = (g * usd); timing((gi.pct_change() - idr / 252)["2005":], 1, .005, "gold in rupiah over IDR deposit", "lf")
for c in ("SGD", "AUD", "JPY"): q = ec.IDR / ec[c]; timing((q.pct_change() + (rate({"SGD": "DTB3", "AUD": "IR3TIB01AUM156N", "JPY": "IR3TIB01JPM156N"}[c]) - idr) / 252)["2005":], 1, .002, f"{c} or IDR deposit", "lf")
# oil and gas weekdays: every year hold the sign of each weekday's past mean when |t| > 1.5
m, p = L.load(); r = p["chg"] / p["px"].shift().abs(); per = [("2000", "2009"), ("2010", "2017"), ("2018", "2024")]
for i in ("CRUDE_W", "GAS_US", "HEATOIL", "GASOILINE", "GOLD"):
    z = r[i].dropna(); 
    for nm, key in (("weekday", z.index.dayofweek), ("day of month", pd.Series(1, z.index).groupby(z.index.to_period("M")).cumcount().to_numpy()), ("month", z.index.month)):
        o = pd.Series(0.0, z.index)
        for y in range(2000, 2025):
            h = z[:str(y - 1)]; kk = pd.Series(key, z.index); a = h.groupby(kk[h.index]).agg(["mean", "std", "count"]); t = a["mean"] / a["std"] * np.sqrt(a["count"]); o[z.index.year == y] = kk[z.index.year == y].map(np.sign(t).where(t.abs() > 1.5, 0)).fillna(0)
        pr(f"{i} {nm}", (o * z - o.diff().abs().fillna(0) * m.costbp[i] / 1e4 * 1.5)["2000":], per)
# ridge: 5-day return on all forecasts, refit each January
m, p = L.load(ext=True); b = L.Book(m, p); F = book.forecasts(b); names = [n for n in F]; T = b.z.rolling(5).sum().shift(-6)          # earns from t+2 to t+6
w = b.weights(b.px.notna()); live = b.px.notna().to_numpy(); X = np.stack([np.nan_to_num(F[n].to_numpy()) for n in names], -1); yy = T.to_numpy(); per = L.PER
for lam in (1e3, 3e4):
    out = np.full(b.px.shape, np.nan); step = np.arange(300, len(X), 5)
    for y in range(1990, 2027):
        te = np.flatnonzero(b.px.index.year == y); tr = step[step < te[0] - 8]; A = X[tr][live[tr] & np.isfinite(yy[tr])]; t = np.clip(yy[tr][live[tr] & np.isfinite(yy[tr])], -8, 8); B = np.linalg.solve(A.T @ A + lam * np.eye(A.shape[1]), A.T @ t); out[te] = X[te] @ B
    f = b.norm(pd.DataFrame(np.where(live, out, np.nan), b.px.index, b.px.columns)); y = roll.runpos(b, roll.decorrelate(b, f * w).ewm(span=5).mean())["1991":]
    rows.append(L.trial("extra", f"ridge {lam:g}", y)); print(f"ridge {lam:g}", L.row(y), "2000+", round(L.sr(y["2000":]), 2), "2016+", round(L.sr(y["2016":]), 2), "fresh", round(L.sr(y["2024-04":]), 2))
L.log(rows)
