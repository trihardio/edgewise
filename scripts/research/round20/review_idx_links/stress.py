"""Stress on the fixed rule and the corrected chain: market and look-alike comparison (own, raw exchange closes 2020+), costs, bootstrap, leave-out, entry price."""
import glob
import numpy as np, pandas as pd
import rebuild as R
from rebuild import ME, RES, ROOT
T, _, S = pd.read_pickle(ME / "grid.pkl"); B = pd.read_pickle(ME / "books.pkl"); k = (False, 20.0, 1); t = T[k]; t = t[(t.why == "ok") & (t.buy >= "2015")].copy(); b = B[k]; b = b[b.buy >= "2015"].set_index("buy")
c = ["date", "code", "prev", "close", "volume", "value"]
o = pd.concat([pd.read_parquet(f, columns=c) for f in sorted(glob.glob(str(RES / "round18/idx_new/cache/ss_2*.parquet")))] + [pd.read_parquet(ROOT / "data/cache/brief/idx_official.parquet", columns=c)]); o["date"] = pd.to_datetime(o.date); o = o.drop_duplicates(["date", "code"], keep="last"); o = o[o.code.str.len() == 4]
P = {q: o.pivot(index="date", columns="code", values=q).astype("float64") for q in ("prev", "close", "volume", "value")}; C = P["close"].where(P["close"] > 0).ffill(); g = (C / P["prev"].where(P["prev"] > 0)).fillna(1); adv = P["value"].fillna(0).rolling(20).mean().shift(1); logp = np.log(g.where((g > .5) & (g < 1.6), 1)).cumsum()
rng = np.random.default_rng(1); rows = []; D = {}
for x in t[t.buy >= "2020-02-15"].itertuples():
    f = C.index.get_loc(x.buy); ok = (adv.iloc[f] >= 1e9) & (P["volume"].iloc[f] > 0) & (P["volume"].iloc[f + 1] > 0); big = ok & (adv.iloc[f] >= 20e9); n1 = g.iloc[f + 1] - 1; fall = logp.iloc[f] - logp.iloc[f - 15]
    out = set(t[t.buy == x.buy].code); cand = [z for z in ok.index[ok] if z not in out]; d = (fall[cand] - fall[x.code]).abs() / .05 + np.log(adv.iloc[f][cand] / x.adv).abs(); near = d.nsmallest(12).index; D[x.buy, x.code] = n1[near].to_numpy()
    rows.append((x.buy, x.code, x.gross, n1[big[big].index.difference(list(out))].mean(), n1[near].mean()))
z = pd.DataFrame(rows, columns=["buy", "code", "gross", "mkt", "near"]); r = z.groupby("buy")[["gross", "mkt", "near"]].mean(); ts = lambda v: v.mean() / v.std() * len(v) ** .5
print("2020-26 gross next session by review: deleted %+.2f%%, liquid market %+.2f%%, 12 look-alikes %+.2f%%; excess over look-alikes %+.2f%% t %.2f, reviews %d" % (*(100 * r.mean()), 100 * (r.gross - r.near).mean(), ts(r.gross - r.near), len(r)))
tw = [np.mean([np.mean([rng.choice(D[a, q]) for q in h.code]) for a, h in z.groupby("buy")]) for _ in range(2000)]; print("look-alike books, mean review gross: 95th %.2f%% max %.2f%% vs %.2f%%" % (100 * np.percentile(tw, 95), 100 * max(tw), 100 * r.gross.mean()))
X = pd.read_csv(RES / "round19/idx52w/data/jkse.csv", index_col=0, parse_dates=True).close; ix = {d: X.asof(s) / X.asof(d) - 1 for d, s in zip(b.index, b.sell)}; ix = pd.Series(ix); print("IHSG over the same nights, mean by review %+.2f%%; 2015-19 deleted net %+.2f%% (n %d)" % (100 * ix.mean(), 100 * t[t.buy < "2020"].groupby("buy").ret.mean().mean(), t[t.buy < "2020"].buy.nunique()))
m = t.groupby("buy").ret.mean(); print("trades %d reviews %d avg %+.2f%% median %+.2f%% win %.0f%% review t %.2f; no best 3 reviews %+.2f%%; drop 2026 t %.2f; drop 2020+2026 t %.2f" % (len(t), len(m), 100 * t.ret.mean(), 100 * t.ret.median(), 100 * (t.ret > 0).mean(), ts(m), 100 * m.sort_values()[:-3].mean(), ts(m[m.index < "2026"]), ts(m[(m.index < "2026") & (m.index.year != 2020)])))
print("fixed rule CAGR", R.stats(b.reset_index(), S)[0]["cagr"], "without 2026", round(((1 + b.ret[b.index < "2026"]).prod() ** (1 / 11) - 1) * 100, 2), "without best 3 reviews", round(((1 + b.ret.sort_values()[:-3]).prod() ** (1 / 12) - 1) * 100, 2))
for e in (.005, .01, .02): q = t.assign(ret=(1 + t.ret) / (1 + e) - 1).groupby("buy").ret.mean(); print(f"fill {100 * e:.1f}% worse: avg trade {100 * (((1 + t.ret) / (1 + e)) - 1).mean():+.2f}% t {ts(q):.2f}")
allt = {kk: ts(bb[bb.buy >= "2015"].m.dropna()) for kk, bb in B.items()}; print("best of 30 t", max(allt, key=allt.get), round(max(allt.values()), 2), "median version t", round(np.median(list(allt.values())), 2))
