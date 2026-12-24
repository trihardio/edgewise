"""Coins: the ready lists compared over the five books, a yearly choice among them, and the fixed list against twins. Writes the return files."""
import pathlib, pickle, numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; BK = ("flow", "picker", "rotation", "lean", "ml")
L = {b: pd.concat([pd.read_parquet(ME / f"data/coin_{b}.parquet"), pd.read_parquet(ME / f"data/coin_{b}_2.parquet").drop(columns=["base", "base2", "bu2"])], axis=1) for b in BK}; L = {b: x.loc[:, ~x.columns.duplicated()] for b, x in L.items()}; Z = {b: pd.read_parquet(ME / f"data/coinf_{b}.parquet") for b in BK}
def st(r): e = (1 + r).cumprod(); return np.array((100 * (e.iloc[-1] ** (365 / len(r)) - 1), r.mean() / r.std() * 365 ** .5, 100 * (1 - e / np.maximum(e.cummax(), 1)).max()))
t = lambda d: d.mean() / d.std() * len(d) ** .5 if d.std() > 0 else 0
M = ["mission", "team30+borrow+unl30", "borrow+unlock", "borrow50+unlock3", "borrow200+unlock10", "borrow+unlock60", "b+u+watch"]; D = {k: pd.DataFrame({b: L[b][f"{k}|refill"] - L[b].base for b in BK})["2023":"2026-12-21"].fillna(0).mean(axis=1) for k in M}
for k, d in D.items(): print(f"{k:22s} mean of five books, t {t(d):+.1f}, by year", " ".join(f"{100 * v:+.1f}" for v in d.groupby(d.index.year).sum()))
P = {y: max(M, key=lambda k: t(D[k][:str(y - 1)])) for y in (2024, 2025, 2026)}; r = pd.concat([D[P[y]][str(y)] for y in P]); print("yearly choice", P, f"t {t(r):+.1f}", " ".join(f"{100 * v:+.1f}" for v in r.groupby(r.index.year).sum()))
real = np.mean([st(Z[b]["list|1"]["2023":]) - st(Z[b]["base|1"]["2023":]) for b in BK], 0); tw = np.array([np.mean([st(Z[b][f"list|r{k}"]["2023":]) - st(Z[b]["base|1"]["2023":]) for b in BK], 0) for k in range(100)])
print(f"list borrow+unlock: mean d_cagr {real[0]:+.2f} d_sharpe {real[1]:+.3f}; twins {tw[:, 0].mean():+.2f} (95% {np.percentile(tw[:, 0], 95):+.2f}); beats {100 * (tw[:, 0] < real[0]).mean():.0f}% / Sharpe {100 * (tw[:, 1] < real[1]).mean():.0f}%")
for b in BK:
    ch = pd.concat([L[b][f"{P[y]}|refill"][str(y)] for y in P]); a, c = st(L[b].base["2024":"2026-12-21"]), st(ch[:"2026-12-21"]); print(b, "chain 2024-26: base %.1f/%.2f/%.0f chosen list %.1f/%.2f/%.0f" % (*a, *c)); ch.rename("ret").rename_axis("date").round(8).to_csv(ME / f"data/chain_coin_{b}.csv")
