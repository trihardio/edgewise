"""Commodity Mix rebuilt from the description: six families, yearly choice from earlier years, equal average of families. `python w_mix.py [tag] [option]`"""
import sys, json, numpy as np, pandas as pd
from pathlib import Path
from sim import *; from w_full import full, M19, CUT; from w_panel import N
from goods import goods
H = Path(__file__).resolve().parent; LAB = H.parent / "picks_commodities"
def cot(ix):
    F = {}; late = [("2013-09-30", "2013-11-01"), ("2018-12-20", "2019-03-08"), ("2023-01-30", "2023-03-10"), ("2025-09-29", "2025-12-31")]; q = {}
    for c in N:
        f = LAB / f"data/cot/{c}.csv"
        if not f.exists(): continue
        d = pd.read_csv(f); d.index = pd.to_datetime(d.iloc[:, 0]); d = d.iloc[:, 1:].astype(float); d = d[~d.index.duplicated()]; oi = d.open_interest_all
        mm = (d.m_money_positions_long_all - d.m_money_positions_short_all) / oi; pr = (d.prod_merc_positions_short - d.prod_merc_positions_long) / oi; sm = (d.nonrept_positions_long_all - d.nonrept_positions_short_all) / oi
        q[c] = {"money managers level": mm, "money managers against 3 years": -(mm - mm.rolling(156, min_periods=100).mean()) / mm.rolling(156, min_periods=100).std(), "money managers change 4w": mm.diff(4), "money managers change 13w": mm.diff(13), "money managers fade 13w": -mm.diff(13),
                "producers short level": pr, "producers short year": pr.rolling(52, min_periods=40).mean(), "producers against 3 years": (pr - pr.rolling(156, min_periods=100).mean()) / pr.rolling(156, min_periods=100).std(), "small traders fade": -sm}
    from goods import put
    for k in next(iter(q.values())): F[k] = pd.DataFrame({c: put(q[c][k].dropna(), ix, 3, late) for c in q}).reindex(index=ix, columns=N)
    return F
SEC = dict(e="CRUDE_W HEATOIL GASOILINE GAS_US GASOIL", m="GOLD SILVER PLAT PALLAD COPPER", g="CORN WHEAT REDWHEAT SOYBEAN SOYMEAL SOYOIL OATIES RICE", s="COFFEE COCOA COTTON2 SUGAR11 OJ", l="LIVECOW LEANHOG FEEDCOW")
def grank(f): return pd.concat([rank(f[v.split()], 2) for v in SEC.values()], axis=1)[N]
def versions(r, fvn=None, ca=None, only=None):
    F = facts(r, None if fvn is None else r - fvn, ca); s = r.rolling(252, min_periods=200).std(); ok = r.notna().rolling(20).sum() > 5; V = {}
    own = {}
    for n in (21, 63, 126, 252): own[f"trend {n}"] = (F[f"trend {n}"] / (s * n ** .5)).clip(-2, 2) / 2
    own["trend 252 less 21"] = (F["trend 252 less 21"] / (s * 231 ** .5)).clip(-2, 2) / 2
    for k in ("average 20 100", "average 50 200"): own[k] = (F[k] / 6).clip(-2, 2) / 2
    for n in (63, 126, 252): own[f"channel {n}"] = F[f"channel {n}"]
    V["own trend"] = own; V["ranked trend"] = {k: rank(F[k]) for k in F if k.startswith(("trend 252", "near high", "channel 252", "average 50", "trend 126"))}
    V["value"] = {k: rank(F[k]) for k in F if k.startswith("value")}; C = cot(r.index); V["positions"] = {k: rank(f) for k, f in C.items()}; V["positions in groups"] = {k: grank(f) for k, f in C.items()}
    V["goods"] = goods(r.index, N); return {a: {k: f.where(ok & r.notna().rolling(5).max().eq(1)) for k, f in v.items()} for a, v in V.items() if only is None or a in only}
