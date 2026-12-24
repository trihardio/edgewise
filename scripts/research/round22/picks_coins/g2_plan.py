"""The honest chance of each grade when the pick is traded with its printed plan: 7 days at most, stop at the level 1 week in 50 reaches, target at the level 1 week in 20 reaches.
Also: were the picks really given (paper trades, journal) better when this ranking agreed with them?"""
import json
import sys

from f1_book import *
from g1_grades import CUT

TAG = "_clean" if "clean" in sys.argv else ""
sc = np.load(H / "data/flowmix_score_clean.npy") if "flowmix" in sys.argv else np.load(H / f"data/blind_score{TAG}.npy") if "blind" in sys.argv else combined(COMBOS["flow+floww"], TOP[200])
yr = days.year.to_numpy()
rows, W = [], {}
R7 = np.load(H / "data/fwd.npz")["ret7"].astype(float)
MED = np.nanmedian(np.where(np.isfinite(sc), R7, np.nan), 1)
for s in (1, -1):
    p = sc if s > 0 else 1 - sc + 1e-9
    d, i = np.nonzero((p >= 0) & np.isfinite(SG) & np.isfinite(ENTRY) & (yr >= 2022)[:, None] & (np.arange(len(days)) < END)[:, None])
    S, G = level(d, i, s, "stop", .98), np.minimum(level(d, i, s, "target", .95), .95 if s < 0 else 99)
    w = walk(d, i, np.full(len(d), s), S, G, 7)
    t = pd.DataFrame(dict(d=d, i=i, beats=np.where(np.isfinite(R7[d, i]), s * (R7[d, i] - MED[d]) > 0, np.nan), p=p[d, i], S=S, G=G, net=w.net, why=w.why, ban=BAN[d, i])).dropna(subset=["net"])
    W[s] = t
    for g, (a, b) in CUT.items():
        x = t[(t.p >= a) & (t.p < b)]
        if s > 0:
            x = x[~x.ban] if g != "F" else x
        day = x.groupby("d").net.mean()
        m, tt, n = nw(day.to_numpy(), 7)
        v = x.net
        be = -v[v <= 0].mean() / (v[v > 0].mean() - v[v <= 0].mean())
        told = {y: (round(100 * float((x.net[yr[x.d] < y] > 0).mean())), round(100 * float((x.net[yr[x.d] == y] > 0).mean()))) for y in range(2023, 2027)}
        rows.append(dict(side="long" if s > 0 else "short", grade=g, a_day=round(len(x) / max(1, day.size), 1), beats=100 * x.beats.mean(), win=100 * (v > 0).mean(), need=100 * be, avg=100 * v.mean(), avg_win=100 * v[v > 0].mean(), avg_loss=100 * v[v <= 0].mean(), stop_hit=100 * (x.why == 1).mean(),
                         target_hit=100 * (x.why == 2).mean(), stop=100 * x.S.median(), target=100 * x.G.median(), R=(v / x.S).mean(), t=tt, worst=100 * v.min(), told_got=" ".join(f"{a}/{b}" for a, b in told.values()),
                         by_year=" ".join(f"{100 * v[yr[x.d] == y].mean():+.1f}" for y in range(2022, 2027))))
T = pd.DataFrame(rows).round(2)
pd.set_option("display.width", 260)
print(T.to_string(index=False))
T.to_json(H / ("data/chances_flowmix.json" if "flowmix" in sys.argv else f"data/chances_blind{TAG}.json"), orient="records")
# weeks: the A and B baskets, both sides
q = {(s, n): W[s][(W[s].p >= .94) & ~(W[s].ban & (s > 0))].groupby("d").net.mean() for s in (1, -1) for n in ("AB",)}
pair = ((q[(1, "AB")] + q[(-1, "AB")]) / 2).dropna()
print("A and B picks of one day, both sides, half the money each: made money", round(100 * float((pair > 0).mean()), 1), "% of", len(pair), "days; average", round(100 * float(pair.mean()), 2), "%, when it won", round(100 * float(pair[pair > 0].mean()), 2), "when it lost", round(100 * float(pair[pair <= 0].mean()), 2), "worst", round(100 * float(pair.min()), 1),
      "| long side alone", round(100 * float((q[(1, 'AB')] > 0).mean()), 1), "short side alone", round(100 * float((q[(-1, 'AB')] > 0).mean()), 1))
