"""Idea B: quote + own bars + Bitcoin's bars, nine coins pooled, one ridge logit a minute, refitted every Monday on earlier weeks. -> data/predB.parquet"""
from lib import *
OWN = FEAT; BTC = [f"b{c}" for c in ["z0", "r1", "r3", "r5", "r15", "i1", "i5"]]; j = pd.read_parquet(D / "data/panel.parquet"); j = j[(j.bid > 0) & (j.ask < 1)].copy(); j["mid"] = (j.bid + j.ask) / 2; j["lm"] = lg(j.mid); j["w"] = j.c.dt.to_period("W-SUN").dt.start_time
alt = (j.coin != "BTC") * 1.; j[BTC] = j[BTC].mul(alt, axis=0); SETS = {"q": ["lm"], "own": ["lm"] + OWN, "all": ["lm"] + OWN + BTC}
for n, C in SETS.items():
    j["X" + n] = np.nan
    for k in range(1, 15):
        a = j[j.k == k]
        for w in sorted(a.w.unique())[1:]:
            tr = a[a.w < w]; te = a.index[a.w == w]; b = logit.fit(tr[C], tr.yes, 5.); j.loc[te, "X" + n] = logit.prob(b, j.loc[te, C])
        if k in (3, 6, 10) and n == "all": print(k, dict(zip(C, np.round(b, 3))), flush=True)
j.drop(columns=[c for c in j if c.startswith("i") or c in BTC]).dropna(subset=["Xall"]).to_parquet(D / "data/predB.parquet"); print(len(j))