def era(ix, k=1.):
    m = pd.read_csv(M19 / "meta.csv").set_index("i").loc[N]; y = ix.year; e = np.where(y < 2000, 3., np.where(y < 2010, 2., 1.)); c = pd.DataFrame(np.outer(e, m.costbp / 1e4), ix, N); return c * k, pd.DataFrame(np.tile(m.ryr / 252, (len(ix), 1)), ix, N)
def choose(Y2, y, share=1 / 3, need=4):  # Y2: returns at 2x costs by version; choice for January of year y
    z = Y2[:f"{y - 1}-12-28"]; s = {k: sharpe(z[k].loc[z[k].ne(0).idxmax():]) for k in z if z[k].ne(0).any() and (z.index[-1] - z[k].ne(0).idxmax()).days >= need * 365.25 - 15}; s = {k: v for k, v in s.items() if v > 0}
    return sorted(s, key=s.get, reverse=True)[:int(np.ceil(len(Y2.columns) * share))]
def mix(V, r, cost, roll, start=1995, share=1 / 3, lag=1, k=1., Y=None):
    B, pick, Y2s = {}, {}, {}
    for a, v in V.items():
        W = {n: weights(f, r) for n, f in v.items()}; Y2 = Y[a] if Y else pd.DataFrame({n: run(scale(w, r), r, cost, roll, k=2.)[0].where(w.abs().sum(axis=1).cummax() > 0, 0) for n, w in W.items()}); Y2s[a] = Y2
        T = pd.DataFrame(0., r.index, r.columns)
        for y in range(start, r.index[-1].year + 1):
            c = choose(Y2, y, share); pick[(a, y)] = c
            if c: m = T.index.year == y; T[m] = sum(W[n][m] for n in c) / len(c)
        B[a] = scale(T, r)
    on = sum((b.abs().sum(axis=1) > 0).astype(float) for b in B.values()).replace(0, np.nan); X = scale(sum(B.values()).div(on, axis=0).fillna(0), r)
    out = {a: run(b, r, cost, roll, k=k, lag=lag)[0][f"{start}-01-05":] for a, b in B.items()}; y, t, P = run(X, r, cost, roll, k=k, lag=lag); return y[f"{start}-01-05":], t, X, B, pick, out, Y2s
def era_line(y): return " ".join(f"{n} {sharpe(y[a:b]):.2f}" for n, a, b in (("<00", "1995", "1999"), ("00s", "2000", "2009"), ("10-17", "2010", "2017"), ("18-24", "2018", "2024-03-28"), ("Apr24+", "2024-04", "2026")))
if __name__ == "__main__":
    tag = sys.argv[1] if len(sys.argv) > 1 else "base"; opt = dict(a.split("=") for a in sys.argv[2:])
    r, fvn, ca, _ = full(drop_fronts=opt.get("fronts") == "0", fee=opt.get("fee") == "1"); cost, roll = era(r.index); V = versions(r); print({a: len(v) for a, v in V.items()})
    y, t, X, B, pick, out, Y2 = mix(V, r, cost, roll); pd.to_pickle(dict(r=r, V=V, Y2=Y2, X=X, B=B, pick=pick, y=y, out=out), H / f"data/w_mix_{tag}.pkl"); s, yy = stats(y); print("MIX", s, "turn", round(t, 1), era_line(y)); print(yy)
    y2 = run(X, r, cost, roll, k=2.)[0][y.index[0]:]; print("2x", round(sharpe(y2), 2), "5 days later", round(sharpe(run(X, r, cost, roll, lag=5)[0][y.index[0]:]), 2))
    for a, z in out.items(): z = z[z.ne(0).idxmax():]; print(f"  {a:20s}", z.index[0].year, round(sharpe(z), 2), era_line(z), pick[(a, 2005)][:3], pick[(a, 2026)][:4])
    L = pd.read_csv(LAB / "returns_west_mix_no_curve.csv", index_col=0, parse_dates=True).ret; j = pd.concat([y, L], axis=1).dropna(); print("lab file", stats(L), era_line(L)); print("corr daily", round(j.corr().iloc[0, 1], 2), "by era", [round(j[a:b].corr().iloc[0, 1], 2) for a, b in (("1995", "2009"), ("2010", "2023"), ("2024-04", "2026"))])
