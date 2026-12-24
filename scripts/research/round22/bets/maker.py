"""Resting orders placed inside the spread for one minute, no maker fee. Filled only when a trade prints strictly below the bid (above the offer). maker.py nov|dec"""
from lib import *
nov = sys.argv[1] == "nov"; TK = .01
def load(name, S):
    A = []
    for s in S:
        l = lists(f"KX{s}15M"); l = l[(l.c >= "2026-11-02") & (l.c < "2026-12-24")]; l = l[(l.c < "2026-12-01") == nov]; q = quotes(name, l); g = q.groupby("t"); same = g.k.shift(-1) == q.k + 1
        for c in ("lo", "hi", "vol"): q[c + "1"] = g[c].shift(-1).where(same)
        A.append(q.join(l[["yes", "c"]], on="t").assign(coin=s if s != "CRYPTOLEAD" else q.t.str.split("-").str[-1]))
    j = pd.concat(A, ignore_index=True); j = j[(j.bid >= 0) & (j.ask <= 1) & j.k.between(1, 13)]; j["mid"] = (j.bid + j.ask) / 2; j["sp"] = j.ask - j.bid; return j
def rest(z, fair, m, eq=False):
    """Bid at fair - m and offer at fair + m, rounded away from the middle, only where they better or join the best price."""
    b = np.floor((z[fair] - m) / TK + 1e-6) * TK; a = np.ceil((z[fair] + m) / TK - 1e-6) * TK; e = 1e-6 if not eq else -1e-6
    y = z[(b >= z.bid - 1e-6) & (b > .005) & (b < z.ask - 1e-6) & (z.lo1 < b - e)].assign(side=1); y["cost"] = b[y.index]; n = z[(a <= z.ask + 1e-6) & (a < .995) & (a > z.bid + 1e-6) & (z.hi1 > a + e)].assign(side=-1); n["cost"] = 1 - a[n.index]
    r = pd.concat([y, n]); r["pl"] = np.where(r.side > 0, r.yes, 1 - r.yes) - r.cost; return r.dropna(subset=["pl"])
if __name__ == "__main__":
    for name, S in (("lead", ["CRYPTOLEAD"]), ("m", ["PALLADIUM", "PLATINUM", "BRENT", "NATGAS", "COPPER"]), ("m", ["GOLD", "SILVER", "WTI"]), ("fx", ["INX", "EURUSD", "USDJPY", "GBPUSD", "USDCAD", "AUDUSD"])):
        j = load(name, S); print("==", S, "rows", len(j), "spread", round(100 * j.sp.mean(), 1), "traded next minute", round((j.vol1 > 0).mean(), 2), "median contracts", j.vol1.median())
        for sp in (.03, .05, .08):
            z = j[j.sp >= sp - 1e-6]
            for m in (.01, .02, .03): line(f"spread >= {sp} offset {m}", rest(z, "mid", m)); 
        line("spread >= 0.03 offset 0.01, fill on touch", rest(j[j.sp >= .03 - 1e-6], "mid", .01, True)); b = rest(j[j.sp >= .03 - 1e-6], "mid", .01); line("   by part", b.assign(p=pd.cut(b.cost, [0, .1, .3, .5, .7, .9, 1])), "p"); line("   by minute", b.assign(p=pd.cut(b.k, [0, 3, 6, 9, 13])), "p"); line("   by side", b, "side")
