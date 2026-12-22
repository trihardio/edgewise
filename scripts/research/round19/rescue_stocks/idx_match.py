"""Fair luck check: random days of stocks in the same trend state (over the 50-day, 50 over 200, +25% in a year), as many candidates as the rules give in each year, same exits, ranking, slots, gate, own yearly picks. 6 draws."""
from idx_final import *
I = ind(Z); X = {"t60tr3": (60, 3, None), "t126ma100": (126, 4, "m100"), "t250ma200": (250, 5, "m200"), "t250ma100": (250, 0, "m100")}
Tm = (Z["Cf"] > m50) & (m50 > m200) & (Z["Cf"] / c.shift(252).to_numpy() > 1.25) & Z["base"] & (B.br > .5)[:, None] if len(sys.argv) > 1 else (Z["Cf"] > m50) & (m50 > m200) & (Z["Cf"] / c.shift(252).to_numpy() > 1.25) & Z["base"]
yd = B.day.year.to_numpy(); wk = pools["weak"]; cnt = pd.Series(yd[ev[wk, 0]]).value_counts(); allc = np.argwhere(Tm); ya = yd[allc[:, 0]]
r = Z["Cf"] / np.vstack([Z["Cf"][:1], Z["Cf"][:-1]]) - 1; mk = np.nan_to_num(np.nanmean(np.where(Z["base"], r, np.nan), 1))[:, None] * np.ones_like(r); M = lambda x, n: roll(x, n, "mean", n // 2)
beta = (M(r * mk, 250) - M(r, 250) * M(mk, 250)) / (M(mk * mk, 250) - M(mk, 250) ** 2); res = r - np.clip(beta, 0, 3) * mk; sr = roll(res, 120, "std", 60); cs = np.cumsum(np.nan_to_num(res), 0); L = lambda x, n: np.vstack([np.full((n, x.shape[1]), np.nan), x[:-n]]); RM = (L(cs, 10) - L(cs, 250)) / sr; LV = -I["a14"] / Z["Cf"]
print("weak candidates", wk.sum(), "trend-state stock-days", len(allc)); out = []
for s in range(6):
    g_ = np.random.default_rng(s); pick = np.concatenate([g_.choice(np.where(ya == y)[0], min(int(k), int((ya == y).sum())), False) for y, k in cnt.items()]); E = allc[np.sort(pick)]
    B.ev = E; ev2 = E; B.q = {"R_resmom": RM[E[:, 0], E[:, 1]], "R_lowvol": LV[E[:, 0], E[:, 1]], "R_val": 0}; rk = lambda x: pd.Series(np.where(np.isfinite(x), x, np.nan)).groupby(E[:, 0]).rank(pct=True).to_numpy(); B.q["R_reslow"] = rk(B.q["R_resmom"]) + rk(B.q["R_lowvol"])
    for v, a in X.items():
        Q = np.full((len(E), 4), np.nan)
        for i, (t, j) in enumerate(E):
            w = trade(Z, I, t, j, *a, stop=3.)
            if w: Q[i] = w
        B.q["X_" + v] = Q
    pools["m"] = np.ones(len(E), bool); r_, _ = chain(grid("m")); out.append(st(r_)); print(s, "mean trade t250ma100", round(100 * np.nanmean(B.q["X_t250ma100"][:, 2]), 2), fmt(r_), "| 08-17", fmt(r_[:"2017"]), "| 18-26", fmt(r_["2018":]), flush=True)
print("weak rules' mean trade", round(100 * np.nanmean(q["X_t250ma100"][wk, 2]), 2)); print(pd.DataFrame(out).describe().loc[["mean", "min", "max"]].round(2).to_string())
