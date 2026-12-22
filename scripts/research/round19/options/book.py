"""All candidate option books as daily return series, 1x notional (0.5 per coin, split over open tranches), engine T (real trades) or M (model)."""
import itertools, sys, pickle
from teng import *
from cells import feats
def volindex(c):
    """DVOL at 08:00; before 2021-03-24 the 30-day at-the-money IV of the tape / 0.95 (the ratio measured where both exist)."""
    C = coin(c); v = pd.Series(C.dv, C.ix); o = pd.read_parquet(H / f"data/smile_{c}.parquet"); o = o[(o.kind == "m") & (o.tau.between(5, 75))]; r = {}
    for d, g in o.groupby("day"): g = g.sort_values("tau"); r[C.ix[d]] = np.interp(30, g.tau, g.a) * 100 / .95
    t = pd.Series(r).reindex(C.ix).ffill(limit=4); return v.fillna(t.rolling(3, min_periods=1).median().shift(1)), t   # the tape value of a day uses trades to 11:00, so it is lagged a day
def signals(c):
    C = coin(c); D = feats(c); v, t = volindex(c); D["vi"] = v; D["tape30"] = t
    for w in (90, 180, 365): D[f"p{w}"] = v.rolling(w, min_periods=60 if w == 90 else 90).rank(pct=True)
    D["vrp"] = v - D.rv30; D["dv7"] = v / v.shift(7) - 1; return D
def series(c, fridays, tenor, legs, hedge, eng="T", w=1.0, hold=None, hm=1.0, fm=1.0, tol=None):
    """Sum of daily pnl of one unit-notional tranche per Friday, scaled by 7/tenor so that total notional is about 1."""
    C = coin(c); r = np.zeros(len(C.ix)); n = 0; tol = tol if tol is not None else {7: 0, 14: 0}.get(tenor, 7)
    for i in fridays:
        T = pick(c, i, tenor, tol) if eng == "T" else tenor
        if T is None: continue
        x = (tpath if eng == "T" else path)(c, i, T, legs, hold if hold is None else min(hold, T), hedge, hm, fm)
        if x is None: continue
        r[i + 1:i + 1 + len(x)] += x * 7 / (hold or tenor) * w; n += 1
    return pd.Series(r, C.ix), n
HI = {"-STD": ("-STD", 0), "-STDh": ("-STD", 1), "IB": ("IB50/10", 0), "IBh": ("IB50/10", 1), "IC": ("IC30/10", 0), "-P25": ("-P25", 0), "-PS": ("-PS30/10", 0)}
def st(r, a=None, b=None):
    r = r[a:b]; e = (1 + r).cumprod(); y = len(r) / 365
    return dict(cagr=round(float(e.iloc[-1] ** (1 / y) - 1) * 100, 1), sh=round(float(r.mean() / (r.std() + 1e-12) * 365 ** .5), 2), dd=round(float((1 - e / e.cummax()).max()) * 100, 1), worst=round(float(r.min()) * 100, 1))
def yr(r): return " ".join(f"{y % 100}:{v:.0f}" for y, v in ((1 + r).groupby(r.index.year).prod() * 100 - 100).items())
if __name__ == "__main__":
    eng = sys.argv[1]; SG = {c: signals(c) for c in ("BTC", "ETH")}; pickle.dump(SG, open(H / "data/signals.pkl", "wb"))
    for q, w in ((.5, 365),):
        for nm, (s, h) in HI.items():
            for T in (7, 14, 28):
                tot = 0; cn = []
                for c in SG:
                    D = SG[c]; fr = np.where((D.index.dayofweek == 4) & (D[f"p{w}"] >= q))[0]; r, n = series(c, fr, T, STR[s], bool(h), eng); tot = tot + .5 * r; cn.append(n)
                r = tot[tot.ne(0).idxmax():]; print(f"{nm:6s}{T:3d} {str(cn):12s}", *(f"{k}={v}" for k, v in st(r).items()), "|", yr(r))
