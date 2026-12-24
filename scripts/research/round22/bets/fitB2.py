"""Smaller models for idea B, November only: which facts beside the quote help, learned on Bitcoin Feb-Nov plus earlier weeks of all coins. fitB2.py nov"""
from lib import *
F0 = ["z0", "r5", "r15", "r30", "r60", "i5", "i15"]; BT = ["bz0", "br5", "br15", "bi5"]; need = ["t", "k", "coin", "c", "yes", "bid", "ask", "bid1", "ask1", "lo1", "hi1", "y1", "prev"] + F0 + BT
j = pd.read_parquet(D / "data/panel.parquet", columns=need); j = j[(j.bid > 0) & (j.ask < 1) & j.k.between(2, 13) & (j.c < "2026-12-01")]
h = pd.read_parquet(D / "data/btc_design.parquet"); print("history rows", len(h), h.t.nunique(), sorted(h.k.unique()), h.c.min(), h.c.max()); h = h[h.c < "2026-11-02"].assign(coin="BTC"); 
for c in BT: h[c] = h[c[1:]]
h = h[[c for c in need if c in h]]; j = pd.concat([h, j], ignore_index=True); j["mid"] = (j.bid + j.ask) / 2; j["lm"] = lg(j.mid); j["tk"] = (j.k - 7) / 4; j["w"] = j.c.dt.to_period("W-SUN").dt.start_time
for c in ("lm", "z0", "r15", "br15"): j[c + "_k"] = j[c] * j.tk
j["mr"] = j.r15 * 4 * j.mid * (1 - j.mid); j["bmr"] = j.br15 * 4 * j.mid * (1 - j.mid); j["bfl"] = j.bi5 * 4 * j.mid * (1 - j.mid); j["sib"] = 0.
g = j[j.c >= "2026-11-02"]; r = g.assign(e=g.lm - g.z0 * 1.7).groupby(["c", "k"]).e.transform("mean"); j.loc[g.index, "sib"] = (r * 4 * g.mid * (1 - g.mid)).to_numpy()
S = {"lm z0": ["lm", "lm_k", "z0", "z0_k"], "+own": ["lm", "lm_k", "z0", "z0_k", "r5", "r15", "r60", "i5", "i15"], "+btc": ["lm", "lm_k", "z0", "z0_k", "br5", "br15", "br15_k", "bi5", "bz0"], "+mid-weighted": ["lm", "lm_k", "z0", "z0_k", "mr", "bmr", "bfl"], "+siblings": ["lm", "lm_k", "z0", "z0_k", "sib"]}
new = j.c >= "2026-11-02"; W = sorted(j.w[new].unique())
for n, C in S.items():
    for hist in (True, False):
        X = pd.Series(np.nan, j.index)
        for w in W[(0 if hist else 1):]:
            tr = j[(j.w < w) & (hist | new)]; te = j.index[(j.w == w) & new]; b = logit.fit(tr[C], tr.yes, 20.); X[te] = logit.prob(b, j.loc[te, C])
        z = j.assign(X=X).dropna(subset=["X"]); z = z[z.c >= "2026-11-09"]; d = (loss(z.mid, z.yes) - loss(z.X, z.yes)).groupby(z.c.dt.date).mean() * 1e4
        print(f"== {n} history {hist} gain {d.mean():+.1f}e-4 day t {d.mean() / d.std() * len(d) ** .5:+.1f}", dict(zip(C, np.round(b, 2).tolist())))
        for a, e in ((3, 5), (5, 7), (8, 10), (3, 11)):
            for ed in (.02, .03): line(f"k {a}-{e} edge {ed}", bets(z[z.k.between(a, e)], ed))
