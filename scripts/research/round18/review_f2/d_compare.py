"""Simple alternatives on the same dates and universe, 20 trading days of the month, 200 random books, regression of next-month returns, bootstrap."""
from lib import *
m = prep(panel()); T = clean(m, tables()); F = filed(); idx = m["C"].index; o = {}; rng = np.random.default_rng(0)
W = dict(design=W1, sealed=W2); base = profits(m, T); fix = profits(m, T, ep="ttm_l", su="ttm_l"); V = dict(F2=("sue", "ep", "hi"), HI=("hi",), PROFIT=("sue", "ep"), SUE=("sue",), EP=("ep",))
def boot(d, n=2000):
    """yearly mean of a daily series, 21-session blocks"""
    x = d.to_numpy(); L = len(x) // 21 + 1; r = [np.concatenate([x[i:i + 21] for i in rng.integers(0, len(x) - 21, L)])[:len(x)].mean() * 24500 for _ in range(n)]; return dict(mean=round(x.mean() * 24500, 1), lo=round(np.quantile(r, .025), 1), hi=round(np.quantile(r, .975), 1), p_le_0=round(float(np.mean(np.array(r) <= 0)), 3))
R = {}
for n, u in V.items():
    for tag, pr in (("", base), ("_fixed", fix)):
        if n == "HI" and tag: continue
        S = score(m, *pr, use=u); both = score(m, *pr)
        for w, (a, b) in W.items(): e, t = book(m, S.where(both.notna()), a, b); o[f"{n}{tag}_{w}"] = st(e) | dict(years=years(e), turn=round(e.attrs["turn"], 1)); R[n + tag, w] = e.pct_change().dropna()
        print(n + tag, [tuple(map(float, list(o[f"{n}{tag}_{w}"].values())[:3])) for w in W], flush=True)
J = lambda n: pd.concat([R[n, "design"], R[n, "sealed"]])
for x, y in (("F2", "HI"), ("F2_fixed", "HI"), ("F2", "PROFIT"), ("F2_fixed", "PROFIT_fixed")): o[f"{x}_minus_{y}"] = {"all": boot(J(x) - J(y))} | {w: boot(R[x, w] - R[y, w]) for w in W}; print(x, y, {k: tuple(map(float, v.values())) for k, v in o[f"{x}_minus_{y}"].items()})
# equal weight of the ranked universe, monthly, buy and hold between decisions, turnover charged
S = score(m, *base); C = m["TR"].ffill().to_numpy(); D = list(S.index) + [len(idx) - 1]; q = []; old = pd.Series(dtype=float); tk = (tick(m["_C"]) / m["_C"])
for d, z in zip(D[:-1], D[1:]):
    j = np.where(S.loc[d].notna())[0]
    if len(j) < 45: continue
    w = pd.Series(1 / len(j), j); tv = w.sub(old, fill_value=0).abs(); c = sum(v * (.002 + np.nan_to_num(tk[d, k], nan=.01)) for k, v in tv.items()); p = C[d + 1:z + 2][:, j] / C[d + 1, j]; v = np.nanmean(p, axis=1); r = v[1:] / v[:-1] - 1
    if len(r): r[0] -= c
    q.append(pd.Series(r, idx[d + 2:d + 2 + len(r)])); old = pd.Series(p[-1] / np.nansum(p[-1]), j).fillna(0)
q = pd.concat(q); q = q[~q.index.duplicated()]
for w, (a, b) in W.items(): o[f"EQUAL_{w}"] = st((1 + q[a:b]).cumprod()) | dict(years=years((1 + q[a:b]).cumprod())); print("EQUAL", w, o[f"EQUAL_{w}"]["cagr"], o[f"EQUAL_{w}"]["sharpe"], o[f"EQUAL_{w}"]["dd"], o[f"EQUAL_{w}"]["years"])
# regression: next-month return on the three ranks, both fact sets
for tag, pr in (("", base), ("_fixed", fix)):
    for name, u in dict(all=("sue", "ep", "hi")).items():
        X = {k: score(m, *pr, use=(k,)) for k in u}; ok = score(m, *pr); B = []
        for d, z in zip(D[:-1], D[1:]):
            j = np.where(ok.loc[d].notna())[0]
            if len(j) < 45 or z - d < 10: continue
            y = C[min(z + 1, len(C) - 1), j] / C[d + 1, j] - 1; y = np.clip(y, *np.nanquantile(y, [.01, .99])); A = np.column_stack([np.ones(len(j))] + [X[k].loc[d].to_numpy()[j] for k in u]); g = np.isfinite(y); B.append([idx[d], *np.linalg.lstsq(A[g], y[g], rcond=None)[0][1:]])
        B = pd.DataFrame(B, columns=["d", *u]).set_index("d"); s = lambda b: {k: [round(100 * b[k].mean(), 2), round(b[k].mean() / b[k].std() * len(b) ** .5, 2)] for k in u}; o["monthly_slope_pct_and_t" + tag] = dict(all=s(B), design=s(B[:"2024-12"]), sealed=s(B["2025-01":]), months=len(B)); print("slopes" + tag, o["monthly_slope_pct_and_t" + tag])
save("compare", o)
