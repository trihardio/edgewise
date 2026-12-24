"""Real supply growth by coin (Coin Metrics value / price): short what is being printed, own what is not. 2020 to 2026: delays, controls, yearly choice from the past."""
from base import *
import itertools
P = Pan("2020-01-01"); x = pd.read_parquet(D / "cap.parquet"); pv = lambda c: x.pivot_table(index="t", columns="coin", values=c, aggfunc="last").astype(float)
C, X = pv("cap"), pv("px"); S = (C.where(C > 1e5) / X.where(X > 0)); S = S.asfreq("D"); ls = np.log(S)
if __name__ == "__main__":
    j = ls.diff().abs(); print("days with a jump over 5% / 50% / factor 5, by year", {int(k): (int((g > .05).sum().sum()), int((g > .4).sum().sum()), int((g > 1.6).sum().sum())) for k, g in j.groupby(j.index.year)}, "median 180-day growth % by year", {int(k): round(100 * float(np.nanmedian(np.expm1(g.to_numpy()))), 1) for k, g in (ls - ls.shift(180)).groupby(ls.index.year)})
k1000 = np.array([c.startswith(("1000", "1M")) for c in P.cols]); px = np.abs(np.log(P.fact(X.shift(1)) / np.vstack([np.full((2, P.o.shape[1]), np.nan), P.c[:-2]]))); bad = np.array([False if k1000[i] else (np.nanmean(px[:, i] > .1) > .1 if (~np.isnan(px[:, i])).any() else True) for i in range(len(P.cols))])
def grow(n, delay=2, cap=1.6):
    """Log growth of the supply over n days, a day's step cut at a factor 5 (a new token or a wrong row), known `delay` days later."""
    d = ls.diff(); d = d.where(d.abs() < cap); g = d.fillna(0).rolling(n).sum().where(ls.notna() & ls.shift(n).notna()); f = P.fact(g.shift(delay - 1)); f[:, bad] = np.nan; return f
def z(F, U): X_ = pd.DataFrame(np.where(U, F, np.nan)).rank(axis=1); return X_.sub(X_.mean(axis=1), axis=0).div(X_.std(axis=1), axis=0).to_numpy()
def resid(F, Cs, U):
    Y = z(F, U); Z = [np.nan_to_num(z(c, U)) for c in Cs]; out = np.full(Y.shape, np.nan)
    for t in range(len(Y)):
        m = ~np.isnan(Y[t])
        if m.sum() < 20: continue
        A = np.column_stack([np.ones(m.sum())] + [q[t, m] for q in Z]); b, *_ = np.linalg.lstsq(A, Y[t, m], rcond=None); out[t, m] = Y[t, m] - A @ b
    return out
if __name__ == "__main__":
    U = {"100": P.uni(100), "50": P.uni(50), "200": P.uni(200), "100nm": P.uni(100, memes=False)}; a = "2020-07-01"; F = {n: -grow(n) for n in (60, 90, 120, 180, 240, 365)}; u = U["100"]
    for n in F: line(P, sleeves(F[n], u, 14), f"slow supply {n}d", a)
    for dl in (15, 30, 60): line(P, sleeves(-grow(180, dl), u, 14), f"180d known {dl} days late", a)
    line(P, sleeves(-np.where(np.isnan(F[180]), np.nan, (F[180] < -.02) + 1e-6 * np.nan_to_num(-F[180])), u, 14), "180d any growth over 2%", a); line(P, sleeves(np.where(np.isnan(F[180]), 0., 1.) + 1e-6 * np.random.default_rng(0).random(u.shape), u, 14), "trap: has a 180d value", a)
    lc = pd.DataFrame(np.log(P.c)); mom = {n: (lc.shift(1) - lc.shift(1 + n)).to_numpy() for n in (7, 30, 90, 180)}; vol = lc.diff().rolling(30).std().shift(1).to_numpy(); fund = pd.DataFrame(P.fp).rolling(14).mean().shift(1).to_numpy(); lv = np.log(np.where(P.med1 > 0, P.med1, np.nan)); cap = P.fact(np.log(C.where(C > 0)).shift(1)); age = np.log(np.maximum(P.age1, 1.))
    has = u & ~np.isnan(F[180])
    for nm, q in (("old coins (same coins)", age), ("calm (same coins)", -vol), ("big (same coins)", cap), ("low funding (same)", -fund), ("180d losers (same)", -mom[180])): line(P, sleeves(q, has, 14), nm, a)
    line(P, sleeves(resid(F[180], [age, vol, cap, lv, fund, mom[7], mom[30], mom[90], mom[180]], u), u, 14), "180d less age, size, vol, funding, mom", a)
    for sg, nm in ((1, "long side only, less all coins"), (-1, "short side only, less all coins")):
        W = sleeves(F[180], u, 14); w = np.where(W * sg > 0, W, 0); w = w / np.maximum(np.abs(w).sum(1, keepdims=True), 1e-9) * sg; e = np.where(has, 1., 0); e = e / np.maximum(e.sum(1, keepdims=True), 1); line(P, (w - e) * sg / 2 * (np.abs(w).sum(1, keepdims=True) > .5), nm, a)
    R, R2 = {}, {}; m = P.idx >= a; ix = P.idx[m]; tot = 0
    for n, (un, uu), how, H in itertools.product(F, U.items(), ("fifth", "third", "rank"), (7, 14, 28)): W = sleeves(F[n], uu, H, how); n1, g, _ = book(P, W); k = f"{n}|{un}|{how}|{H}"; R[k] = n1[m]; R2[k] = (2 * n1 - g)[m]; tot = tot + W
    R, R2 = pd.DataFrame(R, ix), pd.DataFrame(R2, ix); R.astype("float32").to_parquet(D / "grid_supply.parquet"); s = R.apply(lambda c: st(c)["sh"]); print("versions", len(s), "positive", round((s > 0).mean(), 2), "median Sharpe", round(s.median(), 2)); log([["supply_growth", k, round(st(R[k])["cagr"], 1), round(v, 2), "", "", ""] for k, v in s.items()])
    line(P, tot / len(s), "average of all, netted", a); line(P, tot / len(s), "  2x costs", a, 2.0); n1, *_ = book(P, tot / len(s)); pd.Series(n1[m], ix, name="ret").rename_axis("date").to_csv(D / "tmp_supply_avg.csv")
    for top in (1, 10, 30):
        c, c2 = [], []
        for y in range(2021, 2027): p = R[ix.year < y].apply(lambda v: st(v)["sh"]).nlargest(top).index; c.append(R[ix.year == y][p].mean(axis=1)); c2.append(R2[ix.year == y][p].mean(axis=1))
        for r, nm in ((pd.concat(c), f"yearly choice, best {top}"), (pd.concat(c2), "  2x costs")): q = st(r); print(f"{nm:28s} {q['cagr']:.1f}% Sh {q['sh']:.2f} dd {q['dd']:.0f}", {int(k): round(100 * float((1 + g).prod() - 1), 1) for k, g in r.groupby(r.index.year)})
