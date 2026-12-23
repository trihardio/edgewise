"""Yearly type choice and the daily book, own code. run(E, pick, hold) -> daily returns, trades"""
import numpy as np, pandas as pd, sys, re
from pathlib import Path
HH = Path(__file__).parent / "data"; z = np.load(HH / "p.npz"); days = z["days"].astype("datetime64[D]"); T = len(days); yr = days.astype("datetime64[Y]").astype(int) + 1970
R0, O, P, LAST, SRC = (z[k] for k in ("R", "O", "P", "LAST", "SRC")); FEE = np.load(HH / "fee.npy", mmap_mode="r")
import duckdb
U = Path(__file__).parents[2] / "round19/us_factory/data"
def etf(s):
    y = duckdb.sql(f"select d::date d,o,c from '{U}/yh.parquet' where sym='{s}' and d>='2009-11-20' order by d").df().drop_duplicates("d").set_index("d")
    dv = duckdb.sql(f"select report_date::date d, sum(amount::double) a from '{U}/defeatbeta/data/US/stock_dividend_events.parquet' where symbol='{s}' group by 1").df().set_index("d").a
    r = (y.c + dv.reindex(y.index).fillna(0)) / y.c.shift(1) - 1; ix = pd.DatetimeIndex(days); y.index = pd.DatetimeIndex(y.index); r.index = y.index
    return r.reindex(ix).fillna(0).values, (y.c / y.o - 1).reindex(ix).fillna(0).values
IW, IWoc = etf("IWM")
BARS = [(2.5, .02), (2.5, .03), (3, .02), (3, .03), (3.5, .02), (2, .03), (2, .04)]; HOLDS = (42, 63, 84); Y0 = {y: int(np.searchsorted(yr, y)) for y in range(2010, 2028)}
def load():
    m = pd.read_parquet(HH / "meas.parquet"); e = pd.read_parquet(HH / "ev.parquet"); e = e[(e.since > 21) & ~e.ty.str.startswith("x")]
    m = m[(m.fee < 3) & (m.st >= 0)]; return e.merge(m, on=["i", "k"])
