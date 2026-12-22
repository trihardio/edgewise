"""Every trading day of the month, and 200 random books with the same turnover."""
from lib import *
m = prep(panel()); T = clean(m, tables()); F = filed(); idx = m["C"].index; o = {}; W = dict(design=W1, sealed=W2); E = {}
for nth in range(1, 21):
    dd = days(idx, nth); pr = profits(m, T, nth=nth, pit=F if nth < 10 else None)
    for n, u in dict(F2=("sue", "ep", "hi"), HI=("hi",)).items():
        S = score(m, *pr, use=u, dd=dd).where(score(m, *pr, dd=dd).notna())
        for w, (a, b) in W.items(): e, _ = book(m, S, a, b); E[n, w, nth] = e; o[f"{n}_{w}_{nth}"] = st(e)
g = lambda n, w, k: [float(o[f"{n}_{w}_{i}"][k]) for i in range(1, 21)]
for w in W:
    for n in ("F2", "HI"): o[f"summary_{n}_{w}"] = {k: dict(min=min(g(n, w, k)), median=float(np.median(g(n, w, k))), max=max(g(n, w, k))) for k in ("cagr", "sharpe", "dd")}; print(n, w, o[f"summary_{n}_{w}"], g(n, w, "cagr"))
rng = np.random.default_rng(1); A = {n: pd.concat([pd.concat([E[n, w, k].pct_change().dropna() for k in range(1, 21)], axis=1).mean(axis=1) for w in W]) for n in ("F2", "HI")}
def boot(d):
    x = d.to_numpy(); L = len(x) // 21 + 1; r = np.array([np.concatenate([x[i:i + 21] for i in rng.integers(0, len(x) - 21, L)])[:len(x)].mean() * 24500 for _ in range(2000)]); return [round(float(v), 1) for v in (x.mean() * 24500, *np.quantile(r, [.025, .975]))] + [round(float((r <= 0).mean()), 3)]
d = A["F2"] - A["HI"]; o["20_day_average_F2_minus_HI"] = dict(all=boot(d), design=boot(d[:"2024-12-31"]), sealed=boot(d["2025-01-01":])); print(o["20_day_average_F2_minus_HI"])
for w, (a, b) in W.items(): x = A["F2"][a:b]; o[f"20_tranches_{w}"] = st((1 + x).cumprod()) | dict(years=years((1 + x).cumprod())); print("tranches", w, {k: str(v) for k, v in o[f"20_tranches_{w}"].items()})
S = score(m, *profits(m, T)); ok = S.notna().to_numpy(); r = []
for i in range(200):
    g = np.random.default_rng(i); v = g.normal(size=S.shape[1]); Z = np.full(S.shape, np.nan)
    for k in range(len(S)): v = .93 * v + (1 - .93 ** 2) ** .5 * g.normal(size=len(v)); Z[k] = np.where(ok[k], v, np.nan)
    Z = pd.DataFrame(Z, S.index, S.columns)
    for w, (a, b) in W.items(): e, _ = book(m, Z, a, b); r.append(dict(w=w, turn=e.attrs["turn"]) | {k: float(v) for k, v in st(e).items()})
r = pd.DataFrame(r); r.to_csv(HERE / "out/random.csv", index=False); o["random"] = {w: {c: [round(float(x), 2) for x in q[c].quantile([.05, .5, .95, 1])] for c in ("cagr", "sharpe", "turn")} for w, q in r.groupby("w")}; print(o["random"]); save("days_random", o)
