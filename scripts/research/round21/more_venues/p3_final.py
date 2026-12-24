"""Which exchanges' top traders to follow. Seven sets of venues, same coins list (100 most traded Binance perps of the month before), same 243 versions. The set itself is also chosen from the past
only, every half year. Then the plain question: is Gate + OKX better than the paper book's Binance + Gate at equal risk, and is that luck? OKX stamps corrected (p3lib.okx)."""
from p3lib import *
r, f, can = rl.returns(); days = rl.days; ix = days + pd.Timedelta(days=1); s1 = len(days) - 2; s0 = int(np.searchsorted(days, pd.Timestamp("2024-04-01"))); rng = np.random.default_rng(5)
rl.Z = {k: rl.Z[k] for k in rl.Z.files if k[:2] in ("B_", "G_")} | {f"X_{k}": v for k, v in okx(rl.C, days).items()}; F = {e: rl.facts(e, rl.M) for e in "BGX"}
A, Rs, Ws = {}, {}, {}; first = pd.Timestamp("2025-01-01")
for s in ("B", "G", "X", "BG", "BX", "GX", "BGX"):
    sig = {k: rl.rk(sum(F[e][k] for e in s)) for k in F["B"]}; W, R = both(sig, r, f, can, s0, s1, ix, first="2025-01-01"); Ws[s] = W
    for b in W: A[s, b] = pd.Series(rl.pnl(W[b], r, f, .0015)[0], ix)[s0:s1]
    Rs[s] = R[s0:s1]; x = A[s, "avg"]; print(f"{s:4s} average", sm(x), "| chain from 2025", sm(A[s, "chain"][first:]), "| coins held a day", round(float((np.abs(W["avg"][s0:s1]) > 0).sum(1).mean())), flush=True)
pts = [t for t in pd.date_range(first, ix[s1 - 1], freq="MS") if t.month in (1, 7)]; i = ix[s0:s1]
for nm, pool in (("set chosen, average of its 243", None), ("20 best of all 7 x 243", 1)):
    out, pick = [], []
    for a, b in zip(pts, pts[1:] + [i[-1] + pd.Timedelta(days=1)]):
        m, q = i < a - pd.Timedelta(days=1), (i >= a) & (i < b)
        if pool is None: k = max(Ws, key=lambda s: (lambda z: z.mean() / z.std())(A[s, "avg"][m])); out.append(A[k, "avg"][q]); pick.append(k)
        else: Z = np.hstack([Rs[s] for s in Ws]); k = np.argsort(-(Z[m].mean(0) / Z[m].std(0)))[:20]; out.append(pd.Series(Z[q][:, k].mean(1), i[q])); pick.append(pd.Series([list(Ws)[j // 243] for j in k]).value_counts().to_dict())
    print(nm, pick, sm(pd.concat(out)))
for b in ("avg", "chain"):
    x, y = A["GX", b], A["BG", b]
    if b == "chain": x, y = x[first:], y[first:]
    v = y.rolling(60).std().shift(1) / x.rolling(60).std().shift(1); d = (x * v - y).dropna(); w = d.resample("W").sum(); z = np.array([d.to_numpy()[(rng.integers(0, len(d) - 10, len(d) // 10)[:, None] + np.arange(10)).ravel()].mean() for _ in range(4000)])
    print(b, "GX at the swings of BG, less BG: % a year", {int(k): round(100 * float(g.sum()), 1) for k, g in d.groupby(d.index.year)}, "weekly t", round(float(w.mean() / w.std() * len(w) ** .5), 2), "chance it is not better", round(float((z <= 0).mean()), 2), "| daily correlation", round(float(x.corr(y)), 2))
w = Ws["GX"]; z = slice(int(np.searchsorted(ix, first)), s1)
for lag, cost in ((1, .0015), (1, .003), (2, .0015)):
    r2, f2, _ = rl.returns(lag=lag); y = pd.Series(rl.pnl(w["chain"], r2, f2, cost)[0], ix)[z]; print("GX chain, fill day", lag, "cost", cost, sm(y))
own = float((w["chain"][z] * (r - f)[z]).sum()); nul = []
for _ in range(300):                                                                     # luck: the same weights handed to other members of the same day
    p = rng.permutation(w["chain"].shape[1]); y = np.where(rl.M & can, w["chain"][:, p], 0); nul.append(float((y[z] * (r - f)[z]).sum() / max(np.abs(y[z]).sum(), 1e-9) * np.abs(w["chain"][z]).sum()))
print("luck: sum before costs, own", round(100 * own), "shuffled best of 300", round(100 * max(nul)), "as good", sum(n >= own for n in nul)); print("coins", tops(w["chain"][z], r[z], f[z]))
print("quarter to date", {q: round(100 * float((1 + g).prod() - 1), 1) for q, g in A["GX", "chain"][first:].groupby(A["GX", "chain"][first:].index.to_period("Q").astype(str))})
A["GX", "chain"][first:].rename("ret").rename_axis("date").to_csv(H / "returns_lean_gate_okx.csv")
