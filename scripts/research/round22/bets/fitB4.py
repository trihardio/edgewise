"""The frozen Coin Lean read once on December (and Bitcoin itself beside it). -> data/leanbets.parquet"""
from lib import *
j = pd.read_parquet(D / "data/panel.parquet"); j = j[(j.bid > 0) & (j.ask < 1) & j.k.between(3, 11)].copy(); j["br15"] = np.where(j.coin == "BTC", j.r15, j.br15); j["bi5"] = np.where(j.coin == "BTC", j.i5, j.bi5)
j["mid"] = (j.bid + j.ask) / 2; j["lm"] = lg(j.mid); j["tk"] = (j.k - 7) / 4; j["lm_k"], j["z0_k"] = j.lm * j.tk, j.z0 * j.tk; j["w"] = j.c.dt.to_period("W-SUN").dt.start_time; u = 4 * j.mid * (1 - j.mid); j["wb"], j["wf"] = j.br15 * u, j.bi5 * u
base = ["lm", "lm_k", "z0", "z0_k"]; alt = j.coin != "BTC"; W = sorted(j.w.unique()); out = []
for n, C in {"base": base, "lean": base + ["wb"], "lean+flow": base + ["wb", "wf"]}.items():
    X = pd.Series(np.nan, j.index)
    for w in W[1:]: tr = j[(j.w < w) & alt]; te = j.index[j.w == w]; b = logit.fit(tr[C], tr.yes, 20.); X[te] = logit.prob(b, j.loc[te, C])
    j["X_" + n] = X; z = j.assign(X=X).dropna(subset=["X"]); z = z[z.c >= "2026-12-01"]; print(f"== {n}: weights {dict(zip(C, np.round(b, 2).tolist()))}")
    for g, y in (("8 coins", z[z.coin != "BTC"]), ("Bitcoin", z[z.coin == "BTC"])):
        d = (loss(y.mid, y.yes) - loss(y.X, y.yes)).groupby(y.c.dt.date).mean() * 1e4; print(f"{g} DECEMBER gain {d.mean():+.1f}e-4 day t {d.mean() / d.std() * len(d) ** .5:+.1f} days {len(d)}")
        for ed in (.01, .02, .03): line(f"{g} edge {ed}", bets(y, ed), "coin" if ed == .02 and n == "lean" else None)
        line(f"{g} edge 0.02 a minute later", bets(y, .02, late=True)); line(f"{g} edge 0.02, 1c worse", bets(y, .02, slip=.01))
j.drop(columns=[c for c in j if c.startswith("i")]).dropna(subset=["X_lean"]).to_parquet(D / "data/leanbets.parquet")
