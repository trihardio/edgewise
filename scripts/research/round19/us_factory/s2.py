"""Is the insider-cluster drift real? Fixed rule (3+ officers/directors, 0.1%+ of the company bought, at least one insider with no buy in 250 sessions, under $5bn): luck checks and trade audit."""
from sim import *
f = pd.read_parquet(D / "fe.parquet").sort_values("k"); f = f[(f.p >= 2) & ~(f.dv20 < 2e5) & (f.val30 > 25e3)]; f["pm"] = f.val30 / f.mc
x = cool(f[(f.nod >= 3) & (f.pm >= .001) & (f.mc < 5e9) & (f.fresh > 250)]); a = np.flatnonzero(yr == 2012)[0]; q = x[x.ent >= a]
for h in (5, 10): print("h", h, "n", len(q), "mean over IWM %", round(100 * q[f"a{h}"].mean(), 2), "median", round(100 * q[f"a{h}"].median(), 2), "win", round((q[f"a{h}"] > 0).mean(), 2), "Yahoo", round(100 * q[q.isopen][f"a{h}"].mean(), 2), "SEC", round(100 * q[~q.isopen][f"a{h}"].mean(), 2), "top1% out", round(100 * q[f"a{h}"].dropna().sort_values()[:-max(1, len(q) // 100)].mean(), 2)); print(q.groupby("y")[f"a{h}"].agg(lambda v: round(100 * v.mean(), 1)).to_dict())
w = q[q.a10.notna()].sort_values("a10"); nm = duckdb.sql(f"select cik,arg_max(tk,b) tk from '{D}/tk.parquet' group by 1").df().set_index("cik").tk
print([(str(days[r.ent]), nm.get(ciks[r.j]), round(r.p, 2), round(r.t10, 2), bool(r.isopen)) for r in w.tail(12).itertuples()]); print([(str(days[r.ent]), nm.get(ciks[r.j]), round(r.t10, 2)) for r in w.head(8).itertuples()])
# same stocks at other times: shift the entry by +40..+120 sessions; and other small stocks on the same day
rng = np.random.default_rng(0); RT = terminal(R); IW = etf("IWM"); cI = np.r_[0, np.cumsum(np.log1p(IW))]; h = 10
def fwd(j, k): return np.prod(1 + RT[k + 1:k + h + 1, j].astype("f8")) - np.exp(cI[k + h + 1] - cI[k + 1])
late = np.array([fwd(j, k) for j, k in zip(q.j, q.ent) if k + h < T]); print("event close->+10d", round(100 * late.mean(), 2))
for s in (-60, 40, 80, 120): v = [fwd(j, k + s) for j, k in zip(q.j, q.ent) if k + s + h < T and k + s + h < LAST[j]]; print("same stock shifted", s, round(100 * np.mean(v), 2))
Q = f[["j", "k", "mc", "p"]]; al = pd.DataFrame(P[::21]).notna().values; v = []
for k in q.ent:
    if k + h < T:
        c = rng.integers(0, N, 40); c = [j for j in c if np.isfinite(P[max(0, k - 3):k + 1, j]).any() and np.nanmax(P[max(0, k - 3):k + 1, j]) >= 2 and LAST[j] > k][:3]; v += [fwd(j, k) for j in c]
print("random stock same day", round(100 * np.mean(v), 2), len(v))
