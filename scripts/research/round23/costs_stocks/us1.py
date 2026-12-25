"""Filing Drift picks one by one: return over IWM before costs, by half-spread, by holding time, fresh and not. Repaired table (review_us_dead)."""
import sys, pathlib
ME_ = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(ME_.parents[1] / "round22/review_us_dead"))
from fdlib import *
R = paths("new"); E = table("new", np.load(W / "grand9_new_drop.npy")); E["age"] = age(E["j"], E["i"]); I = np.r_[0, np.cumsum(np.log1p(iwm))]
k = np.flatnonzero(E["ok"] & (E["sc"] > .97) & (E["mc"] >= 5e7) & (E["mc"] < 2e9) & (yr[np.maximum(E["i"], 0)] >= 2014)); i, j, hc, sc, mc, ag = (E[x][k] for x in ("i", "j", "hc", "sc", "mc", "age")); eo = E["eo"][k]
C = np.full((len(k), 64), np.nan)
for a, (s, c) in enumerate(zip(i, j)): p = R[s + 1:s + 64, c].astype("f8"); q = np.cumprod(1 + np.nan_to_num(p)); g0 = 1 / eo[a] if np.isfinite(eo[a]) else 1.; m = np.exp(I[s + 2:s + 2 + len(q)] - I[s + 1]); C[a, 0] = g0 - 1; C[a, 1:1 + len(q)] = g0 * q - m
np.savez(ME_ / "data/us_picks.npz", C=C.astype("f4"), i=i, j=j, hc=hc, sc=sc, mc=mc, age=ag, eo=eo)
y = yr[i]; f = lambda m: " ".join(f"{100 * np.nanmean(C[m, h]):+5.1f}" for h in (1, 5, 10, 15, 21, 31, 42, 63)) + f"  n {m.sum()} cost there and back {200 * hc[m].mean():.2f}%"
fr = (ag >= 0) & (ag < 4) | (ag == -1)
print("over IWM before costs after 1 5 10 15 21 31 42 63 sessions"); small = mc < 3e8
for nm, m in (("all >.98", sc > .98), ("small >.98", (sc > .98) & small), ("small >.98 fresh", (sc > .98) & small & fr), ("small >.98 not fresh", (sc > .98) & small & ~fr), ("small .97-.98", (sc <= .98) & small), ("mid >.98 fresh", (sc > .98) & ~small & fr), ("small >.99 fresh", (sc > .99) & small & fr)): print(f"{nm:22s}", f(m))
for lo, hi in ((0, .002), (.002, .004), (.004, .006), (.006, .009), (.009, .016)):
    m = (hc >= lo) & (hc < hi) & (sc > .98) & fr; print(f"fresh, one side {100 * lo:.1f}-{100 * hi:.1f}%", f(m)); m2 = m & small; print(f"          small only  ", f(m2))
print("fresh small by year, 21 and 42:", {int(Y): (round(100 * np.nanmean(C[(y == Y) & (sc > .98) & small & fr, 21]), 1), round(100 * np.nanmean(C[(y == Y) & (sc > .98) & small & fr, 42]), 1), int(((y == Y) & (sc > .98) & small & fr).sum())) for Y in range(2014, 2027)})