def choose(E, h=63, mult=1, fee_mult=1, names=None):
    """{(bar, year): types}: closed cases only, exit before the first session of the year"""
    E = E if names is None else E[E.ty.isin(names)]
    x = -(E[f"r{h}"] - E[f"g{h}"]) - fee_mult * E.fee / 100 * h / 252 - 2 * mult * E.cost; d = pd.DataFrame(dict(ty=E.ty, w=E.k // 5, k=E.k, x=x)).dropna(); pick = {}; info = {}
    for y in range(2015, 2028):
        c = d[d.k + h - 1 < Y0.get(y, T) if y < 2027 else d.k + h - 1 < T]; g = c.groupby("ty").x; mu, n = g.mean(), g.size()
        c = c.assign(e=c.x - c.ty.map(mu)); s = c.groupby(["ty", "w"]).e.sum(); se = np.sqrt((s ** 2).groupby("ty").sum()) / n; t = mu / se; info[y] = pd.DataFrame(dict(mu=mu, n=n, t=t))
        for b in BARS: pick[(b, y)] = set(mu.index[(n >= 100) & (t >= b[0]) & (mu >= b[1])])
    return pick, info
def run(E, pick, bar, hold, y0=2015, y1=2026, risk=.0008, cap=.05, gcap=1.0, cm=1, fm=1, late=0, ban=None, hedge=True, feefn=None, big=.8, cost_iwm=.0005):
    S = E[["i", "k", "ty"]].copy(); S["y"] = yr[S.k.values]; S = pd.concat([S[(S.y == y) & S.ty.isin(pick[(bar, y)])] for y in range(y0, y1 + 1)])[["i", "k"]].drop_duplicates()
    S = S.merge(E.drop_duplicates(["i", "k"])[["i", "k", "sd", "cost", "fee"]], on=["i", "k"])
    if ban is not None: S = S[~ban(S.i.values, S.k.values)]
    by = {k: g for k, g in S.groupby(S.k + late)}; a, b = Y0[y0], Y0.get(y1 + 1, T); pos = {}; eq = 1.0; ret = np.zeros(T); gross = np.zeros(T); tr = []; hed = 0.0
    def shut(i, t, px=True):
        p = pos.pop(i); c = p["v"] * p["c"] * cm; tr.append((i, p["k"], t, p["w0"], p["pnl"] - c, p["fee"], p["hp"])); return c
    for t in range(a, b):
        pnl = 0.0; e0 = eq
        for i in list(pos):
            p = pos[i]; r = float(R0[t, i]); r = 0.0 if r < -big else min(r, 5.0)
            if t > LAST[i]: pnl -= shut(i, t - 1) * 0; continue
            f = p["v"] * (p["fee"] * fm / 100 + (.015 if SRC[i] == 0 else 0)) / 252; d = -p["v"] * r - f; p["pnl"] += d; p["hp"] += p["v"] * IW[t]; p["v"] *= 1 + r; pnl += d
        pnl += hed * IW[t]
        new = by.get(t); nw = []
        if new is not None:
            for i, sd, c, f in zip(new.i.values, new.sd.values, new.cost.values, new.fee.values):
                if i in pos: pos[i]["x"] = t + hold - 1; continue
                if t > LAST[i] or not np.isfinite(sd) or sd <= 0: continue
                if SRC[i] == 1:
                    if not (np.isfinite(O[t, i]) and .3 < O[t, i] < 3): continue
                    oc = 1 / float(O[t, i]) - 1
                else:
                    if not np.isfinite(P[t, i]): continue   # no print, no fill
                    oc = 0.0
                nw.append((i, min(risk / sd, cap), c, f, oc))
        gr = sum(p["v"] for p in pos.values()) / eq; want = sum(n[1] for n in nw); sc = 1.0 if want == 0 else min(1.0, max(0.0, gcap - gr) / want)
        for i, w, c, f, oc in nw:
            if sc * w < 1e-4: continue
            v = w * sc * e0; pn = -v * oc - v * c * cm - v * f * fm / 100 / 252; pos[i] = dict(v=v * (1 + oc), c=c, fee=f, x=t + hold - 1, w0=w * sc, v0=v, pnl=pn, k=t, hp=v * (IWoc[t] if SRC[i] else 0)); pnl += pn + (v * IWoc[t] if hedge and SRC[i] else 0)
        for i in list(pos):
            p = pos[i]
            if t >= p["x"] or t >= LAST[i]: pnl -= shut(i, t)
            elif p["v"] > 2 * p["v0"]: c = (p["v"] - p["v0"]) * p["c"] * cm; p["pnl"] -= c; pnl -= c; p["v"] = p["v0"]
        nh = sum(p["v"] for p in pos.values()) if hedge else 0.0; pnl -= abs(nh - hed * (1 + IW[t])) * cost_iwm * cm; hed = nh; eq = e0 + pnl; ret[t] = eq / e0 - 1; gross[t] = nh / eq if hedge else sum(p["v"] for p in pos.values()) / eq
    return ret, gross, pd.DataFrame(tr, columns=["i", "k", "x", "w", "pnl", "fee", "hp"])
def stats(r):
    r = np.asarray(r); c = np.cumprod(1 + r); return dict(cagr=round(100 * (c[-1] ** (252 / len(r)) - 1), 2), sharpe=round(r.mean() / r.std() * 252 ** .5, 2), dd=round(100 * (1 - c / np.maximum.accumulate(np.r_[1, c])[1:]).max(), 1))
def years(r): return " ".join(f"{y} {100 * (np.prod(1 + r[yr == y]) - 1):.1f}" for y in range(2015, 2027))
def chain(B):
    """B {(bar, hold): ret}: 2015-16 mean of all, then each January the setting with the best earlier Sharpe"""
    out = np.zeros(T); m = np.mean(list(B.values()), 0); w = (yr == 2015) | (yr == 2016); out[w] = m[w]; ch = {}
    for y in range(2017, 2027):
        p = (yr >= 2015) & (yr < y); best = max(B, key=lambda s: B[s][p].mean() / (B[s][p].std() + 1e-12)); ch[y] = best; out[yr == y] = B[best][yr == y]
    return out, ch
