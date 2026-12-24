"""15-minute Bitcoin yes/no markets: chance of 'up' k minutes after the open from Binance bars, learned month by month on earlier markets, against the quotes."""
import json, glob, numpy as np, pandas as pd, pathlib
from scipy import stats
import logit
D = pathlib.Path(__file__).parent; ROOT = D.parents[3]; fee = lambda x: .07 * x * (1 - x)
l = pd.read_csv(D / "data/b15/list.tsv", sep="\t", names=["t", "c", "r", "v", "k", "x"]); l["c"] = pd.to_datetime(l.c, utc=True).dt.tz_localize(None).astype("datetime64[ns]"); l = l.drop_duplicates("t").set_index("t").sort_values("c"); l["yes"] = (l.r == "yes") * 1.; l["o"] = l.c - pd.Timedelta(minutes=15)
p = pd.read_parquet(ROOT / "data/cache/round13_crypto/perp_1m/BTCUSDT.parquet", columns=["open", "high", "low", "close", "quote_volume", "tb_quote", "time"]).reset_index(); tc = "time" if "time" in p else p.columns[0]; p[tc] = pd.to_datetime(p[tc], utc=True).dt.tz_localize(None).astype("datetime64[ns]"); p = p[p[tc] >= "2025-10-20"].set_index(tc).sort_index(); p = p[~p.index.duplicated()].asfreq("min"); p.index = p.index + pd.Timedelta(minutes=1); C = p.close.ffill(); r = np.log(C).diff(); s = np.sqrt((r ** 2).rolling(60, min_periods=30).mean() * .5 + (r ** 2).rolling(1440, min_periods=600).mean() * .5); ref = ((p.open + p.high + p.low + p.close) / 4)
at = lambda x, t: x.reindex(t).to_numpy(float)
def table(k):
    t = l.o + pd.Timedelta(minutes=k); S = at(s, t); f = pd.DataFrame(index=l.index); left = 15 - k - .6; f["z0"] = np.log(at(C, t) / at(ref, l.o)) / (S * left ** .5); f["n0"] = stats.norm.cdf(f.z0) - .5
    for a in (1, 3, 5, 15, 30, 60, 240): f[f"r{a}"] = np.clip(np.log(at(C, t) / at(C, t - pd.Timedelta(minutes=a))) / (S * a ** .5), -4, 4)
    for a in (1, 5, 15, 60): f[f"i{a}"] = at((2 * p.tb_quote - p.quote_volume).rolling(a).sum() / p.quote_volume.rolling(a).sum(), t)
    f["v"] = np.log(S / at(s.rolling(10080, min_periods=1440).mean(), t)); f["yes"] = l.yes; f["c"] = l.c; f["sm"] = 0.; return f.replace([np.inf, -np.inf], np.nan).dropna()
Q = []
for g in glob.glob(f"{D}/data/b15/KXBTC15M-*.json"):
    for c in json.load(open(g)).get("candlesticks", []): e = lambda o, k: float(c[o].get(k) or c[o].get(k + "_dollars") or "nan"); Q.append((pathlib.Path(g).stem, c["end_period_ts"], e("yes_bid", "close"), e("yes_ask", "close"), float(c.get("volume") or 0)))
Q = pd.DataFrame(Q, columns=["t", "ts", "bid", "ask", "vol"]).join(l.o, on="t"); Q["k"] = ((pd.to_datetime(Q.ts, unit="s").astype("datetime64[ns]") - Q.o).dt.total_seconds() / 60).round().astype(int); print("markets with quotes", Q.t.nunique(), "of", len(l))
B = {"distance": ["z0"], "distance+past": ["z0", "r1", "r3", "r5", "r15", "r30", "r60", "r240"], "all": ["z0", "r1", "r3", "r5", "r15", "r30", "r60", "r240", "i1", "i5", "i15", "i60"]}
for k in (1, 2, 3, 5, 7, 10):
    f = table(k); f["m"] = f.c.dt.to_period("M"); q = Q[Q.k == k].drop_duplicates("t").set_index("t")
    for nm, cols in B.items():
        P = pd.Series(np.nan, f.index)
        for m in sorted(f.m.unique())[2:]: tr = f[f.m < m]; te = f.m == m; b = logit.fit(tr[cols], tr.yes, 5.); P[te] = logit.prob(b, f.loc[te, cols])
        y = f.yes[P.notna()]; x = P.dropna().clip(.002, .998); L = lambda u, v: -(v * np.log(u) + (1 - v) * np.log(1 - u)).mean(); j = q.join(x.rename("P"), how="inner").join(f[["yes", "c"]]); mid = ((j.bid + j.ask) / 2).clip(.002, .998); o = [f"min {k:2d} {nm:14s} loss {L(x, y):.4f} ({len(y)}); with quotes {len(j)}: model {L(j.P, j.yes):.4f} quote {L(mid, j.yes):.4f} mix {L((mid + j.P) / 2, j.yes):.4f}"]
        for ed in (.0, .02, .04):
            a = j[j.P - j.ask - fee(j.ask) > ed]; n = j[j.bid - j.P - fee(j.bid) > ed]; pl = pd.concat([a.yes - a.ask - fee(a.ask), n.bid - n.yes - fee(n.bid)]); o.append(f"{ed}: {len(pl)} {100 * pl.mean():+.1f}c t{pl.mean() / pl.std() * len(pl) ** .5:+.1f}" if len(pl) > 9 else "-")
        print(" | ".join(o))
    print("   weights", dict(zip(cols, b.round(2))))
