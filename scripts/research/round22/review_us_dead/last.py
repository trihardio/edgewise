"""Corrected against claimed on the same days; the saved files read back."""
from fdlib import *
a, b = np.load(W / "run_base.npz"), np.load(W / "run_final.npz"); k = ("paper", "paper_hedged", "fresh", "fresh_hedged")
for x in k: diff(f"dead in (nine seeds) less the paper book's own score, {x}", b[f"nine seeds, new drop|{x}"], a[f"paper book's table and score|{x}"])
m = yr >= 2016
for x in k: f = pd.read_csv(ME / f"returns_filing_drift_{x}_dead_in.csv"); r = f.ret.values; print(x, len(f), f.date.iloc[0], f.date.iloc[-1], "a year %.1f" % (100 * (np.prod(1 + r) ** (252 / len(r)) - 1)), "correlation with the old book %.2f" % np.corrcoef(r, a[f"paper book's table and score|{x}"][m])[0, 1])
for x in ("paper", "evening"): f = pd.read_csv(ME / f"returns_insider_{x}_dead_in.csv"); r = f.ret.values; print("insider", x, len(f), f.date.iloc[0], f.date.iloc[-1], "a year %.1f" % (100 * (np.prod(1 + r) ** (252 / len(r)) - 1)))
diff("fresh less paper, hedged, dead in", b["nine seeds, new drop|fresh_hedged"], b["nine seeds, new drop|paper_hedged"]); z = np.load(W / "ins_run.npz"); diff("insider dead in less reviewed", z["n1"], z["b0"], yr >= 2013)
