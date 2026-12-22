"""Shifted-schedule luck check on an average of 6 versions, so it does not hang on the yearly choice. Also fixed 2026 pick per lab period convention."""
from b2 import *
V = [(n, t, 30, "alt") for n in (14, 30, 60) for t in (.15, .3)]
avg = lambda SS: sum(run(*g[:3], hedge_=g[3], S=SS) for g in V)["2022":] / len(V)
a = avg(S); real = p("average of 6", a); rng = np.random.default_rng(11); z = []
for i in range(60):
    sh = int(rng.integers(60, 400)) * (1 if rng.random() < .5 else -1); s2 = S.copy(); s2.index = s2.index + sh; z.append(float(stats(avg(s2))["sharpe"]))
z = np.array(z); print("shifted mean", z.mean().round(2), "95th", np.percentile(z, 95).round(2), "share >= real", (z >= real).mean())
lab = pd.read_csv(H.parent / "shorts/returns_unlock_short.csv", index_col=0, parse_dates=True).ret
n0 = lab[lab != 0].index[0]; t = lab[n0:]; print("lab first non-zero day", n0.date(), "from there", stats(t), "from 2022", stats(lab))
