"""US: does attention split winners, losers, jumpers and fallers? Inside each group (by day) three equal attention groups, equal weight, H overlapping tranches, against the mean of the whole universe.
Peak attention marks the end = high-attention winners do worse. Attention without a price move = 'flat' group."""
from us_lib import *
from lib2 import log, yrs
r = oo(); u = universe(); u &= np.isfinite(np.load(O / "F_a7.npy")); R = np.array(ld("R")); lr = np.log1p(np.clip(R, -.95, None)); r5, r21, r126, r252 = (roll(lr, n) for n in (5, 21, 126, 252)); r12 = r252 - r21
v = np.sqrt(roll(lr ** 2, 63) / 63); rk = lambda x: rank(np.where(u, x, np.nan)); a, h = days.searchsorted(pd.Timestamp("2016-07-01")), days.searchsorted(pd.Timestamp("2021-07-01"))
G = {"win12": rk(r12) > .9, "win6": rk(r126) > .9, "lose12": rk(r12) < .1, "jump5": (r5 > 2 * v * 5 ** .5) & u, "drop5": (r5 < -2 * v * 5 ** .5) & u, "jump1": (lr > 3 * v) & u, "drop1": (lr < -3 * v) & u, "flat5": (np.abs(r5) < .5 * v * 5 ** .5) & (np.abs(r21) < .7 * v * 21 ** .5) & u, "hivol": rk(v) > .9}
def port(s, H):
    w = s.astype("f4"); w /= np.maximum(w.sum(1, keepdims=True), 1); W = np.nan_to_num(roll(w, H) / H); W = np.vstack([np.zeros((1, N), "f4"), W[:-1]]); return (W * r).sum(1), W
base = {H: port(u, H)[0] for H in (5, 21, 63)}; ann = lambda d: f"{252e2 * d.mean():+6.1f}({d.mean() / d.std() * len(d) ** .5:+4.1f})"
for g, s in G.items():
    for k in ("a3", "a28", "yoy28"):
        x = np.load(O / f"F_{k}.npy"); q = rank(np.where(s, x, np.nan)); n = np.isfinite(q)
        for H in (5, 21, 63):
            P3 = [port(m, H)[0] for m in (q <= 1 / 3, (q > 1 / 3) & (q <= 2 / 3), q > 2 / 3)]; d = pd.Series(P3[2] - P3[0], days)[a:-1]; log("us_double", f"{g} {k} H{H} high-low", d, 252)
            print(f"{g:6} {k:5} H{H:2} n{n[a:].sum(1).mean():4.0f} low {ann((P3[0] - base[H])[a:-1])} mid {ann((P3[1] - base[H])[a:-1])} high {ann((P3[2] - base[H])[a:-1])} | hi-lo h1 {ann(d[:h - a])} h2 {ann(d[h - a:])}", flush=True)
