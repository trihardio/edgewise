"""small_coin_carry: my rolling chain (72 settings, no ridge) under honest and harsher assumptions."""
import itertools
import sys

sys.path.insert(0, "scripts/research/round20/review_carry")
import numpy as np
import pandas as pd

import cc

O = "scripts/research/round20/review_carry/data/"
tb = pd.Series(cc.TB, cc.IDX)
GRID = list(itertools.product((10, 20), (10, 20, 40), (0., .5), (False, True)))


def grid(Ns=(7, 14, 30), pre=None, **k):
    pk = {a: k.pop(a) for a in ("mult", "lag", "sv", "pv", "gap", "qp", "qs") if a in k}
    out = {}
    for N in Ns:
        p = cc.prep(N, **pk)
        for g in GRID:
            out[(N, *g)] = cc.run(p, *g, **k)
    return pd.DataFrame(out)


def chain(G):
    t = tb.reindex(G.index)
    r, pick = [], {}
    for y in range(2021, 2027):
        m = G.index.year < y
        k = G[m].sub(t[m], axis=0).mean().idxmax()
        pick[y] = k
        r.append(G.loc[G.index.year == y, k])
    return pd.concat(r), pick


def line(n, r):
    s, y = cc.stats(r)
    a, b = cc.stats(r["2022":], 0)[0], cc.stats(r["2025":], 0)[0]
    dec = ((1 + r["2026-12":]).prod() - 1) * 100
    print(f"{n:34s} cagr {float(s['cagr']):6.2f} sr {float(s['sr']):5.2f} dd {float(s['dd']):5.2f} xs {float(s['xs']):6.2f} |", [float(v) for v in y.values()],
          f"| ex21 {float(a['cagr']):.1f} xs {float(a['xs']):.1f} | 25-26 {float(b['cagr']):.1f} sr {float(b['sr']):.2f} | Dec {dec:.2f}", flush=True)


if __name__ == "__main__":
    print("pairs capital allowed over the account (as the lab), then capped at 100%")
    for n, k in {"as lab: over 100% allowed, prev": dict(dead="prev"), "capped, delisting known (prev)": dict(feas=True, dead="prev"), "capped, last close (close)": dict(feas=True),
                 "capped, prev, leg end costs 10%": dict(feas=True, dead="prev", halt=.10)}.items():
        G = grid(**k)
        r, p = chain(G)
        line(n, r)
        if n.startswith("capped, delisting"):
            G.to_pickle(O + "grid_feas.pkl")
            r.to_pickle(O + "chain_feas.pkl")
            print("   picks", {y: tuple(float(v) for v in k) for y, k in p.items()})
            e = G["2021":].sub(tb.reindex(G["2021":].index), axis=0)
            q = pd.DataFrame({c: [float(cc.stats(G["2021":][c], 0)[0][z]) for z in ("cagr", "dd", "sr")] + [((1 + G[c]["2026-12":]).prod() - 1) * 100, float(cc.stats(G[c]["2025":], 0)[0]["xs"])] for c in G}, index=["cagr", "dd", "sr", "Dec26", "xs2526"]).T
            print(q.quantile([0, .25, .5, .75, 1]).round(2).to_string())
    B = dict(feas=True, dead="prev")
    for n, k in {"2x costs": dict(mult=2), "one day late": dict(lag=1), "Binance spot only": dict(sv=("spot",)), "no Gate": dict(sv=("spot", "bs")), "spot volume over $2m": dict(qs=2e6),
                 "perp over $10m, spot over $1m": dict(qp=1e7, qs=1e6), "price gap under 1%": dict(gap=.01), "leave when perp 5% over spot": dict(gapstop=.05)}.items():
        line(n, chain(grid(**B, **k))[0])
