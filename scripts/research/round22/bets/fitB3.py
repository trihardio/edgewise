"""Eight coins without Bitcoin: which form of the lean, November only (weeks refit forward from 9 November)."""
from lib import *
B = grid(pd.read_parquet(D / "data/perp_BTCUSDT.parquet")); j = pd.read_parquet(D / "data/panel.parquet"); j = j[(j.coin != "BTC") & (j.c < "2026-12-01") & (j.bid > 0) & (j.ask < 1) & j.k.between(2, 13)].copy()
r = np.log(B.close).diff(); s = np.sqrt((r ** 2).rolling(60).mean() * .5 + (r ** 2).rolling(1440, min_periods=600).mean() * .5); at = j.op + pd.to_timedelta(j.k, unit="m")
for a in (30, 60): j[f"br{a}"] = np.clip((np.log(B.close).diff(a) / (s * a ** .5)).reindex(at).to_numpy(), -4, 4)
for a in (15, 60): j[f"bi{a}"] = ((2 * B.tb - B.qv).rolling(a).sum() / B.qv.rolling(a).sum()).reindex(at).to_numpy()
j["mid"] = (j.bid + j.ask) / 2; j["lm"] = lg(j.mid); j["tk"] = (j.k - 7) / 4; j["lm_k"], j["z0_k"] = j.lm * j.tk, j.z0 * j.tk; j["w"] = j.c.dt.to_period("W-SUN").dt.start_time; u = 4 * j.mid * (1 - j.mid)
M = ["br15", "br30", "br60", "bi5", "bi15", "bi60", "r15", "r30", "i5", "i15", "bz0"]
for c in M: j["w" + c] = j[c] * u
j = j.dropna(subset=["w" + c for c in M]); base = ["lm", "lm_k", "z0", "z0_k"]; sets = {"base": [], "br15": ["br15"], "bi15": ["bi15"], "br15 bi5": ["br15", "bi5"], "br15 bi15": ["br15", "bi15"], "br30 bi15": ["br30", "bi15"], "own r15 i15": ["r15", "i15"], "own+btc": ["br15", "bi15", "r15", "i15"], "all": M}
W = sorted(j.w.unique())
for n, C in sets.items():
    C = base + ["w" + c for c in C]; X = pd.Series(np.nan, j.index)
    for w in W[1:]: tr = j[j.w < w]; te = j.index[j.w == w]; b = logit.fit(tr[C], tr.yes, 20.); X[te] = logit.prob(b, j.loc[te, C])
    z = j.assign(X=X).dropna(subset=["X"]); d = (loss(z.mid, z.yes) - loss(z.X, z.yes)).groupby(z.c.dt.date).mean() * 1e4
    print(f"== {n}: gain {d.mean():+.1f}e-4 day t {d.mean() / d.std() * len(d) ** .5:+.1f}", dict(zip(C, np.round(b, 2).tolist())))
    for a, e in ((3, 5), (6, 8), (9, 11), (3, 11)):
        for ed in (.01, .02, .03, .05): line(f"k {a}-{e} edge {ed}", bets(z[z.k.between(a, e)], ed))
    line("k 3-11 edge 0.02 a minute later", bets(z[z.k.between(3, 11)], .02, late=True)); line("k 3-11 edge 0.02, 1c worse", bets(z[z.k.between(3, 11)], .02, slip=.01))
