"""The purest reading of a wanted crop: the near contract against the next ones. Long the priced contract, short the forward one of round 19's panel (to March 2024)."""
from lib import *
M19 = H.parents[1] / "round19/macro/data"; C6 = ["CORN", "SOYBEAN", "WHEAT", "REDWHEAT", "SOYMEAL", "SOYOIL"]
g = lambda k: pd.read_parquet(M19 / f"p_{k}.parquet", columns=C6).astype(float)
s, px, cy, fg = g("spr"), g("px"), g("carry"), g("fwdgap"); r = (s / px.ffill(limit=10).shift(1).abs()); r.index = r.index.astype("datetime64[ns]"); r = r.reindex(DAYS)[:"2024-03-27"]
print("days with a spread", r.notna().mean().round(2).to_dict(), "vol % a year", (vol(r).iloc[-300:].mean() * 100).round(1).to_dict(), "months apart", fg.median().to_dict(), "jumps", (r.abs() > .05).sum().to_dict())
r = r.where(r.abs() < .15); c, hd = futcost(C6); c = (c * 1.5).reindex(r.index); hd = (hd * 1.5).reindex(r.index)
F = pd.read_pickle(D / "crops.pkl"); X = pd.read_pickle(D / "crops2.pkl"); b = {"flow blend": X["flow on six markets"], **{k: (lambda f: f.assign(SOYMEAL=f["SOYBEAN"], SOYOIL=f["SOYBEAN"]))(F[k]) for k in ("insp 4w", "insp 13w", "insp 26w", "sales 13w", "sales 26w", "shipped 13w", "owed", "blend all sales", "ships Gulf in_port 4w", "barge rate 13w change", "insp China 13w")}}
O = {}
for k, f in b.items(): O[k] = test("calendar spread", k, f.astype(float)[C6].reindex(r.index), ret=r, cost=c, hold=hd)[0]
y0 = live(run(size(b["flow blend"].astype(float)[C6]))); print("with the outright version", round(O["flow blend"].corr(y0), 2)); k = cy.copy(); k.index = k.index.astype("datetime64[ns]"); k = k.reindex(DAYS)
cs = unit(k - k.rolling(1250, min_periods=500).mean()); test("carry", "carry against its five years, outright", cs[C6]); test("carry", "flow only when carry agrees", b["flow blend"].astype(float)[C6].where(np.sign(cs) == np.sign(b["flow blend"][C6]), 0)[:"2024-03-27"]); test("carry", "flow only when carry disagrees", b["flow blend"].astype(float)[C6].where(np.sign(cs) != np.sign(b["flow blend"][C6]), 0)[:"2024-03-27"])
