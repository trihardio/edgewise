"""Do a coin's own fees, DEX volume, stablecoins or TVL pick winners? Long top third, short bottom third, 7-day overlapping hold, full costs."""
import sys, pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).parent; sys.path.insert(0, str(H.parent / "flowbook"))
from lib import Panel, fifths, hold
P = Panel(); L = {k: pd.read_parquet(H / f"data/ll_{k}.parquet").reindex(columns=P.cols).astype(float).shift(2) for k in ("fees", "rev", "dex", "stable", "tvl")}
u = P.uni(300, 2e6, 60); lc = np.log(P.c.shift(1)); S = {}
gr = lambda x, a, b: np.log1p(x.rolling(a, min_periods=int(a * .7)).mean()) - np.log1p(x.rolling(b, min_periods=int(b * .7)).mean())
for k in ("fees", "rev", "dex"):
    x = L[k].where(L[k].rolling(30, min_periods=20).mean() > 300)
    for a, b in ((7, 30), (30, 90), (30, 180)):
        S[f"{k}_g{a}_{b}"] = gr(x, a, b); S[f"{k}_val{a}_{b}"] = gr(x, a, b) - (lc.rolling(a).mean() - lc.rolling(b, min_periods=30).mean())
px = P.c.shift(2)
for n in (7, 30, 90):
    S[f"stable_g{n}"] = np.log(L["stable"].where(L["stable"] > 1e6)).diff(n); S[f"tvlq_g{n}"] = np.log((L["tvl"] / px).where(L["tvl"] > 1e6)).diff(n)
def book(T):
    d = T - (T.shift(1) * (1 + P.ret.fillna(0))).fillna(0)
    return (T * P.net).sum(axis=1) - d.abs().mul(P.side, axis=1).sum(axis=1)
if __name__ == "__main__":
    sh = lambda r: r.mean() / r.std() * 365 ** .5
    for k, s in S.items():
        s = s.where(u).replace([np.inf, -np.inf], np.nan); r = book(hold(fifths(P, s, .3), 7)); r = r[r.index >= "2021-01-01"]; g = r.groupby(r.index.year)
        print(f"{k:16s} n{s.notna().sum(axis=1)['2024':].mean():4.0f} sh {sh(r):5.2f} ann {r.mean() * 365:6.1%} |", " ".join(f"{sh(x):5.2f}" for _, x in g))
