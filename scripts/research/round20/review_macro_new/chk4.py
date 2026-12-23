"""Variants of the reviewer's own book: real release days, first prints of gas storage, dead names, benchmarks, shifted signals."""
import sys, parts, book, roll
from roll import *
def line(n, W, legs, a="1998"):
    y = book_pnl(W, legs)[a:]; y2 = book_pnl(W, legs, 2)[a:]; s = stat(y); yr = y.groupby(y.index.year).sum(); print(f"{n:44s} {s['cagr']:5.1f} {s['sr']:5.2f} dd {s['dd']:4.1f} 2x {sr(y2):5.2f} nobest {sr(y[y.index.year != yr.idxmax()]):5.2f} 98-04 {sr(y[:'2004']):5.2f} 05-14 {sr(y['2005':'2014']):5.2f} 15+ {sr(y['2015':]):5.2f}", flush=True); return y
old = book.daily
def released(s, lag_days, limit=20):
    """Export report days as they were: shutdowns of 1995-96, 2013, 2018-19 and 2025, and the failed new system of August-September 2022."""
    if lag_days != 8: return old(s, lag_days, limit)
    w = s.index; d = pd.Series(w + pd.Timedelta(days=8), w)
    for a, b, t in (("1995-12-07", "1996-01-04", "1996-01-19"), ("2013-09-26", "2013-10-24", "2013-11-01"), ("2018-12-20", "2019-02-14", "2019-02-25"), ("2022-08-18", "2022-09-08", "2022-09-16"), ("2025-09-25", "2025-12-18", "2026-01-05")):
        d[(w >= a) & (w <= b)] = pd.Timestamp(t)
    s = pd.Series(s.to_numpy(), pd.DatetimeIndex(d.to_numpy())); s = s[~s.index.duplicated(keep="last")]; return s.reindex(DAYS.union(s.index)).ffill(limit=limit).reindex(DAYS)
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "variants":
        V, legs = versions(); P, _ = choose(V, legs); base = line("my base", combine(P, legs)[1], legs)
        book.daily = released; cf = crop_features(); V1 = {k: v for k, v in V.items() if k[0] != "crops"} | {("crops", k): size(f["1994":].reindex(DAYS)).reindex(DAYS).fillna(0) for k, f in cf.items()}; P1, _ = choose(V1, legs); line("export reports on their real release days", combine(P1, legs)[1], legs)
        cf = crop_features(cmap=CROP | {"WHEAT": "allwheat"}); V2 = {k: v for k, v in V.items() if k[0] != "crops"} | {("crops", k): size(f["1994":].reindex(DAYS)).reindex(DAYS).fillna(0) for k, f in cf.items()}; P2, _ = choose(V2, legs); line("all wheat for Chicago, as the lab", combine(P2, legs)[1], legs); book.daily = old
        for drop, n in (((), ""), (("us", "ca", "coal"), "no producer baskets"), (("us", "ca", "coal", "pipe", "user"), "gas future and utilities only")):
            if not drop: continue
            Vd = {k: v for k, v in V.items() if not (k[0] == "gas" and k[1].split("|")[1] in drop)}; Pd, _ = choose(Vd, legs); line("gas part: " + n, combine(Pd, legs)[1], legs); line("   that gas part alone", combine({"gas": Pd["gas"]}, legs)[1], legs, "2015")
        for one in P: line(one + " alone", combine({one: P[one]}, legs)[1], legs, str(FIRST[one])); line("book without " + one, combine({p: t for p, t in P.items() if p != one}, legs)[1], legs)
        Q, _ = choose(V, legs, first={"crops": 1998, "gas": 2015, "leads": 2010}, frac=1); line("no choosing: all positive versions", combine(Q, legs)[1], legs)
        # what it is made of
        R = R0.reindex(DAYS); L = list(CROP) + ["GAS_US", "CRUDE_W", "HEATOIL", "GASOILINE", "COPPER"]; vv = vol(R[L]); Z = {"long all": pd.DataFrame(1., DAYS, L)}
        for n in (63, 126, 252): Z[f"trend{n}"] = np.sign(R[L].fillna(0).rolling(n).sum())
        X = pd.DataFrame({k: run((s * .1 / vv).clip(-3, 3).fillna(0) / 13 ** .5) for k, s in Z.items()}); X["spy"] = legs["SPY"].fillna(0); d = pd.concat([base.rename("y"), X], axis=1).dropna()["1998":]
        A = np.c_[np.ones(len(d)), d[list(X)]]; co, *_ = np.linalg.lstsq(A, d.y, rcond=None); e = d.y - A @ co; m = e + co[0]; wk = m.resample("W").sum(); print("alpha a year %", round(co[0] * 25200, 2), "t (weekly, 13-week blocks)", round(wk.mean() / (wk.rolling(13).sum().dropna().std() / 13) * 1 * np.sqrt(len(wk) / 13), 2), "betas", dict(zip(X, co[1:].round(3))), "corr", d.corr().y.round(2).to_dict(), "bench Sharpe", {k: round(sr(X[k]["1998":]), 2) for k in X})
    if mode == "prints":
        e = pd.read_parquet(LD / "events.parquet"); q = e[e.event.str.contains("EIA Natural Gas Stocks", na=False)].copy(); q["v"] = q.actual.str.extract(r"(-?\d+\.?\d*)").astype(float)[0]; q["rel"] = pd.to_datetime(q.date).dt.tz_localize(None) if getattr(q.date.dtype, "tz", None) else pd.to_datetime(q.date)
        s = pd.read_parquet(LD / "ngs.parquet")["9"]; s.index = pd.to_datetime(s.index); c = s.diff(); wkend = q.rel.dt.normalize().apply(lambda d: d - pd.Timedelta(days=(d.dayofweek - 4) % 7 or 7)); p = pd.Series(q.v.to_numpy(), pd.DatetimeIndex(wkend)); p = p[~p.index.duplicated(keep="last")]
        j = pd.concat([p.rename("p"), c.rename("c")], axis=1).dropna(); dd = (j.p - j.c).abs(); print("weeks", len(j), "equal within 1 Bcf", round((dd <= 1).mean(), 3), "over 5", int((dd > 5).sum()), dd.nlargest(8).to_dict(), "release weekday", q.rel.dt.dayofweek.value_counts().to_dict())
    if mode == "luck":
        V, legs = versions(); rng = np.random.default_rng(int(sys.argv[2])); O = []; real_choose = []
        G = {p: [k for k in V if k[0] == p] for p in FIRST}; st0 = {"crops": "1994", "gas": "2012", "leads": "2007"}
        for i in range(int(sys.argv[3])):
            U = {}
            for p, ks in G.items():
                ix = DAYS[DAYS >= st0[p]]; s = int(rng.integers(260, len(ix) - 260))
                for k in ks:
                    v = V[k].loc[ix]; vv = vol(allret(list(v), legs)).loc[ix] ; risk = (v * vv).to_numpy()         # shift the signal, keep today's volatility sizing
                    U[k] = (pd.DataFrame(np.roll(risk, s, axis=0), ix, v.columns) / vv).replace([np.inf, -np.inf], 0).fillna(0).clip(-5, 5).reindex(DAYS).fillna(0)
            P, _ = choose(U, legs); y = book_pnl(combine(P, legs)[1], legs)["1998":]; O.append((sr(y), sr(y["2015":]))); print(i, np.round(O[-1], 2), flush=True)
        pd.DataFrame(O, columns=["all", "s15"]).to_csv(D / f"luck_{sys.argv[2]}.csv", index=False)
