"""Walk-forward trees on earnings releases (ern.parquet): what the filing said and did, price state, both. Tails of the forecast, 21 and 63 sessions v IWM, fill at the open after day 0."""
from base import *
import gbm
e = pd.read_parquet(W / "ern.parquet"); e["z63"] = (e.g63 / (e.sd60 * 8)).clip(-3, 3); e["z21"] = (e.g21 / (e.sd60 * 4.6)).clip(-3, 3)
TXT = [c for c in e.columns if c.startswith("p_") or (c[0] == "i" and c[1:2].isdigit())] + ["hr", "dow", "dsince", "yoy", "ni", "db", "dn", "late"]; RE = ["re", "rz", "rv"]; PR = ["mc", "p", "sd60", "m5", "m21", "m126", "m252", "hi52", "dv20"]
res = {}
for lab, C, tg, h in (("text+reaction", TXT + RE, "z63", 63), ("price", PR + RE, "z63", 63), ("all", TXT + RE + PR, "z63", 63), ("all raw", TXT + RE + PR, "x63", 63), ("all 21", TXT + RE + PR, "z21", 21)):
    X = e[C].values.astype("f4"); y = e[tg].clip(-1, 3).values.astype("f4") if tg[0] == "x" else e[tg].values.astype("f4"); s = np.full(len(e), np.nan)
    for Y in range(2014, 2027):
        c = int(np.searchsorted(days, np.datetime64(f"{Y}-01-01"))); tr = np.flatnonzero((e.k.values + h + 1 < c) & np.isfinite(y)); te = np.flatnonzero(e.y.values == Y); b, E = gbm.bins(X[tr]); q = gbm.bins(X[te], E)[0]; s[te] = sum(gbm.predict(q, gbm.fit(b, y[tr], ntree=120, lr=.05, minleaf=250, seed=z)) for z in (1, 2, 3)) / 3
    e["s_" + lab] = s; q = e[["y"]].assign(s=s).groupby("y").s.rank(pct=True)
    for a, b in ((0, .02), (.02, .1), (.9, .98), (.98, 1)):
        m = (q > a) & (q <= b); print(f"{lab:14s} {a:.2f}-{b:.2f} n {m.sum():5d}", " ".join("%d: %.2f(%.1f)" % (H_, 100 * (u := tstat(e[f"x{H_}"][m], e.k[m]))[0], u[1]) for H_ in (5, 21, 63)), "|", " ".join("%s:%.0f" % (str(Y)[2:], 100 * e.x63[m & (e.y == Y)].clip(-1, 3).mean()) for Y in range(2014, 2027)), flush=True)
e.to_parquet(W / "ern_s.parquet")
