"""Rescue Book rebuilt: same simulator, candidates = days when any of the 11 rules fires on a liquid stock. Exchange data from 2020, dead names in."""
from book import *; from stress import fixed
D = load("splice"); F = features(D, state=False, breadth=0); fire = np.load(ME / "data/sig.npz")["S"].any(0); days = pd.DatetimeIndex(D["days"]); yr = lambda m: pd.Series(m.sum(1), days).groupby(days.year).sum()
liq = F["cand"].copy(); base = {}
for q in ("mom", "calm"): base[q] = np.where(fire & liq, F[q], np.nan).astype(np.float32)
pr = lambda x: pd.DataFrame(x).rank(axis=1, pct=True).to_numpy(np.float32); base["sum"] = pr(base["mom"]) + pr(base["calm"]); F.update(base); F["cand"] = fire & liq
print("candidates a year", yr(F["cand"]).to_dict())
R = grid(D, F); R.columns = ["|".join(map(str, c)) for c in R.columns]; R.to_parquet(ME / "data/grid_rescue.parquet"); x, P = chain(R); stats(x, "rescue splice"); x.rename("ret").rename_axis("date").to_csv(ME / "returns_rescue_splice.csv")
lab = pd.read_csv(ME.parent / "rescue_stocks/returns_idx_rescue_book.csv", index_col=0, parse_dates=True).ret; j = pd.concat([x, lab], axis=1, sort=True).dropna(); print("corr with lab", j.corr().iloc[0, 1].round(3))
stats(R.mean(axis=1)["2008":], "mean of 144"); stats(fixed(D, F, P, cm=2.), "costs x2"); stats(fixed(D, F, P, delay=1), "one session late")
cg = lambda z: ((1 + z).prod() ** (252 / len(z)) - 1) * 100
def row(nm, rnd=False, drop=.2, n=12, **kw):
    a = []
    for k in range(n):
        u = np.random.default_rng(100 + k).random(liq.shape, np.float32)
        for q in base: F[q] = np.where((u > drop) & (fire & liq), u if rnd else base[q], np.nan).astype(np.float32)
        a.append(fixed(D, F, P, **kw))
    for q in base: F[q] = base[q]
    A = np.array([[cg(z), sharpe(z), cg(z["2023":]), cg(z["2021":])] for z in a]); lo, md, hi = np.percentile(A, [5, 50, 95], axis=0)
    print(f"{nm:30s} CAGR {md[0]:5.1f} ({lo[0]:.1f}..{hi[0]:.1f}) Sh {md[1]:.2f} | 2023-26 {md[2]:.1f} ({lo[2]:.1f}..{hi[2]:.1f}) | 2021-26 {md[3]:.1f}", flush=True)
row("a fifth missed"); row("2x costs", cm=2.); row("random order", rnd=True); row("Rp 100m, impact", acct=1e8, pc=.1, impact=.1)
from collections import Counter; days_ = D["days"]
t1 = days.searchsorted(pd.Timestamp("2003-01-01")); v = ("mom", 10, 1, 1, 3); tr = run(D, F, v, t1)[2]; print("trades", len(tr), "mean", (tr[:, 3].mean() * 100).round(2))
# random stock-days with the same daily count in the trend state, same exits: mean trade
