"""Attention as a clock for indexes and commodities: weekly views of articles against their own past, long/flat and long/short, rolling choice of article and window.
Day D's views (to 19:00 UTC of D) are out before the open of D+1; the trade is at the open of the next session."""
from lib2 import *
o, c = (pd.read_parquet(ME / f"data/etf_{k}.parquet") for k in "oc"); d = c.index[c.index >= "2015-05-04"]; o, c = o.reindex(d), c.reindex(d); r = (o.shift(-1) / o - 1).fillna(0); cash = (o["BIL"].shift(-1) / o["BIL"] - 1).fillna(0)
a = pd.read_parquet(ME / "data/wiki_macro.parquet"); cal = pd.date_range("2015-05-02", d[-1]); V = a.pivot(index="d", columns="id", values="h").reindex(cal).fillna(0).astype(float); live = (V > 0).rolling(56).sum() >= 50
own = dict(GLD=["gold", "goldinv"], SLV=["silver"], CPER=["copper"], USO=["oil", "oilprice"], BNO=["oil", "oilprice"], UNG=["natgas"], URA=["uranium"], WEAT=["wheat"], CORN=["corn"], SOYB=["soy"], CANE=["sugar"], LIT=["lithium"], PPLT=["platinum"], PALL=["palladium"])
gen = [k for k in V if k not in sum(own.values(), []) + ["coffee", "cocoa", "cotton", "bitcoin", "crypto"]]; W = ((1, 28), (3, 28), (7, 28), (7, 56), (14, 90), (28, 182)); pos = np.searchsorted(cal, d); M = {}
for f, s in W:
    z = np.log((V.rolling(f).mean() + 1) / (V.rolling(s).mean() + 1)).where(live); z = z - z.rolling(364, min_periods=120).mean(); y = z.shift(1).iloc[pos]; y.index = d
    for t, arts in [(t, gen) for t in ("SPY", "QQQ", "TLT")] + list(own.items()):
        for k in arts:
            up = (y[k] > 0).astype(float).where(y[k].notna(), 0); dn = (y[k] <= 0).astype(float).where(y[k].notna(), 0)
            for sd, w in (("up", up), ("dn", dn)): M[f"{t}|{k} {f}/{s} {sd}"] = (w * r[t] + (1 - w) * cash - 5e-4 * w.diff().abs().fillna(0))["2016-01-01":]
D = pd.DataFrame(M); S = pd.Series({k: log("macro_clock", k, D[k], 252)["sr"] for k in D}); hold = {t: st(r[t]["2016-01-01":], 252)["sr"] for t in ("SPY", "QQQ", "TLT", *own)}
for t in ("SPY", "QQQ", "TLT", *own):
    s = S[[k for k in S.index if k.startswith(t + "|")]]; print(t, "hold", round(hold[t], 2), "median up", round(s[[k for k in s.index if k.endswith("up")]].median(), 2), "dn", round(s[[k for k in s.index if k.endswith("dn")]].median(), 2), "best", {k.split("|")[1]: round(v, 2) for k, v in s.sort_values(ascending=False).head(3).items()})
    x, nm = roll_pick(D[s.index], 2019, 252); show("  rolling " + t, x, 252); h = r[t][x.index[0]:]; show("  hold    " + t, h, 252)
# vote of all fear articles
fear = [k for k in "crash crash29 crash87 dotcom bubble econbubble recession depression bear gfc inflation unemp bankrun bankruptcy margin short vix fearindex default".split() if k in V]
for f, s in W:
    z = np.log((V[fear].rolling(f).mean() + 1) / (V[fear].rolling(s).mean() + 1)).mean(axis=1); q = z.rolling(364 * 2, min_periods=364).rank(pct=True); y = pd.Series(q.shift(1).to_numpy()[pos], d)
    for nm, w in (("fear high", y > .8), ("fear low", y < .2), ("fear mid", (y >= .2) & (y <= .8)), ("not high", y <= .8), ("not low", y >= .2)):
        w = w.astype(float); x = (w * r.SPY + (1 - w) * cash - 5e-4 * w.diff().abs().fillna(0))["2017-06-01":]; show(f"SPY {nm} {f}/{s} in {w.mean():.2f}", x, 252, "macro_fear")
