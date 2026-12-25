"""What the opening auction really cost: largest print of the first 40 seconds against the first print (what the daily table calls the open) and against the table. usage: auct.py old|new"""
import sys, glob; from rdlib import *
tag = sys.argv[1]; b = pd.concat([pd.read_parquet(f) for f in glob.glob(str(H / f"data/ticks/open_{tag}_*.parquet"))]); print("kinds", b.kind.value_counts().to_dict(), b.columns.tolist()); f = cand().set_index("row"); mi = pd.read_parquet(H / f"data/mins_{tag}.parquet"); out = []
for r, x in b[b.kind == "trade"].sort_values(["row", "s"]).groupby("row"):
    x = x[x.s >= 0.9]
    if not len(x): continue
    k = x["size"].values.argmax(); e = f.loc[r]; out.append(dict(row=r, first=x.price.values[0], auc=x.price.values[k], at=x.s.values[k] - 1, size=x["size"].values[k] * x.price.values[k], share=x["size"].values[k] / x["size"].sum(), hs=e.hsc, z=e.z, mc=e.mc, r1=e.r1, yr=e.yr, eve=e.eve))
q = pd.DataFrame(out).set_index("row"); q["slip"] = q.auc / q["first"] - 1; q = q.join(mi[["open", "cl"]]); q["tab"] = q["first"] / q.open - 1; print(len(q), "openings; first tick against LSE's minute open: median %.3f%%, over 0.2%% in %.0f%%" % (100 * q.tab.abs().median(), 100 * (q.tab.abs() > .002).mean())); t = lambda v: f"{1e4 * v.mean():+.1f} bps (median {1e4 * v.median():+.1f}, t {v.mean() / v.std() * v.notna().sum() ** .5:.1f}, n {v.notna().sum()})"
u = q.slip.abs() < .08; print("auction against first print", t(q.slip[u]), "| z over .95", t(q.slip[u & (q.z > .95)]), "| after $20,000 auctions only", t(q.slip[u & (q["size"] > 2e4)])); print("largest print comes after (s): median %.1f, 90%% %.1f; dollars median %.0f; share of the 40 s %.2f" % (q["at"].median(), q["at"].quantile(.9), q["size"].median(), q.share.median()))
g = u & (q.cl / q.open - 1 - q.r1).abs().lt(.02); print("opening to close: from the first print", t((q.cl / q["first"] - 1)[g]), "from the auction", t((q.cl / q.auc - 1)[g]))
for lo, hi in ((0, .001), (.001, .0025), (.0025, .005)): v = u & (q.hs > lo) & (q.hs <= hi); print(f"   half-spread {1e4 * lo:.0f} to {1e4 * hi:.0f} bps:", t(q.slip[v]))
q.to_parquet(H / f"data/auct_{tag}.parquet")
