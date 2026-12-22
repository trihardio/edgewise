"""One row per Form 4 purchase filing that really happened near the market price, with what was known at the time -> data/ev.parquet"""
from lib import *
b = pd.read_parquet(D / "buys.parquet"); b = b[b.val.notna() & (b.val > 0) & (b.kd >= pd.Timestamp("2010-01-05", tz="UTC"))]
col = {k: j for j, k in enumerate(ciks)}; b["j"] = b.cik.map(col); print("filings", len(b), "with a price series", b.j.notna().sum()); b = b[b.j.notna()]; b["j"] = b.j.astype(int)
et = b.kd.dt.tz_convert("America/New_York").dt.tz_localize(None); b["k"] = np.searchsorted(days, et.values.astype("datetime64[D]"), side="right")   # first trading day after the acceptance date: fills happen at that day's close or later
b["k0"] = np.searchsorted(days, b.ed1.values.astype("datetime64[D]"), side="right") - 1; b["ka"] = np.searchsorted(days, b.ed0.values.astype("datetime64[D]"))
b = b[(b.k < T) & (b.k0 >= 0)].sort_values(["k", "kd"]).reset_index(drop=True)
Pf = pd.DataFrame(P).ffill(limit=10).values
lo = np.array([np.nanmin(Pf[max(0, min(a, c)):c + 1, j]) if np.isfinite(Pf[max(0, min(a, c)):c + 1, j]).any() else np.nan for a, c, j in zip(np.maximum(b.ka, b.k0 - 10), b.k0, b.j)]); hi = np.array([np.nanmax(Pf[max(0, min(a, c)):c + 1, j]) if np.isfinite(Pf[max(0, min(a, c)):c + 1, j]).any() else np.nan for a, c, j in zip(np.maximum(b.ka, b.k0 - 10), b.k0, b.j)])
b["real"] = (b.px > lo * .93) & (b.px < hi * 1.07); b["p"] = Pf[b.k - 1, b.j]; b["gap"] = b.p / b.px - 1
sh = pit_shares(); mc = np.full(len(b), np.nan)
for n, (ci, k, p) in enumerate(zip(b.cik, b.k, b.p)):
    s = sh.get(ci)
    if s is not None:
        q = np.searchsorted(s[0], k, side="right") - 1
        if q >= 0: mc[n] = s[1][q] * p
b["mc"] = mc
L = np.cumsum(np.log1p(np.clip(R.astype("f8"), -.999, 9)), 0)
for w in (21, 126, 252): b[f"m{w}"] = np.where(b.k - 1 - w >= 0, np.exp(L[b.k - 1, b.j] - L[np.maximum(b.k - 1 - w, 0), b.j]) - 1, np.nan)
b["trd60"] = [np.isfinite(P[max(0, k - 60):k, j]).mean() for k, j in zip(b.k, b.j)]
b = b[b.real].reset_index(drop=True); print("at market", len(b))
# cluster facts from filings public by the same evening (same k) or in the last 30 calendar days
b["kday"] = days[b.k.values - 1]; out = np.zeros((len(b), 5))
rec = {}
for n, (j, k, ins, val, off, ten, dr) in enumerate(zip(b.j, b.k, b.ins, b.val, b.off, b.ten, b.dir)):
    q = [x for x in rec.get(j, []) if x[0] >= k - 21]; q.append((k, ins, val, off, ten, dr)); rec[j] = q
    out[n] = len({x[1] for x in q}), sum(x[2] for x in q), len({x[1] for x in q if x[3]}), len({x[1] for x in q if x[3] or x[5]}), max(x[2] for x in q)
b[["nins", "val30", "noff", "nod", "maxv"]] = out
# routine buyer: bought in the same calendar month in each of the two years before (Cohen, Malloy, Pomorski)
key = {(i, j, y, m) for i, j, y, m in zip(b.ins, b.j, b.ed1.dt.year if hasattr(b.ed1, "dt") else pd.to_datetime(b.ed1).dt.year, pd.to_datetime(b.ed1).dt.month)}
e = pd.to_datetime(b.ed1); b["routine"] = [((i, j, y - 1, m) in key) and ((i, j, y - 2, m) in key) for i, j, y, m in zip(b.ins, b.j, e.dt.year, e.dt.month)]
b["hc"] = b.sh / (b.own - b.sh).clip(lower=1)
b.drop(columns=["kday"]).to_parquet(D / "ev.parquet"); print(b[["val", "p", "mc", "nins", "val30", "gap", "m126", "trd60"]].describe(percentiles=[.1, .5, .9]).to_string()); print(b.mc.notna().groupby(yr[b.k]).mean().round(2).to_dict())