for n in (1, 3, 5, 10):
    a = pd.concat([W[s][(W[s].p >= .9) & ~(W[s].ban & (s > 0))].sort_values(["d", "p"], ascending=[True, False]).groupby("d").head(n).groupby("d").net.mean() for s in (1, -1)], axis=1).dropna().mean(axis=1)
    print(f"  best {n} a side: made money {100 * (a > 0).mean():.1f}% of weeks, average {100 * a.mean():+.2f}%, bad week (1 in 20) {100 * a.quantile(.05):.1f}%")
# the picks really given
name = lambda s: "binance:" + s.split(":")[1].removesuffix(".P")
g = pd.read_parquet(H / "data/given.parquet")
g["d"] = [days.get_indexer([x.floor("D") - pd.Timedelta(days=1)])[0] for x in g.opened]
g["key"] = [name(s) if s.startswith("BINANCE") else "bybit:" + s.split(":")[1].removesuffix(".P") for s in g.sym]
g["key"] = [k if k in keys else "binance:" + k.split(":")[1] for k in g.key]
g["p"] = [sc[d, keys.index(k)] if k in keys and d >= 0 else np.nan for d, k in zip(g.d, g.key)]
g["agree"] = np.where(g.side == "long", g.p, 1 - g.p)
print("paper trades", len(g), "with a rank", int(g.agree.notna().sum()))
print(g.dropna(subset=["agree"]).assign(b=pd.cut(g.agree, [-.01, 1 / 3, 2 / 3, 1.01], labels=["against", "middle", "with"])).groupby("b", observed=True).r.agg(["size", "mean", lambda v: 100 * (v > 0).mean()]).round(2).to_string())
jr = [json.loads(z) for z in open("data/screener/journal.jsonl", encoding="utf-8")]
o = []
for r in jr:
    if r["market"] != "crypto":
        continue
    k = name(r["symbol"])
    if k not in keys:
        o.append((r["symbol"], r["side"], None, None, None))
        continue
    c, pl, s = keys.index(k), r["plan"], 1 if r["side"] == "long" else -1
    f = np.load(H / "data/hourly.npy", mmap_mode="r")
    q0 = coins.iloc[c]
    x = np.asarray(f[q0.a:q0.b])
    a = (r["t"] - q0.t0) // 3600 + 1
    y = x[a:a + 4 * pl["max_bars"]]
    hs = (y[:, 2] <= pl["stop"]) if s > 0 else (y[:, 1] >= pl["stop"])
    ht = (y[:, 1] >= pl["targets"][0]) if s > 0 else (y[:, 2] <= pl["targets"][0])
    fs, ft = (z.argmax() if z.any() else 10 ** 6 for z in (hs, ht))
    e = y[0, 0]
    ex = pl["stop"] if fs <= ft and fs < 10 ** 6 else pl["targets"][0] if ft < 10 ** 6 else y[-1, 3]
    rr = (s * (ex / e - 1) - 2 * SIDE[c]) / (abs(pl["entry"] - pl["stop"]) / pl["entry"])
    d = days.get_loc(pd.Timestamp(r["t"], unit="s").floor("D")) - 1
    o.append((r["symbol"], r["side"], "stop" if fs <= ft and fs < 10 ** 6 else "target" if ft < 10 ** 6 else "time", round(float(rr), 2), (r["outcome"] or {}).get("r"), r["score"], round(float(sc[d, c] if s > 0 else 1 - sc[d, c]), 2)))
K = [x for x in o if len(x) == 7]
o = K
J = pd.DataFrame(o, columns=["sym", "side", "end", "R", "journal", "score", "agree"])
_j = J[J.journal.notna()]
print("same picks, journal says", round(float(_j.journal.astype(float).mean()), 2), "R, from the price at the scan after costs", round(float(_j.R.mean()), 2), "R, n", len(_j))
print("journal: 22 crypto picks of 23 November 19:46 UTC, one evening:", J.end.value_counts().to_dict(), "avg", round(float(J.R.mean()), 2), "R, won", int((J.R > 0).sum()), "| by side", J.groupby("side").R.agg(["size", "mean"]).round(2).to_dict("index"),
      "| the journal's own R agrees within 0.2 on", int(((J.R - J.journal.astype(float)).abs() < .2).sum()), "of", int(J.journal.notna().sum()), "| score against R", round(float(J.score.astype(float).corr(J.R)), 2), "| our rank against R", round(float(J.agree.astype(float).corr(J.R)), 2))
