"""Every signal of every IDX rule as a trade under 4 slow exits (one array per exit) -> data/idx_tr.npz; plus rankers known at the signal close."""
from idx_lib import *
Z = load(); I = ind(Z); B = Z["base"]; S = Z["S"] & B; anyS = S.any(0); rng = np.random.default_rng(1)
rnd = B & (rng.random(B.shape) < .02); ev = np.argwhere(anyS | rnd)
Cf = Z["Cf"]; r = Cf / np.vstack([Cf[:1], Cf[:-1]]) - 1; mk = np.nanmean(np.where(B, r, np.nan), 1); mk = np.nan_to_num(mk)[:, None]
M = lambda x, n: roll(x, n, "mean", n // 2); mm = mk * np.ones_like(r); beta = (M(r * mm, 250) - M(r, 250) * M(mm, 250)) / (M(mm * mm, 250) - M(mm, 250) ** 2); res = r - np.clip(beta, 0, 3) * mm; sr = roll(res, 120, "std", 60)
c = np.cumsum(np.nan_to_num(res), 0); L = lambda x, n: np.vstack([np.full((n, x.shape[1]), np.nan), x[:-n]])
rk = dict(resmom=(L(c, 10) - L(c, 250)) / sr, mom=Cf / L(Cf, 120) - 1, lowvol=-I["a14"] / Cf, val=np.log(Z["val20"]))
votes = np.zeros(B.shape, "int8")
fam = {"52w": ["idx-52w-high-hold-v10", "idx-52w-high-hold-alt-v4"], "calm": ["idx-calm-uptrend-v3", "idx-calm-uptrend-v5"], "elliott": ["idx-elliott-wave3-swing-v10", "idx-elliott-wave3-swing-v11"], "turtle": ["idx-turtle-breakout-sweep", "idx-turtle-breakout-sweep-v2"],
       "squeeze": ["idx-near-high-squeeze-release-momentum"], "pdh": ["idx-daily-prior-day-high-break"], "gapdn": ["idx-daily-gap-down-reversal"], "rl": ["idx-recovery-leaders"], "harm": ["idx-harmonic-prz-swing-v2"]}
rl = list(Z["rules"]); FM = np.array([np.any([S[rl.index(x)] for x in v], 0) for v in fam.values()])
for q in FM: votes += (pd.DataFrame(q.astype("int8")).rolling(10, min_periods=1).max().to_numpy() > 0)
rk["votes"] = votes + rk["resmom"].clip(-5, 5) / 100
X = {"t60tr3": (60, 3, None), "t126ma100": (126, 4, "m100"), "t250ma200": (250, 5, "m200"), "t250ma100": (250, 0, "m100")}; out = {}
for v, a in X.items():
    q = np.full((len(ev), 4), np.nan)
    for i, (t, j) in enumerate(ev):
        z = trade(Z, I, t, j, *a, stop=3.)
        if z: q[i] = z
    out[v] = q
np.savez(HERE / f"data/idx_tr{OFF}.npz", ev=ev, fam=np.array(list(fam)), F=FM[:, ev[:, 0], ev[:, 1]], rnd=rnd[ev[:, 0], ev[:, 1]], **{"X_" + k: v for k, v in out.items()}, **{"R_" + k: v[ev[:, 0], ev[:, 1]] for k, v in rk.items()}); print(len(ev), int(rnd.sum()))
