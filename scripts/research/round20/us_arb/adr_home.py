"""Does the home stock still move after its own open, once the US-listed twin has closed rich or cheap? Buy at the home open the next morning, sell at that day's close or the next."""
from adr import *
X, DV, Lo = pd.read_pickle(D / "adr.pkl"); A = X["c"][Lo.columns]; L = np.log(A) - np.log(Lo); sig = L - L.shift(1).rolling(20, min_periods=15).median(); TAX = {".TW": .0030 + .0010, ".NS": .0020 + .0010, ".KS": .0018 + .0006, ".JK": .0040}   # round trip: sale tax + commissions, no spread
rows = []
for a in Lo:
    h, f = PA[a]; q = yh.day(h); q = q[(q.close > 0) & (q.open > 0) & (q.volume > 0)]; q = q[(q.open / q.close - 1).abs() < .2]; s = sig[a].dropna(); k = q.index.searchsorted(s.index, side="right"); ok = k < len(q) - 1; s, k = s[ok], k[ok]
    gap_ok = (q.index[k] - s.index).days <= 5; s, k = s[gap_ok], k[gap_ok]; o, c, pc = q.open.to_numpy(), q.close.to_numpy(), np.r_[np.nan, q.close.to_numpy()[:-1]]; hi = q.high.to_numpy()
    rows.append(pd.DataFrame(dict(a=a, m=h[-3:], d=s.index, s=s.to_numpy(), gap=o[k] / pc[k] - 1, oc=c[k] / o[k] - 1, oc1=c[k + 1] / o[k] - 1, flat=o[k] == hi[k])))
x = pd.concat(rows); x["y"] = x.d.dt.year; x["left"] = x.s - x.gap                                   # what the twin said minus what the open already gave
mk = x.groupby(["m", "d"])[["oc", "oc1"]].transform("mean"); x["xoc"] = x.oc - mk.oc; print("rows", len(x))
for m, g in x.groupby("m"):
    print(m, "corr signal with gap %.2f, with open to close %.3f; left-over with open to close %.3f" % (g.s.corr(g.gap), g.s.corr(g.oc), g.left.corr(g.oc)), "cost", TAX[m])
    for nm, v in (("signal", g.s), ("left over", g.left)):
        for lo, hi_ in ((.01, .02), (.02, .03), (.03, .5)):
            for sd, z in (("up", g[(v > lo) & (v <= hi_)]), ("down", g[(v < -lo) & (v >= -hi_)])): print(f"   {nm:9} {sd:4} {100*lo:.0f}-{100*hi_:.0f}%: n {len(z):4} days {z.d.nunique():4} open to close {100*z.oc.mean():+.2f} to next close {100*z.oc1.mean():+.2f}", end="")
            print()
