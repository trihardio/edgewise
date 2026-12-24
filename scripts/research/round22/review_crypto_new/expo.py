"""Strict chain: held as sold, funding by coin, exposures, fresh coins, the three-fact form."""
from exact import *
t0 = idx >= "2024-01-01"; U = uni(); Fz = pool118(); W = np.load(D / "W_strict.npy").astype(float); r = sim(W, drift=True); y0 = lambda s: s[:"2026-12-22"]
pick = {2024: None}; Rr = {}
for nm, x in Fz.items(): w = smooth(daily(x, U)); Rr["+" + nm] = sim(w, drift=True, a="2023-11-01"); Rr["-" + nm] = sim(-w, drift=True, a="2023-11-01")
pick = choose(pd.DataFrame(Rr)); fc = (-W * f)[t0]; i = np.argsort(-fc.sum(0))[:8]; print("funding received, points by coin", [(str(cols[j]), round(100 * fc[:, j].sum(), 1)) for j in i], "all", (100 * fc.sum()).round(1)); print("by year", pd.Series(fc.sum(1), idx[t0]).groupby(idx[t0].year).sum().mul(100).round(1).to_dict())
def held(w1, n=14, stop=None, cost=1.):
    """14 accounts of 1/14; each sells what it bought 14 days before, coin counts fixed between. w1 = one-day books, gross as given."""
    a = np.searchsorted(idx, pd.Timestamp("2024-01-01")); eq = 1.; Q = np.zeros((n, N)); e0 = np.zeros((n, N)); out = []; ff = pd.DataFrame(np.where(alive, c, np.nan)).ffill().values
    for t in range(a, T - 1):
        px = np.where(np.isfinite(o[t]), o[t], ff[t - 1]); j = (t - a) % n; tg = np.where(np.isfinite(o[t]), w1[t], 0) * eq / n; new = np.nan_to_num(tg / px); tc = (np.abs(new - Q[j]) * np.nan_to_num(px) * side * cost).sum(); Q[j] = new; e0[j] = px
        p1 = px * (1 + ret[t]); d = p1 - px - f[t] * px; pnl = 0.
        if stop:
            hit = (Q < 0) & (h[t][None] >= e0 * (1 + stop)); ex = np.maximum(e0 * (1 + stop), px) * 1.005; pnl = np.nansum(np.where(hit, Q * (ex - px), 0)) - np.nansum(np.where(hit, np.abs(Q) * ex * side * cost, 0)); Q = np.where(hit, 0, Q)
        pnl += np.nansum(Q.sum(0) * d) - tc; out.append(pnl / eq); eq += pnl
    return pd.Series(out, idx[a:T - 1])
w1 = np.zeros((T, N))
for y, p in pick.items():
    for b in p: w1[idx.year == y] += ((1 if b[0] == "+" else -1) * daily(Fz[b[1:]], U))[idx.year == y] / 10
print("held as sold       ", st(held(w1))); print("  short stop +50%  ", st(held(w1, stop=.5))); print("  2x cost          ", st(held(w1, cost=2.)))
U2 = uni(101, 200); W2 = weights(Fz, U2, pick); print("ranks 101-200      ", st(sim(W2, drift=True)), "| 2x", st(sim(W2, 2, drift=True)))
# plain factors on the same coins
lc = np.log(np.where(alive, c, np.nan)); F = {"mom14": lag(lc - lag(lc, 14)), "mom30": lag(lc - lag(lc, 30)), "mom3": lag(lc - lag(lc, 3)), "lowfund7": -lag(roll(f, 7)), "calm30": -lag(roll(lc - lag(lc), 30, "std")), "size": lag(np.log(np.where(OI > 0, OI, np.nan)))}
K = {k: sim(smooth(daily(v, U)), 0, a="2024-01-01") for k, v in F.items()}; ew = np.where(U, 1., 0); K["market"] = sim(ew / ew.sum(1, keepdims=True), 0); K["btc"] = pd.Series((ret - f)[t0][:, list(cols).index("BTCUSDT")], idx[t0]); K = pd.DataFrame(K); print("factor sharpes, before costs", (K.mean() / K.std() * 365 ** .5).round(2).to_dict()); print("corr with book", K.corrwith(r).round(2).to_dict())
wk = lambda s: (1 + s).resample("W").prod() - 1
def alpha(y, X, nm):
    j = pd.concat([wk(y).rename("y"), X.apply(wk)], axis=1).dropna(); A = np.column_stack([np.ones(len(j)), j.iloc[:, 1:]]); b, *_ = np.linalg.lstsq(A, j.y, rcond=None); e = j.y - A @ b; s2 = e @ e / (len(j) - A.shape[1]); se = np.sqrt(np.diag(s2 * np.linalg.inv(A.T @ A))); print(nm, f"alpha {b[0] * 52 * 100:.1f}% a year t {b[0] / se[0]:.2f} resid sharpe {b[0] / e.std() * 52 ** .5:.2f}", dict(zip(j.columns[1:], b[1:].round(2))))
alpha(r, K, "over plain factors:")
B = {"flow_v2": "round19/flowbook/returns_flow_v2.csv"}
import glob
for p in glob.glob(str(ROOT / "scripts/research/round19/flowbook/returns_*.csv")) + glob.glob(str(ROOT / "scripts/research/round2[01]/*/returns_*lean*.csv")) + glob.glob(str(ROOT / "scripts/research/round2[01]/*/returns_*miner*.csv")) + glob.glob(str(ROOT / "scripts/research/round19/ml_crypto/returns_*.csv")): print(p.split("research/")[1])
rng = np.random.default_rng(7); v = y0(r).values; bl = 14; n = len(v); bs = [np.prod(1 + np.concatenate([v[s:s + bl] for s in rng.integers(0, n - bl, n // bl)])) ** (365.25 / n) - 1 for _ in range(3000)]; print("14-day block bootstrap, % a year 5/50/95", (100 * np.percentile(bs, [5, 50, 95])).round(1), "share below 0", np.mean(np.array(bs) < 0).round(3))
