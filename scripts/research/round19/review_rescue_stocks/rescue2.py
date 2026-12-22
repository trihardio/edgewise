"""Why the lab's exchange-file run of the Rescue Book made 6%: its rules had no price history before 2021-11."""
from book import *; from stress import fixed
D = load("splice"); F = features(D, state=False, breadth=0); S = np.load(ME / "data/sig.npz")["S"].any(0); days = pd.DatetimeIndex(D["days"]); names = list(D["names"]); col = {n: i for i, n in enumerate(names)}
R = pd.read_parquet(ME / "data/grid_rescue.parquet"); x, P = chain(R)
q = pd.read_parquet(ME.parent / "rescue_stocks/data/idx_sig_off.parquet"); q = q[~q.rule.str.contains("52w|recovery")]; q["c"] = q.sym.str[4:].map(col); q["t"] = days.get_indexer(pd.to_datetime(q.day)); q = q[(q.t >= 0) & q.c.notna()]
L = np.zeros_like(S); L[q.t.to_numpy(), q.c.astype(int).to_numpy()] = True; liq = F["cand"].copy(); b = {k: F[k].copy() for k in ("mom", "calm")}
cnt = lambda m: pd.Series((m & liq).sum(1), days).groupby(days.year).sum()[2022:].to_dict(); print("signals mine", cnt(S), "lab exchange run", cnt(L), "both", cnt(S & L))
pr = lambda v: pd.DataFrame(v).rank(axis=1, pct=True).to_numpy(np.float32)
def go(m, nm, ban=None, **kw):
    for k in b: F[k] = np.where(m & liq, b[k], np.nan).astype(np.float32); 
    if ban is not None:
        for k in b: F[k][:, ban] = np.nan
    F["sum"] = pr(F["mom"]) + pr(F["calm"]); z = fixed(D, F, P, **kw); stats(z, nm); print("    2023-26", round(((1 + z["2023":]).prod() ** (252 / len(z["2023":])) - 1) * 100, 1)); return z
go(S, "full warm-up"); H = S.copy(); H[days >= "2023-01-01"] = L[days >= "2023-01-01"]; go(H, "lab's short-history signals from 2023")
t1 = days.searchsorted(pd.Timestamp("2003-01-01")); al = np.zeros(len(names)); go(S, "again"); key = lambda c: (c.split("|")[0], *map(int, c.split("|")[1:]))
for v in {v for p in P.values() for v in p}:
    for i, a, e, r, _ in run(D, F, key(v), t1)[2]:
        if v in P.get(days[int(e)].year, []): al[int(i)] += r
go(S, "without best ten stocks", ban=np.argsort(-al)[:10]); 
F2 = features(D, floor=5e9, state=False, breadth=0); liq &= F2["cand"]; del F2; go(S, "Rp 5 bn floor")
t = pd.read_csv(ME / "returns_trend_splice.csv", index_col=0, parse_dates=True).ret; print("corr with trend book", round(t.corr(x), 2)); stats((t + x) / 2, "half each")
