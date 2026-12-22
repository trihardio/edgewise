"""Cascade rebound with real per-coin fills and funding: grid, rolling yearly pick, costs, random-hour luck check."""
import itertools, pathlib, sys, numpy as np, pandas as pd
H = pathlib.Path(__file__).parent; R = pd.read_parquet(H / "data/basket_1h.parquet").fillna(0); R["1-100"] = R["1-40"] * .4 + R["41-100"] * .6; t = R.index; n = len(t); z = np.load(H / "data/casc_paths.npz"); ev = z["ev"]; where = {i: a for a, i in enumerate(ev)}
P = {"1-40": z["p1-40"], "41-100": z["p41-100"]}; N = {k: z["n" + k][:, 0] for k in P}; N["1-100"] = N["1-40"] + N["41-100"]; P["1-100"] = (P["1-40"] * z["n1-40"] + P["41-100"] * z["n41-100"]) / (z["n1-40"] + z["n41-100"])
DR = {}
def drop(k, look):
    if (k, look) not in DR: e = (1 + R[k]).cumprod(); DR[k, look] = (e / e.shift(look) - 1).values
    return DR[k, look]
def sim(sig, buy, look, th, hold, cost=.003):
    hit = np.where(drop(sig, look) <= th)[0]; s = np.zeros(n); T = []; free = 0
    for i in hit:
        if i < free or i not in where or N[buy][where[i]] < 10: continue
        p = P[buy][where[i], :hold + 1]; v = p * 1.0; v[0] = 1; inc = np.diff(v); eq = 1 + np.cumsum(inc) - cost / 2; r = np.diff(np.concatenate([[1], eq])); r = r / np.concatenate([[1], eq[:-1]]); s[i + 1:i + 1 + hold] = r; s[i + hold] -= cost / 2; T.append((t[i], v[-1] - 1 - cost)); free = i + hold
    return pd.Series(s, index=t), T
def st(s): d = (1 + s).resample("D").prod() - 1; e = (1 + d).cumprod(); y = len(d) / 365; return dict(cagr=round(float(e.iloc[-1] ** (1 / y) - 1) * 100, 1), sh=round(float(d.mean() / (d.std() + 1e-12)) * 365 ** .5, 2), dd=round(float((1 - e / e.cummax()).max()) * 100, 1), y={int(a): round(float(b), 1) for a, b in ((1 + d).groupby(d.index.year).prod().sub(1) * 100).items()})
grid = list(itertools.product(("1-40", "1-100"), ("1-40", "41-100", "1-100"), ((1, -.05), (1, -.07), (4, -.07), (4, -.09), (4, -.12), (12, -.1), (12, -.14), (24, -.13), (24, -.18)), (12, 24, 48, 96)))
def chain(S, first=2022): 
    out, log = [], {}
    for y in range(first, 2027): b = max(S, key=lambda k: S[k][t.year < y].mean() / (S[k][t.year < y].std() + 1e-9)); out.append(S[b][t.year == y]); log[y] = b
    return pd.concat(out), log
if __name__ == "__main__":
    rows, S = [], {}
    for a, b, (lk, th), h in grid: s, T = sim(a, b, lk, th, h); S[a, b, lk, th, h] = s.astype("float32"); q = st(s); r = np.array([x[1] for x in T]); rows.append((a, b, lk, th, h, len(T), round(r.mean() * 100, 1), round((r > 0).mean() * 100), q["cagr"], q["sh"], q["dd"], *[q["y"][y] for y in range(2020, 2027)]))
    d = pd.DataFrame(rows, columns="sig buy look th hold n avg win cagr sh dd 2020 2021 2022 2023 2024 2025 2026".split()); d.to_csv(H / "out/cascade_grid.csv", index=False); print(len(d), "positive", (d.cagr > 0).sum(), "median cagr", d.cagr.median(), "sharpe", d.sh.median())
    for g in (["look", "th"], ["hold"], ["buy"]): print(d.groupby(g)[["n", "avg", "win", "cagr", "sh", "dd", "2022", "2023", "2024", "2025", "2026"]].median().round(2).to_csv(sep=" "))
    c, log = chain(S); print(log); print("CHAIN", st(c)); 
    for x in (.006, .01, .02): print("cost", x, st(chain({k: sim(*k[:2], *k[2:], cost=x)[0] for k in S})[0]))
