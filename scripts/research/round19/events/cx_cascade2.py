"""Cascade rebound: all versions as daily return streams at 1x (cash between events), the rolling yearly pick, and luck checks."""
import itertools, pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).parent; R = pd.read_parquet(H / "data/basket_1h.parquet").fillna(0); R["1-100"] = R["1-40"] * .4 + R["41-100"] * .6; t = R.index; yr = t.year.values
def pos(r, look, th, hold, wait):
    e = np.cumprod(1 + r); lr = np.concatenate([np.zeros(look), e[look:] / e[:-look] - 1]); p = np.zeros(len(r)); i, n = look, len(r); E = []
    while i < n - 1:
        if lr[i] <= th and (wait == 0 or r[i] > 0):                         # wait=1: the drop is on the clock and this hour closed green
            p[i + 1:i + 1 + hold] = 1; E.append(i); i += hold
        else: i += 1
    return p, E
def ser(r, p, cost): d = np.abs(np.diff(np.concatenate([[0], p]))); return pd.Series(p * r - d * cost / 2, index=t)
def st(s): d = (1 + s).resample("D").prod() - 1; e = (1 + d).cumprod(); y = len(d) / 365; return dict(cagr=round((e.iloc[-1] ** (1 / y) - 1) * 100, 1), sh=round(d.mean() / d.std() * 365 ** .5, 2), dd=round((1 - e / e.cummax()).max() * 100, 1), y=((1 + d).groupby(d.index.year).prod().sub(1) * 100).round(1).to_dict())
grid = list(itertools.product(("1-40", "41-100", "1-100"), ((1, -.05), (1, -.07), (4, -.07), (4, -.09), (4, -.12), (12, -.1), (12, -.14), (24, -.13), (24, -.18)), (12, 24, 48, 96), (0, 1)))
if __name__ == "__main__":
    S, rows = {}, []
    for k, (lk, th), h, w in grid:
        p, E = pos(R[k].values, lk, th, h, w); s = ser(R[k].values, p, .004); S[(k, lk, th, h, w)] = s; z = st(s); rows.append((k, lk, th, h, w, len(E), round(p.mean() * 100, 1), z["cagr"], z["sh"], z["dd"], *[z["y"].get(y) for y in range(2020, 2027)]))
    d = pd.DataFrame(rows, columns="tier look th hold wait n expo cagr sh dd 2020 2021 2022 2023 2024 2025 2026".split()); d.to_csv(H / "out/cascade_grid.csv", index=False); print(len(d), "positive", (d.cagr > 0).sum(), "median cagr", d.cagr.median()); print(d.groupby(["tier"])[["n", "cagr", "sh", "dd"]].median().round(2).to_csv(sep=" ")); print(d.groupby(["look", "th"])[["n", "cagr", "sh", "dd", "2022", "2024", "2025", "2026"]].median().round(2).to_csv(sep=" ")); print(d.groupby(["hold", "wait"])[["cagr", "sh", "dd"]].median().round(2).to_csv(sep=" ")); print(d.sort_values("sh").tail(6).to_csv(index=False, sep=" "))
    ch = []
    for y in range(2022, 2027):
        b = max(S, key=lambda k: S[k][yr < y].mean() / (S[k][yr < y].std() + 1e-9)); ch.append(S[b][yr == y]); print(y, b)
    c = pd.concat(ch); print("CHAIN", st(c)); print("basket held", st(R["1-100"][yr >= 2022])); c.to_frame("ret").to_parquet(H / "data/cascade_chain.parquet")
