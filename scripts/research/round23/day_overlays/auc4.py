"""Does the dearer limit chase a wrong open? Auction loss by expected edge on the 150 days with ticks (since 2022), with the reviewer's own models (auc_picks) and with the lab's e0 (edge at the bar's open) and e1 (edge at the real auction)."""
from auc2 import *
RV = H.parents[1] / "round22/review_ndx_stocks_in_play/data"; L = H.parents[1] / "round22/ndx_stocks_in_play/data"
q = pd.read_parquet(RV / "tick.parquet"); sc = q.r.where((q.r - 1).abs() > .03, 1.); q["fr"] = (q.ax / sc / q.o).fillna(1); q["lossb"] = q.side * (q.fr - 1) * 1e4; q["lossa"] = q.lossb / q.atr / 1e4; q["d"] = q.d.astype("datetime64[us]")
P = pd.read_parquet(D / "auc_picks.parquet"); P["d"] = P.d.astype("datetime64[us]"); T = lambda z: f"{z.mean():6.1f} (t {z.mean() / z.std() * len(z) ** .5:4.1f}, n {len(z)})"
o = pd.concat([P[P.src == f"own{i}"] for i in range(5)]).merge(q[["d", "sym", "side", "fr", "lossb", "lossa"]], on=["d", "sym", "side"]); o["ex"] = o.side * o.x0; u = o.drop_duplicates(["d", "sym", "side"]); print("own picks with ticks", len(u), "days", u.d.nunique())
for a, b in ((-1e9, 0), (0, 20), (20, 40), (40, 60), (60, 90), (90, 1e9)): z = u[(u.ex > a) & (u.ex <= b)]; print(f"own edge {a:.0f}..{b:.0f}: loss bps {T(z.lossb)} | in ATR {z.lossa.mean():.4f} | at bar {T(z.side * z.e * 1e4)} | at auction {T((z.side * ((1 + z.oc) / z.fr - 1 - z.sday)) * 1e4)}")
for s in (-1, 1): z = u[(u.ex > 40) & (u.side == s)]; print("side", s, "edge over 40: loss", T(z.lossb), "ATR", round(z.lossa.mean(), 4), "at auction", T(z.side * ((1 + z.oc) / z.fr - 1 - z.sday) * 1e4))
a = pd.read_parquet(L / "auction4.parquet"); a["r1"] = a.c / a.o / a.fr - 1 - a.sday; a["r0"] = a.c / a.o - 1 - a.sday
for lo, hi in ((0, 20), (20, 40), (40, 60), (60, 1e9), (40, 1e9)):
    z = a[(a.side * a.e0 > lo) & (a.side * a.e0 <= hi)]; y = a[(a.side * a.e1 > lo) & (a.side * a.e1 <= hi)]; print(f"lab edge {lo:.0f}..{hi:.0f}: chosen on the bar, paid at the bar {T(z.side * z.r0 * 1e4)} | chosen on the bar, paid at the auction {T(z.side * z.r1 * 1e4)} | chosen and paid at the auction {T(y.side * y.r1 * 1e4)}")
# the noise itself: how the model's edge moves with the price: edge at the auction = edge at the bar - k x (difference); k from the lab's two readings
k = np.polyfit((a.fr - 1) * 1e4, a.e1 - a.e0, 1); print("edge at the auction less edge at the bar, per bp of price:", round(k[0], 2))
o["ea"] = o.ex + o.side * k[0] * (o.fr - 1) * 1e4; N = 150
for M in (3, 5, 7):
    for g in (0, 20, 40, 60):
        z = o[(o.rk <= M) & (o.ea > g)]; r = (z.side * ((1 + z.oc) / z.fr - 1 - z.sday)); f = lambda m: (r * m).groupby(z.d).sum().reindex(sorted(q.d.unique())).fillna(0) * 1e4 / 5; s = f(z.side < 0); l = f(z.side > 0); print(f"M{M} g{g}: picks a day {len(z) / 5 / q.d.nunique():.2f}, sum of picks a day before costs {T(s + l)}, shorts {T(s)}, longs {T(l)}, mean pick {1e4 * r.mean():.0f} bps")
