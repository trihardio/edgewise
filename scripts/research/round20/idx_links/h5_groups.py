"""Which links carry it? The same ridge on one family of link facts at a time, and with each family left out."""
import sys, pathlib
sys.dont_write_bytecode = True; ME = pathlib.Path(__file__).resolve().parent; D = ME / "data"; M = ME.parents[1] / "round19/ml_idx"; sys.path.insert(0, str(M))
import numpy as np, pandas as pd, model as m
from bk import sim, met, pct
p = m.px(); L = pd.concat([pd.read_parquet(M / "data/long.parquet", columns=["i", "j", "smooth"]), pd.read_parquet(D / "links_long.parquet")], axis=1); rows = (L.i >= int(np.searchsorted(p["idx"], pd.Timestamp("2006-02-01")))).to_numpy(); al = [c for c in L if c not in ("i", "j", "smooth")]; a = int(p["idx"].searchsorted(pd.Timestamp("2011-01-03"))); T, N = p["Cf"].shape; g = p["br"] > .4; mid = int(p["idx"].searchsorted(pd.Timestamp("2019-01-02")))
G = dict(peers=[c for c in al if c.startswith("peer")], gaps=[c for c in al if c.startswith("g_")], twin=["twin5", "twin20", "twin60"], tight=["tight", "tight120", "linkcorr", "hup"], industry=[c for c in al if c.startswith(("sub", "sec"))], world=["world1", "world3", "world5"], trends=["cx20", "cx60", "cx120"], delay=["delay"])
base = np.nanmean([pct(wd) for wd in []], 0) if 0 else None; import glob
def W(s): w = np.full((T, N), np.nan, "float32"); w[L.i.to_numpy(), L.j.to_numpy()] = s; return w
base = np.nanmean([pct(W(np.load(q))) for q in sorted(glob.glob(str(D / "pr_base_*.npy")))], 0); shp = [dict(N=10, keep=4, every=5), dict(N=5, keep=2.5, every=5), dict(N=15, keep=2.5, every=20), dict(N=10, keep=2.5, every=20)]
def go(nm, cols):
    S = 0; q = []
    for spec in ("x20", "x60"): s, y, _ = m.roll(p, L, cols, spec, "ridge", rows=rows); q.append(m.judge(p, L, s, y)); S = S + pct(W(s))
    S = S / 2; o = []
    for X in (S, base + .3 * S): R = [sim(p, X, a, T - 1, gate=g, **k) for k in shp]; o += [np.mean([met(r)[0] for r in R]), np.mean([met(r)[1] for r in R]), np.mean([met(r.iloc[mid - a:])[0] for r in R])]
    print(f"{nm:<18} n{len(cols):<3} IC20 {q[0]['ic']:.3f} IC60 {q[1]['ic']:.3f} top20 {q[0]['top']:+.2f} top60 {q[1]['top']:+.2f} yrs+ {sum(v > 0 for v in q[1]['yr_top'].values())}/{len(q[1]['yr_top'])} | alone {o[0]:.1f}%/y S{o[1]:.2f} (19-26 {o[2]:.1f}) | base+0.3 {o[3]:.1f}%/y S{o[4]:.2f} (19-26 {o[5]:.1f})", flush=True)
R = [sim(p, base, a, T - 1, gate=g, **k) for k in shp]; print("base", round(np.mean([met(r)[0] for r in R]), 1), round(np.mean([met(r)[1] for r in R]), 2), round(np.mean([met(r.iloc[mid - a:])[0] for r in R]), 1))
go("all", al)
for k, v in G.items(): go("only " + k, v)
for k, v in G.items(): go("without " + k, [c for c in al if c not in v])
go("others only", G["peers"] + G["twin"] + G["industry"] + G["world"] + G["trends"]); open(ME / "trials.csv", "a").write('h5_groups,18,"one family of link facts at a time"\n')
