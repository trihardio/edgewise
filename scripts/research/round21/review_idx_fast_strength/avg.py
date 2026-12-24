"""The repaired rule in my engine: the weekly voters' start day averaged over all five. Costs, late fills, luck, future-data check."""
from gap1 import *
VB = np.minimum(np.load(R20 / "data/final_W.npz")["W"].astype("float64"), .10); rb = F.run(VB)["ret"]
def grid(F, phs=range(5), cand=None, top=40):
    A = 0; n = len(phs)
    for ph in phs: FL.set_ph(ph); X = np.stack([F.voter(v) for v in GRID]); A = A + F.fin(F.weights(F.pick(X, top))) / n
    FL.set_ph(0); return A
A = grid(F); np.save(ME / "data/FW_avg.npy", A.astype("float32")); W = F.plus(VB, A); r = F.run(W)["ret"]; show("Vote Book", rb, F); show("Plus, five start days averaged", r, F); show("fast alone, averaged", F.run(A, cmax=.1)["ret"], F); C0 = F.plus(VB, A, shares=(0,)); rc = F.run(C0)["ret"]; show("clocks only", rc, F); show("fast share only", F.run(F.plus(VB, A, clocks=(0,)))["ret"], F)
o = slice(F.b0, None); pd.DataFrame(dict(date=F.days[o].date, ret=r[o].round(8))).to_csv(ME / "returns_vote_book_plus_corrected.csv", index=False)
for n, k in (("2x costs", dict(cx=2.)), ("one session late", dict(lag=1)), ("0.5% extra a side", dict(slip=.005)), ("Rp 1 bn", dict(cap=1e9))):
    show(n + ": Vote Book", F.run(VB, **k)["ret"], F); show(n + ": Plus", F.run(W, **k)["ret"], F)
big = D["v20"] >= 3e9; show("over Rp 3bn: Vote Book", F.run(np.where(big, VB, 0))["ret"], F); show("over Rp 3bn: Plus", F.run(np.where(big, W, 0))["ret"], F)
a, b = (r - F.rate)[o], (rb - F.rate)[o]; c = (rc - F.rate)[o]; n = len(a); g = np.random.default_rng(1); I = (g.integers(0, n - 40, (3000, n // 40 + 1))[:, :, None] + np.arange(40)).reshape(3000, -1)[:, :n]; s = lambda x: x[I].mean(1) / x[I].std(1) * 243 ** .5
for m, x, y in (("Plus - Vote Book", a, b), ("Plus - clocks only", a, c)): q = s(x) - s(y); print(m, "Sharpe gain", q.mean().round(2), np.quantile(q, [.05, .95]).round(2), "above 0 in", (q > 0).mean().round(2), "| annual return gain", round(100 * 243 * (x - y).mean(), 1), "t", round((x - y).mean() / (x - y).std() * n ** .5, 2))
