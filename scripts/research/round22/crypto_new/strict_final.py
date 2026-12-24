"""The claim: facts chosen each January from all 118 fact-directions by their past Sharpe on the top 100 coins, best 10, 14 daily parts, one netted book. Leave-outs, luck, and the same choice traded on coins ranked 101-200."""
import g3, g5
from g2 import *
from f1 import rep
m = P.idx >= pd.Timestamp("2023-11-01"); A = {**{f"g3_{k}": v for k, v in g3.F.items()}, **{f"g5_{k}": v for k, v in g5.F.items()}}; J = pd.to_datetime(["2024-01-01", "2025-01-01", "2026-01-01"]); t0 = P.idx >= J[0]
R = pd.DataFrame({f"{k}|{sg}": book(P, sleeves(sg * F, U, 14))[0][m] for k, F in A.items() for sg in (1, -1)}, P.idx[m]); U2 = P.uni(200) & ~P.uni(100)
def chain(u, pick):
    W = np.zeros(P.o.shape)
    for a, b in zip(J, [*J[1:], pd.Timestamp("2027-01-01")]): t = (P.idx >= a) & (P.idx < b); W[t] = (sum(sleeves(int(k.split("|")[1]) * A[k.split("|")[0]], u, 14) for k in pick[a]) / len(pick[a]))[t]
    return W
def out(W, nm, k=1.0): y = pd.Series(book(P, W, k)[0][t0], P.idx[t0]); rep(y, nm); return y
best = {a: list(R[R.index < a].apply(lambda v: st(v)["sh"] if len(v) > 50 else v.mean()).nlargest(10).index) for a in J}
for a, p in best.items(): print(a.year, p)
W = chain(U, best); y = out(W, "strict chain, best 10 each January"); y.rename("ret").rename_axis("date").to_csv(HERE / "returns_gate_crowd_strict.csv"); out(W, "  2x costs", 2.0); out(np.vstack([np.zeros((1, W.shape[1])), W[:-1]]), "  a day late")
pc = (W * P.net)[t0].sum(0); o = np.argsort(-pc)
for n in (5, 10): Q = W.copy(); Q[:, o[:n]] = 0; out(Q, f"  without its {n} best coins")
b = P.net[t0][:, P.cols.index("BTCUSDT")]; q = (1 + y).resample("QE").prod() - 1; print("days", len(y), y.index[0].date(), y.index[-1].date(), "gross", round(np.abs(W[t0]).sum(1).mean(), 2), "turnover", round(book(P, W)[2][t0].mean(), 3), "beta to bitcoin", round(np.cov(y, b)[0, 1] / b.var(), 3), "t", round(y.mean() / y.std() * len(y) ** .5, 2), "quarters", (100 * q).round(1).tolist(), "worst week", round(100 * ((1 + y).resample("W").prod() - 1).min(), 1), "worst month", round(100 * ((1 + y).resample("ME").prod() - 1).min(), 1))
W2 = chain(U2, best); z2 = out(W2, "SAME CHOICE on coins ranked 101-200"); z2.rename("ret").rename_axis("date").to_csv(D / "tmp_strict_fresh.csv"); out(W2, "  2x costs", 2.0); print("correlation with the top 100 book", round(z2.corr(y), 2))
# one trade = one coin in one daily part of one chosen fact, held 14 days, after costs and funding
T = len(P.idx); lr = np.vstack([np.zeros((1, len(P.cols))), np.log1p(np.clip(np.nan_to_num(P.ret), -.999, None)).cumsum(0)]); fu = np.vstack([np.zeros((1, len(P.cols))), np.nan_to_num(P.fp).cumsum(0)]); f = np.full(P.ret.shape, np.nan); f[:T - 14] = np.exp(lr[14:T] - lr[:T - 14]) - 1 - (fu[14:T] - fu[:T - 14]); v = []
for a, b_ in zip(J, [*J[1:], pd.Timestamp('2027-01-01')]):
    for k in best[a]: w = sleeves(int(k.split('|')[1]) * A[k.split('|')[0]], U, 1); x = np.where((w != 0) & ((P.idx >= a) & (P.idx < b_))[:, None], np.sign(w) * f - 2 * P.side, np.nan); v.append(x[~np.isnan(x)])
v = np.concatenate(v); print('trades', len(v), 'won %', round(100 * (v > 0).mean(), 1), 'mean %', round(100 * v.mean(), 2), 'won', round(100 * v[v > 0].mean(), 1), 'lost', round(100 * v[v < 0].mean(), 1), 'worst', round(100 * v.min()), 'fortnights', int(t0.sum() // 14))
rng = np.random.default_rng(4); cs = list(R.columns); nl = []
for _ in range(60): nl.append(st(pd.Series(sum(book(P, w)[0] for w in [chain(U, {a: list(rng.choice(cs, 10, replace=False)) for a in J})])[t0], P.idx[t0]))["sh"]) if _ < 25 else None
print("ten fact-directions drawn at random each January, net Sharpe 5/50/95/max", np.round([*np.percentile(nl, [5, 50, 95]), max(nl)], 2)); sh = []
for _ in range(60):
    V = np.zeros(W.shape)
    for a, b_ in zip(J, [*J[1:], pd.Timestamp("2027-01-01")]): tt = np.flatnonzero((P.idx >= a) & (P.idx < b_)); live = np.flatnonzero(U[tt].any(0)); V[np.ix_(tt, live)] = W[np.ix_(tt, rng.permutation(live))]
    sh.append(st(book(P, np.where(np.isnan(P.ret), 0, V))[1][t0])["sh"])
print("same weights on other coins, GROSS Sharpe 5/50/95/max", np.round([*np.percentile(sh, [5, 50, 95]), max(sh)], 2), "the book gross", round(st(book(P, W)[1][t0])["sh"], 2)); v = pd.Series(P.net[t0][:, P.cols.index("BTCUSDT")], P.idx[t0]); print("bitcoin at the same swings", {k: round(float(x), 2) for k, x in st(v * y.std() / v.std()).items()}); log([["strict_final", "best10|ranks101-200", round(st(z2)["cagr"], 1), round(st(z2)["sh"], 2), round(st(z2)["dd"], 1), "", ""]])
