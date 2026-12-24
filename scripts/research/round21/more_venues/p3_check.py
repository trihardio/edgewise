"""Attacks on the Gate + OKX lean: coins OKX has delisted (its API only answers for coins listed today), a fair shuffle, the time before October 2025, wild coins, a cap per coin, both books together."""
from p3lib import *
import re
r, f, can = rl.returns(); days = rl.days; ix = days + pd.Timedelta(days=1); s1 = len(days) - 2; s0 = int(np.searchsorted(days, pd.Timestamp("2024-04-01"))); rng = np.random.default_rng(7); first = pd.Timestamp("2025-01-01")
rl.Z = {k: rl.Z[k] for k in rl.Z.files if k[:2] in ("B_", "G_")} | {f"X_{k}": v for k, v in okx(rl.C, days).items()}; F = {e: rl.facts(e, rl.M) for e in "BGX"}
net = lambda W, c=.0015: pd.Series(rl.pnl(W, r, f, c)[0], ix)[s0:s1]
# 1. coins OKX once traded but whose ratios it no longer serves: alive on OKX on a day if its funding archive has that day
FU = H.parents[1] / "round20/carry/data/okx_fund"; L = np.zeros(rl.M.shape, bool); dead = []
for j, c in enumerate(rl.C):
    p = FU / f"{re.sub(r'^1(?:000)+', '', c[:-4])}.parquet"
    if not p.exists(): continue
    t = pd.to_datetime(pd.read_parquet(p, columns=["funding_time"]).funding_time, unit="ms"); a, b = t.min().floor("D"), t.max().floor("D"); L[:, j] = (days >= a) & (days <= b)
    if not np.isfinite(rl.Z["X_ttp"][:, j]).any(): dead.append(c[:-4])
has = np.isfinite(rl.Z["X_ttp"]); n = (rl.M & L)[s0:s1]
print("member days OKX traded", int(n.sum()), "| share without OKX ratios", round(float((n & ~has[s0:s1]).sum() / n.sum()), 3), "| such coins", len(dead), dead[:15])
G, X = F["G"], F["X"]; V = {"Gate + OKX": {k: G[k] + X[k] for k in G}, "same, delisted coins ranked by Gate alone": {k: G[k] + np.where(np.isfinite(X[k]), X[k], np.where(L, G[k], np.nan)) for k in G},
     "Gate, every coin": G, "Gate, coins OKX serves": {k: np.where(np.isfinite(X[k]), G[k], np.nan) for k in G}, "Gate, coins OKX traded that day, dead ones too": {k: np.where(L & (days <= pd.Timestamp("2026-11-25"))[:, None] | (days > pd.Timestamp("2026-11-25"))[:, None] & np.isfinite(X[k]), G[k], np.nan) for k in G}, "Gate, coins OKX never traded or dropped": {k: np.where(L | np.isfinite(X[k]), np.nan, G[k]) for k in G},
     "OKX": X, "Gate + OKX, any coin on either": {k: np.where(np.isfinite(G[k]), G[k], X[k]) + np.where(np.isfinite(X[k]), X[k], G[k]) for k in G}}
W = {}
for nm, s in V.items():
    W[nm], _ = both({k: rl.rk(v) for k, v in s.items()}, r, f, can, s0, s1, ix, first="2025-01-01"); a, c = net(W[nm]["avg"]), net(W[nm]["chain"])[first:]
    print(f"{nm:44s} average", sm(a), "| before Oct 2025", rl.stat(a[:"2025-09"])["cagr"], "| chain", sm(c), flush=True)
A = W["Gate + OKX"]; a, c = net(A["avg"]), net(A["chain"])[first:]; q = a[:"2025-09"].resample("W").sum(); print("before October 2025, average: weekly t", round(float(q.mean() / q.std() * len(q) ** .5), 2), "weeks", len(q)); q = c.resample("W").sum(); print("chain: weekly t", round(float(q.mean() / q.std() * len(q) ** .5), 2), "weeks", len(q))
# 2. luck: each day the weights go to other members of the day that have a signal; two fixed random orders make the exchange last as long as the real positions do
z = slice(int(np.searchsorted(ix, first)), s1); ok = np.isfinite(V["Gate + OKX"][("both", 1)]) & can; own = rl.stat(net(A["chain"])[first:])["sharpe"]; nul = []
for _ in range(200):
    u, v = rng.random(ok.shape[1]), rng.random(ok.shape[1]); Y = np.zeros_like(A["chain"])
    for t in range(z.start - 1, z.stop):
        m = np.flatnonzero(ok[t] | (A["chain"][t] != 0)); Y[t, m[np.argsort(v[m])]] = A["chain"][t, m[np.argsort(u[m])]]
    x = net(Y, 0)[first:]; nul.append(rl.stat(x)["sharpe"])
g = rl.stat(net(A["chain"], 0)[first:])["sharpe"]; print("fair shuffle, before costs: own Sharpe", g, "| shuffled mean", round(np.mean(nul), 2), "95th", round(np.percentile(nul, 95), 2), "best", round(max(nul), 2), "| as good", sum(k >= g for k in nul), "of 200")
# 3. a cap per coin again, and the largest single days
P = pd.DataFrame(rl.O).ffill(); v4 = (np.log(P).diff().rolling(180, min_periods=60).std() * 6 ** .5).to_numpy(); i = np.nan_to_num(pd.Series(range(len(rl.grid)), rl.grid).reindex(days + pd.Timedelta(days=1)).to_numpy(), nan=len(rl.grid) - 1).astype(int)
for nm, Y in {"sized by volatility, half": cap_vol(A["chain"], v4[i], .5), "loss cap 2% in 30 days": cap_pnl(A["chain"], r, f, .02, None, 30), "gain cap 3% in 30 days": cap_pnl(A["chain"], r, f, None, .03, 30)}.items(): print(f"{nm:28s}", sm(net(Y)[first:]), "tops", tops(Y[z], r[z], f[z]))
print("worst days", (100 * c.nsmallest(5)).round(1).to_dict().__repr__()[:260]); k = np.argsort(-(A["chain"][z] * (r - f)[z]).sum(0))[:10]; print("best coins", [rl.C[j][:-4] for j in k], "| largest weight of one coin", round(float(np.abs(A["chain"][z]).max()), 3))
# 4. beside the paper book
B = net(both({k: rl.rk(F["B"][k] + F["G"][k]) for k in G}, r, f, can, s0, s1, ix, first="2025-01-01")[0]["chain"])[first:]; h = (B + c) / 2; print("paper book", sm(B), "\nhalf and half", sm(h), "| chance of losing half at 1x/2x/3x", [round(float(np.mean([(np.cumprod(1 + k * c.to_numpy()[(rng.integers(0, len(c) - 10, 37)[:, None] + np.arange(10)).ravel()[:365]]).min() < .5) for _ in range(2000)])), 3) for k in (1, 2, 3)], "| at 2x", sm(2 * c))
