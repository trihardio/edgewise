"""Claim 1 with Bybit's real coverage: old and new form, coin list and information apart. All gains at equal swings, one band for both, mean over the five bands."""
from l1 import *
Yl, Yf = (np.log(pd.DataFrame(np.load(D / f"data/y_{q}.npy")).where(lambda v: v > 0)).shift(1) for q in ("full", "fixed"))
import l1; z = np.load(D.parents[1] / "round22/review_coin_books_2/data/w.npz"); bad = z["bad"]; l1.Gx = z["Gx"].astype(float); S1 = days.get_loc(pd.Timestamp("2023-11-01"))
def runs(W, cost=1.): w = ban(W, bad); return {b: account(w, b, cost=cost, s0=S1) for b in BANDS}
def g5(o, x, a, z=None): return pd.concat([x[b][a:z] * o[b][a:z].std() / x[b][a:z].std() - o[b][a:z] for b in BANDS], axis=1).mean(axis=1)
def line(nm, W, two=True):
    x = runs(W); s = " ".join(f"{a[2:7]}:{100 * 365 * (e := g5(O, x, a)).mean():+.1f}(t{e.mean() / e.std() * len(e) ** .5:.1f})" for a in ("2023-11-01", "2024-07-01", "2025-07-01")); u = x[.001]["2024-07-01":]; r, p, _ = roll_band(ban(W, bad)); q = stat(r)
    print(f"{nm:44s} gain {s} to Jun25 {100 * 365 * g5(O, x, '2023-11-01', '2025-06-30').mean():+.1f}" + (f" 2x {100 * 365 * g5(O2, runs(W, 2.), '2024-07-01').mean():+.1f}" if two else "") + f" | band .1%: {stat(u)['cagr']} {stat(u)['sharpe']} | rolling {q['cagr']} {q['sharpe']} {q['dd']} {q['yr']}", flush=True); return x, r
LV = two(binance()); O, O2 = runs(LV), runs(LV, 2.); keep = {"live": line("live form", LV)}
mask = lambda Y: c.where(Y.notna())                                    # Binance's own ratio, only on the coins that have Bybit's
for nm, Y in (("lab's table", Yl), ("repaired", Yf)):
    W = two(binance(Y)); keep[nm] = line(f"both crowds, {nm}, no value = out", W); np.save(D / f"data/w_both_{nm[:3]}.npy", W.astype("float32"))
    keep[nm, "fill"] = line(f"both crowds, {nm}, no value = Binance's rank", two(binance(Y, "fill"))); keep[nm, "mask"] = line(f"Binance's crowd only, coin list of {nm}", two(binance(mask(Y))))
pd.to_pickle(keep, D / "data/l5.pkl"); W = two(binance(Yf)); r = roll_band(ban(W, bad)); save(r[0], "returns_lean_both_crowds_repaired"); print("repaired rolling", r[1], stat(r[0]), "2x", stat(roll_band(ban(W, bad), cost=2.)[0]))
x = r[0]; print("green days weeks months", [round(100 * float((((1 + x).resample(f).prod() - 1) > 0).mean())) for f in ("D", "W", "ME")], "worst day", round(100 * x.min(), 1))
print("live rolling", stat(keep["live"][1]), "gain rolling v rolling", gain(keep["live"][1], r[0]))
