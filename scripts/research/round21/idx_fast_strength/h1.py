"""Controls: (1) the same grid of voters built on yearly strength instead of 20 sessions, joined the same way; (2) cut-data check; (3) trading bands; (4) where the book stands today."""
import os
if __name__ == "__main__" and os.environ.get("CUT"):
    from final import *; c = int(os.environ["CUT"]); pk = pick(table()); W = plus(targets(votes({y: q[:10] for y, q in pk.items()}))); np.save(D / f"cut_{c}.npy", W); sys.exit()
from final import *; import c2
ex = lambda r: (r - bl.reindex(r.index)).mean() / r.std() * 15.59; W = np.load(D / "W_plus.npy"); r = Q(W)["2011":]; line("Vote Book Plus", r, r0)
for b in (.005, .01, .015, .02, .03, .04): line(f"band {b:.1%}: Plus", Q(W, band=b)["2011":], r0); line(f"   2x costs", Q(W, band=b, k=2.)["2011":]); line(f"   Vote Book", Q(W0, band=b)["2011":])
ref = plus(targets(votes({y: q[:10] for y, q in pick(table()).items()})))
for c in (at("2016-06-01"), at("2023-06-01")):
    subprocess.run([sys.executable, "-W", "ignore", __file__], env={**os.environ, "CUT": str(c)}, check=True); a = np.load(D / f"cut_{c}.npy", mmap_mode="r"); z = at("2011-01-01"); print("cut after", IDX[c].date(), "| targets moved up to that day:", int((np.abs(a[z:c + 1] - ref[z:c + 1]) > 1e-6).sum()), "| after it:", int((np.abs(a[c + 1:] - ref[c + 1:]) > 1e-6).sum())); (D / f"cut_{c}.npy").unlink()
j = np.argsort(-W[-1])[:14]; print("targets on", IDX[-1].date(), {str(COLS[x])[4:]: round(100 * float(W[-1, x]), 1) for x in j if W[-1, x] > .004}, "sum", round(float(W[-1].sum()), 2), "breadth", round(float(BR[-1]), 2), "state", round(float(S[-1]), 2))
c2.SC = {"year": np.asarray(m("rsm"))}; c2.GRID = list(itertools.product(c2.SC, *[(.8, .9), ("high", "high, low tick", "mild high"), (0., .4, .6), (2., 2.5, 3.), (5, 10, 15, 20), ("w", "d")]))
Y = pd.DataFrame({nm(v): run([c2.sl(v)], start="2006-06-01", rate=KW["rate"]).astype("float32") for v in c2.GRID}).astype("float64"); VY = c2.votes(pick(Y)); WY = targets(VY); ry = Q(WY)["2011":]; line("yearly-strength voters alone", ry, r0, True); print("corr with the Vote Book", round(ry.corr(r0), 2), "with the fast book", round(ry.corr(Q(WF)['2011':]), 2))
line("Plus built with yearly-strength voters", Q(plus(WY))["2011":], r0, True); line("   no clock", Q(plus(WY, G_=[x for x in G if x[1] == "none"]))["2011":], r0); line("fast, no clock", Q(plus(WF, G_=[x for x in G if x[1] == "none"]))["2011":], r0); line("Plus with both, half each", Q(plus((WY + WF) / 2))["2011":], r0)
log("h1", len(c2.GRID) + 10, "control family on yearly strength, bands, cut-data check")
