"""Fresh check of the paper book Upgrade Fade: network upgrades from the Coindar calendar that are not among the 610 Binance and Bybit events the book was built on."""
from cc import *
u = pd.read_parquet(W / "up_all.parquet"); print("round 20 events", len(u), list(u.columns)[:12])
z = pd.read_parquet(D / "calx.parquet"); z = z[z.kind != "until"]; UP = r"network upgrade|hard ?fork|mainnet upgrade|protocol upgrade|\bupgrade\b"
z = z[z.title.str.contains(UP, case=False) & (z.lead >= 1)].drop_duplicates(["i", "d0h"]).sort_values("d0h"); z = z[~z.title.str.contains("testnet|devnet|wallet|app|website|system", case=False)]
key = {}
for i, h in zip(u.i, u.h): key.setdefault(int(i), []).append(h)
z["old"] = [any(abs(h + 14 - k) <= 96 for k in key.get(int(i), [])) for i, h in zip(z.i, z.d0h)]
for nm, sh in (("day 0:00", 0), ("day end", 24)):
    q = panel(z.assign(h=z.d0h + sh)); line(q[q.old], nm + " known to r20", (72, 24), (24, 72, 168)); line(q[~q.old], nm + " NEW", (72, 24), (24, 72, 168)); a = q[~q.old]
    for y, g in a.groupby("y"): line(g, f"   new {y}", (72, 24), (24, 72, 168))
    line(a[a.p72 < .1], "   new, not up 10%", (72, 24), (24, 72, 168)); line(a[a.title.str.contains(r"hard ?fork|network upgrade", case=False)], "   new, hard fork/network", (72, 24), (24, 72, 168))
for t in z[~z.old].title.sample(8, random_state=1): print("  ", t)
for H in (96, 168):
    for nm, s in (("known", z[z.old]), ("NEW", z[~z.old])): T = [(h, g.sum()) for i, h in zip(s.i, s.d0h + 24) if h + H < NH - 30 and (g := trade(int(i), int(h), H, -1)) is not None]; tline(np.array(T), f"short {H}h from day end, {nm}")
