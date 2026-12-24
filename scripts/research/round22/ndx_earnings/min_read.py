"""One row per stock-day from data/min2: prices at the entry minutes, the close, pre-market, the evening before. Each month is read once and kept in data/mr/<month>.parquet. All hedged returns use beta x QQQ over the same minutes."""
from lab import *
(D / "mr3").mkdir(exist_ok=True); sm = {s: i for i, s in enumerate(ys)}; BE = np.nan_to_num(np.array(np.load(D / "beta.npy", mmap_mode="r")), nan=1.); Rr = np.array(R); OO = np.array(O)
for f in sorted((D / "min3").glob("*.parquet")):
    p = D / "mr3" / f.name
    if p.exists(): continue
    m = pd.read_parquet(f); m["s"] = m.s.astype(str); m = m.sort_values(["t", "s", "k"], kind="stable").drop_duplicates(["t", "s", "k"]); K = ["t", "s"]; d = {}
    first = lambda a, b, c="open": m[m.k.between(a, b)].groupby(K)[c].first(); last_ = lambda a, b: m[m.k.between(a, b)].groupby(K).close.last()
    d["o30"] = first(570, 570); d["c30"] = first(570, 570, "close")
    for e, a, b in (("o31", 571, 575), ("o32", 572, 576), ("o35", 575, 579), ("o45", 585, 590), ("o60", 600, 605)): d[e] = first(a, b)
    d["cl"] = last_(950, 959); d["pm"] = last_(420, 564); d["npm"] = m[m.k.between(420, 564)].groupby(K).size(); g = m[m.k.between(420, 564)]; d["vpm"] = (g.close * g.volume).groupby([g.t, g.s]).sum(min_count=1); g = m[m.k.between(570, 574)]; d["v5"] = (g.close * g.volume).groupby([g.t, g.s]).sum(min_count=1)
    E = -1440; d["pc"] = last_(955 + E, 959 + E); d["ev"] = last_(960 + E, 1005 + E); d["evb"] = first(1006 + E, 1140 + E); g = m[m.k.between(1006 + E, 1140 + E)]; d["evk"] = g.groupby(K).k.first(); d["vev"] = (g.close * g.volume).groupby([g.t, g.s]).sum(min_count=1)
    x = pd.DataFrame(d).reset_index(); Q = x[x.s == "QQQ"].set_index("t"); x["q"] = x.s.map(sm); x = x[x.q.notna()].copy(); x["q"] = x.q.astype("i4"); t, q = x.t.values, x.q.values; be = BE[t - 1, q]; x["yerr"] = x.o30 / x.cl / OO[t, q] - 1; x["pc"] = x.pc.fillna(x.cl / (1 + pd.Series(Rr[t, q], index=x.index))); Q["pc"] = Q.pc.fillna(Q.cl / (1 + pd.Series(qqq, dtype=float).reindex(Q.index)))
    for c in ("o30", "o31", "o32", "o35", "o45", "o60", "pm", "ev", "evb"): h = Q[c].reindex(t).values; x["r_" + c] = x.cl / x[c] - 1 - be * (Q.cl.reindex(t).values / h - 1); x["g_" + c] = x[c] / x.pc - 1 - be * (h / Q.pc.reindex(t).values - 1)
    x["r_mid"] = x.cl / ((x.o30 + x.c30) / 2) - 1 - be * (Q.cl / ((Q.o30 + Q.c30) / 2) - 1).reindex(t).values; x["qmiss"] = Q.o31.reindex(t).isna().values
    x.drop(columns=["s"]).astype({c: "f4" for c in x.columns if x[c].dtype == "f8"}).to_parquet(p); print(f.stem, len(x), "days", x.t.nunique(), "Yahoo open off by 1%+", round((x.yerr.abs() > .01).mean(), 4), "QQQ missing", int(x.qmiss.sum()), flush=True)
