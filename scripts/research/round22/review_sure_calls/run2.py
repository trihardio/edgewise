from rebuild import *
import sys
x = pd.read_pickle(D / "x.pkl"); END = "2026-12-21"; keys = list(itertools.product(signals(x), HS, CAPS))


def many(x, SG, H, C, cost=.001, borrow=.08, size=.5, caplag=0):
    """book() for many versions at once. SG: days x versions of bools."""
    r = x.r.fillna(0).values; rf = x.rf.values; P = np.cumprod(1 + r); n, V = SG.shape; bor = (np.full(n, borrow) if np.isscalar(borrow) else borrow) / 252
    raw = np.zeros((n, V)); S = np.ones(V); tot = np.zeros(V); E = np.ones(V); out = np.zeros((n, V)); w = np.zeros((n, V)); cut = np.zeros(V); I = np.arange(V)
    for t in range(1, n):
        E0 = E.copy(); E = E * (1 + rf[t]) - tot * (P[t] - P[t - 1]) - tot * P[t - 1] * bor[t]; tr = np.zeros(V)
        if caplag:
            q = np.minimum(cut, tot); f = np.divide(q, tot, out=np.zeros(V), where=tot > 0); S *= 1 - f; tot = tot - q; tr += q * P[t]; S = np.where(S <= 0, 1e-300, S)
        k = t - H; q = np.where(k > 0, raw[np.maximum(k, 0), I], 0) * S; tot = np.maximum(tot - q, 0); tr += q * P[t]
        q = np.where(SG[t - 1], size * E / H / P[t], 0); raw[t] = q / S; tot = tot + q; tr += q * P[t]
        over = tot * P[t] > C * E; q = np.where(over, tot - C * E / P[t], 0)
        if caplag: cut = q
        else: f = np.divide(q, tot, out=np.zeros(V), where=tot > 0); S = S * (1 - f); tot = tot - q; tr += q * P[t]
        E = E - tr * cost; dead = E <= 0; E = np.where(dead, 1e-9, E); out[t] = E / E0 - 1; w[t] = tot * P[t] / E
    return out, w


def full(x, sg=None, **k):
    sg = sg or signals(x); SG = np.array([sg[s].fillna(False).values for s, h, c in keys]).T; H = np.array([h for _, h, _ in keys]); C = np.array([c for *_, c in keys])
    R, W = many(x, SG, H, C, **k); r, p = chain(x, R); return r[:END], p, R, W


def show(n, r): print(f"{n:<34}", stats(r, x), "2012+", {k: v for k, v in stats(r['2012':], x).items() if k in ('cagr', 'sh')}, flush=True)


def switch_cost(r, p, W, cost=.001):
    r = r.copy(); y = x.index.year
    for Y in range(2009, 2027):
        i = np.flatnonzero(y == Y)[0]
        if p[Y] != p.get(Y - 1): r.iloc[r.index.get_loc(x.index[i])] -= cost * abs(W[i - 1, p[Y]] - (W[i - 1, p[Y - 1]] if Y > 2009 else 0))
    return r


if __name__ == "__main__":
    base, p, R, W = full(x); G = np.load(D / "grid.npz"); print("loop vs vector max gap", np.abs(G["R"] - R).max()); show("base", base)
    yy = x.index.year; w = pd.Series(np.concatenate([W[yy == Y, p[Y]] for Y in range(2009, 2027)]), x.index[yy >= 2009]); print("mean weight by year", (100 * w.groupby(w.index.year).mean()).round(1).to_dict(), "max", round(100 * w.max(), 1))
    show("switch cost", switch_cost(base, p, W))
    lag, pl, _, WL = full(x, caplag=1); show("cap filled next close", lag); print(years(lag)); print({Y: keys[k] for Y, k in pl.items()})
    show("2x costs and borrow", full(x, cost=.002, borrow=.16)[0])
    for b in (.04, .12, .16, .25): show(f"borrow {b}", full(x, borrow=b)[0])
    st = np.where(x.vix.shift(1).rolling(63).max() > 25, .30, .08); show("borrow 30% for 63d after VIX>25", full(x, borrow=st)[0])
    x2 = load(2.0); y0 = x; r2, p2, *_ = full(x2); show("2x fund before Oct 2011", r2); print(years(r2), "\n", {Y: keys[k] for Y, k in p2.items()})
    sg = signals(x); show("signals one day later", full(x, {k: v.shift(1).fillna(False).astype(bool) for k, v in sg.items()})[0])
    for z in ("vixh",): show("OFF from intraday high", full(x, {**sg, "OFF": (x.vix < .8 * x.vixh.rolling(20).max()) & (x.vix > 18)})[0])
    alw = {k: pd.Series(True, x.index) for k in sg}; show("always short, same grid", full(x, alw)[0])
    e = x.rf.values + 0; mw = w.mean()
    con = x.rf - mw * (x.r.fillna(0) + .08 / 252) - .001 * mw * (x.r.fillna(0).abs()); show(f"constant short {100*mw:.1f}%", con["2009":END])
    mk = x.spy - x.rf; ex = base - x.rf.reindex(base.index)
    for a, b in (("2009", END), ("2012", END), ("2009", "2011"), ("2012", "2019"), ("2020", END)):
        q = pd.concat([ex, mk], axis=1).dropna()[a:b].values; X = np.c_[np.ones(len(q)), q[:, 1]]; c, *_ = np.linalg.lstsq(X, q[:, 0], rcond=None); u = q[:, 0] - X @ c
        L = 21; M = X * u[:, None]; Sg = M.T @ M + sum((1 - l / (L + 1)) * (M[l:].T @ M[:-l] + M[:-l].T @ M[l:]) for l in range(1, L + 1)); iX = np.linalg.inv(X.T @ X); se = np.sqrt(np.diag(iX @ Sg @ iX))
        print(a, b, f"beta {c[1]:.3f} alpha {c[0]*25200:.2f}% t {c[0]/se[0]:.2f} corr {np.corrcoef(q.T)[0,1]:.2f} sharpe {sharpe(q[:,0]):.2f} spy {sharpe(q[:,1]):.2f} excess/y {q[:,0].mean()*25200:.2f}")
    ym = (100 * ((1 + ex).groupby(ex.index.year).prod() - 1)).round(2); print("over bills by year", ym.to_dict()); print("without best year", round(ym.drop(ym.idxmax()).mean(), 2), "mean", round(ym.mean(), 2))
    pd.DataFrame(dict(base=base, lag=lag, w=w[:END])).to_csv(D / "run2.csv")
