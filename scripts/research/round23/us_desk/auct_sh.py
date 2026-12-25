"""Shorts of the worst reports at the real opening auction (random sample since 2022, and March 2026 on): slip and result to the close after 30 bps."""
import glob; from rdlib import *
E = cand().set_index("row"); f = pd.read_parquet(H / "data/fetch_sh.parquet").set_index("row"); t = lambda v: f"{100 * v.mean():+.2f}% (median {100 * v.median():+.2f}, win {100 * (v > 0).mean():.0f}%, n {len(v)}, t {v.mean() / v.std() * len(v) ** .5:.1f})"
for tag in ("old", "new"):
    b = pd.concat([pd.read_parquet(x) for x in glob.glob(str(H / f"data/ticks/sh_{tag}_*.parquet"))]); o = []
    for r, x in b[b.s >= .9].sort_values(["row", "s"]).groupby("row"): k = x["size"].values.argmax(); o.append((r, x.price.values[0], x.price.values[k], x["size"].values[k] * x.price.values[k]))
    q = pd.DataFrame(o, columns=["row", "first", "auc", "size"]).set_index("row").join(E[["r1", "z", "s", "g", "hsc", "day"]]); q["slip"] = q.auc / q["first"] - 1; q["net"] = -((1 + q.r1) * q["first"] / q.auc - 1) - .003
    print(tag, len(q), "auction against first print (minus = worse for a short) %+.1f bps (median %+.1f, t %.1f, over 3%%: %d) | median auction $%.0f" % (1e4 * q.slip.mean(), 1e4 * q.slip.median(), q.slip.mean() / q.slip.std() * len(q) ** .5, (q.slip.abs() > .03).sum(), q["size"].median())); print("   short from the first print", t(-q.r1 - .003), "| from the auction", t(q.net)); d = q.net.groupby(q.day).mean(); print("   by day t %.1f, days %d" % (d.mean() / d.std() * len(d) ** .5, len(d)))
