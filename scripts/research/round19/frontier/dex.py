"""Buy fresh DEX coins at age m, sell at m2: every coin that showed up, no survivor filter. Cost 1% pool fee a side, price impact of a $300 trade in that pool, $0.30 network fee."""
import json, numpy as np, pandas as pd, sys
r = [json.loads(l) for l in open("data/dex_live.jsonl")]; d = pd.DataFrame(r); d["px"] = pd.to_numeric(d.px, errors="coerce"); d["liq"] = pd.to_numeric(d.liq, errors="coerce")
P = d.pivot_table(index=["net", "a", "src"], columns="m", values="px", aggfunc="last"); L = d.pivot_table(index=["net", "a", "src"], columns="m", values="liq", aggfunc="last"); V = d.pivot_table(index=["net", "a", "src"], columns="m", values="v1", aggfunc="last"); S = d.groupby(["net", "a", "src"]).t0.first()
T = d.groupby(["net", "a", "src"]).t.max()
def test(i, j, minliq=5e3, maxliq=1e12, minv=2e3, usd=300, q=None):
    x = P[[i, j]].copy(); last = d[d.m == j].t.max(); live = S + j * 60 < d.t.max() - 120; x = x[live & P[i].notna() & (L[i] >= minliq) & (L[i] < maxliq) & (V[i] >= minv)]
    if q is not None: x = x[q.reindex(x.index).fillna(False)]
    li, lj = L.loc[x.index, i], L.loc[x.index, j]; g = (x[j] / x[i]).where(x[j].notna(), 0.)          # no price any more: count it as lost
    g = g.where(lj.fillna(0) > 500, 0.); out = usd * (1 - .01) / (1 + usd / (li / 2)) * g; out = out * (1 - .01) / (1 + out / (lj.fillna(1).clip(lower=1) / 2)); r = (out - .6) / usd - 1
    return r, g
if __name__ == "__main__":
    print(d.groupby("src").a.nunique().to_dict(), "read ages", d.groupby("m").a.nunique().to_dict())
    for src in ("new", "profiles", "boosts"):
        for i, j in ((5, 30), (10, 60), (30, 60), (30, 120), (60, 120), (60, 180)):
            if j not in P: continue
            r, g = test(i, j); s = r.index.get_level_values("src") == src; r, g = r[s], g[s]
            if len(r) > 15: print(f"{src:9s} {i}->{j}m n{len(r):4d} mean {r.mean():7.1%} median {r.median():7.1%} before costs {g.mean() - 1:7.1%} won {(r > 0).mean():.0%} doubled {(g > 2).mean():.0%} best {r.max():.1f}x without best 3 {np.sort(r)[:-3].mean():.1%}")
