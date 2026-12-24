"""Why does my refit of the lab's own table earn less than the paper book's score? Same rows, same facts. Swaps one ingredient at a time: score, fills and labels, spreads. Also the round 21 reviewer's own model with and without the dead it could price."""
from fdlib import *
R = panel(); E0 = live_rows(slice(None)); g = grand("old", "full"); e = pd.read_parquet(W / "E_old.parquet"); G = G0[:NL]; ok = np.isfinite(G) & np.isfinite(g); print("rank correlation of the two scores %.3f" % pd.Series(G[ok]).corr(pd.Series(g[ok]), method="spearman"), "| of the paper score's picks over .98, over .98 in mine: %.2f, over .95: %.2f" % ((g[ok][G[ok] > .98] > .98).mean(), (g[ok][G[ok] > .98] > .95).mean()))
w = np.load(RS / "round21/filing_drift_2/data/ev_qo.npz")
for h in (10, 21, 42): d = np.abs(e[f"y{h}"].values - w[f"y{h}"]); f = np.isfinite(d); print("labels", h, "differ by over 1 point: %.3f" % (d[f] > .01).mean(), "of SEC-priced %.3f" % (d[f & (e.src.values == 0)] > .01).mean(), "of Yahoo %.3f" % (d[f & (e.src.values == 1)] > .01).mean())
def go(tag, E): books(R, E, tag)
E1 = {k: v.copy() for k, v in E0.items() if k != "age"}; E1["sc"][:NL] = g; E1["ok"][:NL] = ((LA["px"] >= 2) & (LA["hs"] < .015))[:NL] & (E1["i"][:NL] >= 0) & np.isfinite(g); go("paper rows, my refitted score", E1)
M = table("old", G); go("my rows, paper score", M)
