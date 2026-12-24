"""Last checks: the lab's day, week and month figures; the index without the same three stocks; dividend tax; draws of quarters."""
from engine import *
import pandas as pd
p = load(); d = p["days"]; tk = p["tk"].astype(str); C = p["C"].astype(float); T, n = C.shape; q = np.zeros(T); q[1:] = p["Q"][1:] / p["Q"][:-1] - 1; i0 = np.searchsorted(d, np.datetime64("2014-01-01")); DK = d[i0:]
bil = pd.read_parquet(D / "data/yh/BIL.parquet").adj_close.reindex(pd.DatetimeIndex(d)).ffill().pct_change().fillna(0).values[i0:]; QK = q[i0:]
def rd(f): x = pd.read_csv(f, parse_dates=[0]); x.columns = ["date", "ret"]; return x.set_index("date").ret
for nm, x in (("lab", rd(D.parent / "ndx_rotation/returns_strongest_few.csv")), ("lab corrected", rd(D / "returns_strongest_few_corrected.csv")), ("mine", rd(D / "returns_mine.csv")), ("QQQ", pd.Series(QK, DK.astype("datetime64[ns]")))):
    g = lambda f: (1 + x).resample(f).prod() - 1
    w, m = g("W"), g("ME"); s = stat(x.index.values.astype("datetime64[D]"), x.values); print(f"{nm}: {s['cagr']} sharpe {s['sharpe']} dd {s['dd']} | green days {100 * (x > 0).mean():.0f} weeks {100 * (w > 0).mean():.0f} months {100 * (m > 0).mean():.0f} | worst day {100 * x.min():.1f} {x.idxmin().date()} month {100 * m.min():.1f} {m.idxmin().date()}\n   {s['years']}")
ok = p["M"] & np.isfinite(C); r = np.zeros_like(C); r[1:] = np.nan_to_num(C[1:] / C[:-1] - 1)
for lab, out in (("all members", []), ("without NVDA TSLA MU", ["NVDA", "TSLA", "MU"])):
    w = np.where(ok & ~np.isin(tk, out), np.nan_to_num(p["MC"]), 0); w /= w.sum(1, keepdims=True); x = np.zeros(T); x[1:] = (w[:-1] * r[1:]).sum(1); print("value-weighted index of my members,", lab, stat(DK, x[i0:])["cagr"], "sharpe", stat(DK, x[i0:])["sharpe"])
# quarters drawn with replacement: the lab's corrected returns against QQQ at equal swings
x = rd(D / "returns_strongest_few_corrected.csv"); k = np.isin(DK.astype("datetime64[ns]"), x.index.values.astype("datetime64[ns]")); qk, b = QK[k], bil[k]; L = x.std() / qk.std(); e = np.log1p(x.values) - np.log1p(L * qk - (L - 1) * b - (L - 1) * .005 / 252); qu = pd.PeriodIndex(x.index, freq="Q").astype(str); S = pd.Series(e).groupby(np.asarray(qu)).sum().values; rng = np.random.default_rng(3)
z = rng.choice(S, (20000, len(S))).sum(1); print("quarters", len(S), "ahead of QQQ at equal swings in", round(100 * (z > 0).mean(), 1), "% of draws; quarters ahead", int((S > 0).sum()), "; without the best 3 quarters the sum of log gains over it falls from", round(S.sum(), 2), "to", round(np.sort(S)[:-3].sum(), 2))
# dividends: price-only against total return of the simple form, US withholding 30% (15% with a treaty)
P = {f.stem: pd.read_parquet(f) for f in (D / "data/yh").glob("*.parquet")}; one = dict(ns=(3,), ss=(5,), only_u=(0,), wts=(0,), sets={"6m": SETS["6m"]}); f = strengths(C, q); a = run(p, **one, f=f)[0][2][i0:]; C2 = C.copy(); meta = pd.read_csv(D / "data/panel_meta.csv")
for j in range(n):
    if meta.src[j] == "fresh": c = P[meta.used[j]].close.reindex(pd.DatetimeIndex(d)).ffill(limit=5).values; C2[:, j] = np.where(np.isfinite(C[:, j]), c, np.nan)
p2 = dict(p); p2["C"] = C2; b2 = run(p2, **one, f=f, ok=ok)[0][2][i0:]; y = stat(DK, a)["cagr"] - stat(DK, b2)["cagr"]; print("simple form", stat(DK, a)["cagr"], "price only", stat(DK, b2)["cagr"], "-> 30% tax on dividends costs about", round(.3 * y, 2), "points a year")
