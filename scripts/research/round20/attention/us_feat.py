"""Attention features on the trading-day grid -> data/us/F_*.npy (float32, nan outside the article's life)"""
from us_lib import *
cal, H = views(); _, M = views("mob"); H, M = np.array(H), np.array(M); ci = np.searchsorted(cal, days); ok = days >= cal[0]
lag = lambda x, n: np.vstack([np.full((n, x.shape[1]), np.nan, "f4"), x[:-n]])
s7, s28, s91 = (roll(H, n) for n in (7, 28, 91)); m28, m364, h364 = roll(M, 28), roll(M, 364), roll(H, 364)
live = roll((H > 0).astype("f4"), 56) >= 50                                         # the article existed and was read on nearly every day of 8 weeks
out = {}
wk = sum(lag(H, 7 * i) for i in range(1, 9)) / 8; out["a1"] = np.log((H + 5) / (wk + 5))
out["a3"] = np.log((roll(H, 3) + 10) / (sum(lag(roll(H, 3), 7 * i) for i in range(1, 9)) / 8 + 10))
out["a7"] = np.log((s7 + 20) / (lag(roll(H, 56), 7) / 8 + 20))
out["a28"] = np.log((s28 + 50) / (lag(roll(H, 84), 28) / 3 + 50))
out["yoy28"] = np.log((s28 + 50) / (lag(s28, 364) + 50)); out["yoy91"] = np.log((s91 + 150) / (lag(s91, 364) + 150))
out["acc"] = out["yoy28"] - lag(out["yoy28"], 91)
out["logv"] = np.log(s91 + 1); out["mobch"] = m28 / (s28 + 1) - m364 / (h364 + 1)
wd = np.array([d.weekday() < 5 for d in cal]); wv = roll(H * wd[:, None], 91) / 65; we = roll(H * ~wd[:, None], 91) / 26; out["prof"] = np.log((wv + 5) / (we + 5))
z = np.log(H + 5) - np.log(wk + 5); out["zs"] = z / np.sqrt(roll(lag(z, 1) ** 2, 56) / 56 + .01)
for k, x in out.items():
    x = np.where(live, x, np.nan).astype("f4"); y = np.full((T, N), np.nan, "f4"); y[ok] = x[ci[ok]]; np.save(O / f"F_{k}.npy", y); q = np.nanpercentile(y[-500:], [1, 25, 50, 75, 99]); print(k, np.round(q, 2), flush=True)
u = universe(); have = np.isfinite(np.load(O / "F_a7.npy")); print({y: (int(u[i].sum()), int((u[i] & have[i]).sum())) for y in range(2015, 2027) for i in [np.flatnonzero(days.year == y)[150]]})
