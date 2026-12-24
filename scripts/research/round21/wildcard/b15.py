"""15-minute Bitcoin yes/no markets: is the quote wrong against a plain volatility model, or in any price bucket?"""
import json, glob, numpy as np, pandas as pd, pathlib
from scipy import stats
D = pathlib.Path(__file__).parent; ROOT = D.parents[3]
l = pd.read_csv(D / "data/b15/list.tsv", sep="\t", names=["t", "c", "r", "v", "k", "x"]).set_index("t"); l["c"] = pd.to_datetime(l.c, utc=True).dt.tz_localize(None)
R = []
for f in glob.glob(f"{D}/data/b15/KXBTC15M-*.json"):
    t = pathlib.Path(f).stem
    for c in json.load(open(f)).get("candlesticks", []):
        g = lambda o, k: float(c[o].get(k) or c[o].get(k + "_dollars") or "nan")
        R.append((t, c["end_period_ts"], g("yes_bid", "close"), g("yes_ask", "close"), float(c.get("volume") or 0)))
q = pd.DataFrame(R, columns=["t", "ts", "bid", "ask", "vol"]).join(l[["c", "r"]], on="t"); q["tm"] = pd.to_datetime(q.ts, unit="s").astype("datetime64[ns]"); q["left"] = ((q.c - q.tm).dt.total_seconds() / 60).round(); q["yes"] = (q.r == "yes") * 1.
p = pd.read_parquet(ROOT / "data/cache/round13_crypto/perp_1m/BTCUSDT.parquet", columns=["close"]).reset_index(); p.columns = ["time", "close"]; p = p[p.time >= pd.Timestamp("2025-10-01", tz=p.time.dt.tz)]
p = pd.Series(p.close.to_numpy(float), pd.to_datetime(p.time).dt.tz_localize(None).astype("datetime64[ns]") + pd.Timedelta(minutes=1)).sort_index(); r = np.log(p).diff(); s = np.sqrt((r ** 2).rolling(60).mean() * .5 + (r ** 2).rolling(1440).mean() * .5)
q["S"] = p.reindex(q.tm).to_numpy(); q["S0"] = p.reindex(q.c - pd.Timedelta(minutes=15)).to_numpy(); q["s"] = s.reindex(q.tm).to_numpy(); q = q.dropna(); q["mid"] = (q.bid + q.ask) / 2
q["P"] = stats.t.cdf(np.log(q.S / q.S0) / (q.s * np.sqrt((q.left - .6).clip(.2))), 5); fee = lambda x: .07 * x * (1 - x); print("markets", q.t.nunique(), q.c.min(), q.c.max())
for k in (14, 12, 10, 8, 6, 5, 4, 3, 2, 1):
    z = q[q.left == k]; L = lambda P: -(z.yes * np.log(P.clip(.003, .997)) + (1 - z.yes) * np.log(1 - P.clip(.003, .997))).mean(); o = [f"left {k:2d} n {len(z)} ll quote {L(z.mid):.4f} model {L(z.P):.4f} half {L((z.mid + z.P) / 2):.4f}"]
    for ed in (.02, .05, .1):
        y = z[z.P - z.ask - fee(z.ask) > ed]; n = z[z.bid - z.P - fee(z.bid) > ed]; x = np.r_[y.yes - y.ask - fee(y.ask), n.bid - n.yes - fee(n.bid)]; o.append(f"{ed}: {len(x)} {100 * x.mean():+.1f}c t{x.mean() / x.std() * len(x) ** .5:+.1f}" if len(x) > 3 else "-")
    print(" | ".join(o))
z = q[q.left.between(1, 13)]; g = z.assign(b=pd.cut(z.mid, [0, .02, .05, .1, .2, .35, .5, .65, .8, .9, .95, .98, 1])).groupby("b", observed=True); print(g.agg(n=("yes", "size"), mk=("t", "nunique"), bid=("bid", "mean"), ask=("ask", "mean"), yes=("yes", "mean")).round(3).to_string())
