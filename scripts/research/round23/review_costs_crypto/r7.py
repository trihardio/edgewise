"""Loose ends: the claim's 2x figures (gap built at 1x cost, 2x paid), memecoins at the measured 0.28%, where the gain comes from, Big Money Lean all-243 chain."""
from lib23 import *
P = np.load(ME / "data/w_bml_pick.npy").astype(float); FB = ban(flow(), bad); LE = ban((W0["BG"] + W0["Gx"]) / 2, bad); NET = .56 * FB + .44 * LE; C28 = np.where(MEME, .0028, COST)
def ch(W, sz, c, gc=None, start=None, end="2026-12-22"):
    r = {x: acct(W, "gap", x, c, gcost=gc, start=start, end=end).ret for x in set(sz.values())}; return pd.concat([r[x][r[x].index.year == y] for y, x in sz.items()])
lz = {2023: .13, 2024: .13, 2025: .13, 2026: .10}; mz = {2023: .03, 2024: .13, 2025: .17, 2026: .13}; nz = {2024: .13, 2025: .13, 2026: .10}
for nm, W in (("BML all 243", W0["BG"]), ("BML as it runs (20 picks)", P)):
    for tag, c in (("1x", COST), ("2x", 2 * COST), ("memes .28%", C28), ("memes .15%", CLOW)):
        o = acct(W, cost=c, start="2023-11-01", end="2026-12-22").ret
        for zn, z in (("lab-like sizes", lz), ("my sizes", mz)): x = ch(W, z, c, COST if tag == "2x" else None, start="2023-11-01"); print(nm, tag, zn, "old", S(o), "| chain", S(x), "gain", gain(x, o), Y(x))
        x = acct(W, "gap", .05, c, gcost=COST if tag == "2x" else None, start="2023-11-01", end="2026-12-22").ret; print(nm, tag, ".05", S(x), "gain", gain(x, o))
for tag, c in (("2x", 2 * COST), ("memes .28%", C28)):
    o = acct(NET, cost=c, start="2024-07-01", end="2026-11-30").ret; two = .56 * acct(FB, "flat", .002, c, start="2024-07-01", end="2026-11-30").ret + .44 * acct(LE, cost=c, start="2024-07-01", end="2026-11-30").ret
    x = ch(NET, nz, c, COST if tag == "2x" else None, start="2024-07-01", end="2026-11-30"); f = acct(NET, "gap", .05, c, gcost=COST if tag == "2x" else None, start="2024-07-01", end="2026-11-30").ret
    print("NET", tag, "old", S(o), "| chain", S(x), gain(x, o), "| .05", S(f), gain(f, o), "| .05 over two accounts as they run", gain(f, two))
# gain split: cost saved against gross return given up (points a year), fixed .05
for nm, W, s in (("BML all 243", W0["BG"], None), ("NET", NET, "2024-07-01")):
    for tag, c in (("memes 1%", COST), ("memes .15%", CLOW)): o, g = acct(W, cost=c, start=s, end="2026-11-30"), acct(W, "gap", .05, c, start=s, end="2026-11-30"); print(nm, tag, "cost saved", round(36500 * (o.cost.mean() - g.cost.mean()), 1), "return before costs", round(36500 * ((g.ret + g.cost).mean() - (o.ret + o.cost).mean()), 1), "costs paid as share of old", round(g.cost.sum() / o.cost.sum(), 2))
