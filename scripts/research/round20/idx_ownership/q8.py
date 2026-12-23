"""Quarter starts in dollars: hold country funds only for the first 15 sessions of a quarter. Rolling pick of the funds from earlier quarters, 0.05% a side plus 2 bps slip, open to open is not available for all so close to close, one session late as a check."""
import numpy as np, pandas as pd, panel, lib
D = panel.H.parent / "idx_links/data/world"; K = ["EIDO", "EWZ", "EEM", "THD", "EWM", "VNM", "FXI", "MCHI", "SPY", "QQQ", "TLK"]; P = {}
for k in K: d = pd.read_parquet(D / f"{k}.parquet").set_index("date"); P[k] = d.get("adj", d["close"]).astype(float)
P = pd.DataFrame(P); P = P[P.SPY.notna()]; r = P.pct_change(fill_method=None).clip(-.3, .3); q = pd.Series(P.index.to_period("Q"), P.index); n = q.groupby(q).cumcount() + 1
def held(k, h, late=0): a = (n > late) & (n <= h + late); x = r[k].where(a, 0).fillna(0); e = a.astype(int).diff().abs().fillna(0) * .0007; return x - e.where(r[k].notna(), 0)
f = lambda x: (lambda s: f"{s['cagr']:5.1f} sh {s['sh']:.2f} dd {s['dd']:.0f} | " + " ".join(f"{str(y)[2:]}:{v}" for y, v in s["yr"].items()))(lib.stat(x, 252))
for k in ("EIDO", "TLK", "EWZ", "EEM", "SPY"): print(k, "first 15", f(held(k, 15)["2010-07":])); print("    held all the time", f(r[k]["2010-07":].fillna(0))[:24], "| bought a session late", f(held(k, 15, 1)["2010-07":])[:24])
X = pd.DataFrame({k: held(k, 15) for k in K if k != "TLK"}); o = []
for y in range(2014, 2027): h = X.loc["2010-07":f"{y-1}-12-31"]; h = h.loc[:, h.ne(0).sum() > 100]; t = (h.mean() / h.std()).nlargest(3).index; o.append(X.loc[str(y), t].mean(axis=1)); print(y, list(t), end=" ")
c = pd.concat(o); print("\nrolling best 3 funds", f(c)); print("SPY in the same years", f(r.SPY["2014":])); lib.log("chain", "q8 country funds first 15 sessions", "rolling best 3 of 10", f(c)[:30]); c.rename("ret").rename_axis("date").to_csv(panel.H / "out/q8.csv")
