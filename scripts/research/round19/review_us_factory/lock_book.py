"""90 versions, yearly top five, chained. Own simulator."""
import itertools, pickle, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from lock_own import days, hr, T, O
U = pickle.load(open(O / "lock_own.pkl", "rb"))
yr = days.astype("datetime64[Y]").astype(int) + 1970
VERS = list(itertools.product((20, 15, 10), (-1, 0, 3), ("big", "win", "both", "either", "all"), (2e6, 1e7)))

def cands(shift=0, late=0, sh_lag=True, volcap=True):
    rows = []
    for n, u in enumerate(U):
        p, lo, e = u["p"], u["lo"], u["e"] + shift; g = lambda t: p[t - lo] if 0 <= t - lo < len(p) else np.nan
        ff = pd.Series(p).ffill(limit=5).values; G = lambda t: ff[t - lo] if 0 <= t - lo < len(ff) else np.nan
        v = p[u["first"] - lo: max(e - 20 - lo, 0) + 1]; v = v[np.isfinite(v)]
        if len(v) < 15: continue
        sd = np.std(np.diff(np.log(v)))
        if sd <= .008: continue
        for b in (20, 15, 10):
            i = e - b + late; k = i - 1                              # filters use data to the prior close
            if i >= T or k <= u["first"] + 5: continue
            pk = G(k)
            while i < e - b + late + 3 and i < T - 1 and not np.isfinite(g(i)): i += 1   # dead names print only on days with fails: wait for a real price
            pi = g(i)
            if not (pk >= 5) or not np.isfinite(pi): continue
            q = np.searchsorted(u["sh"][0], days[k], side="right") - 1; mc = pk * u["sh"][1][q] if q >= 0 else np.nan
            d = u["dv"][max(k - 19 - lo, 0): k + 1 - lo]; dv20 = np.nanmean(d) if np.isfinite(d).sum() >= 10 else np.nan
            rows.append(dict(n=n, b=b, i=i, e=e + late, mc=mc, gain=pk / p[u["first"] - lo] - 1, dv=dv20, tk=u["tk"], src=u["src"]))
    return pd.DataFrame(rows)

def ok(C, flt, tv):
    big, win = C.mc >= 1e9, C.gain >= .3; f = {"big": big, "win": win, "both": big & win, "either": big | win, "all": big | ~big}[flt]
    return f & ((C.dv >= tv) | (C.dv.isna() & (C.mc >= 5e8)))

def sim(C, ver, bor=.25, cm=1., hedge=True, order=None, w=.25, slots=4, log=None):
    b, x, flt, tv = ver; Q = C[(C.b == b) & ok(C, flt, tv)].sort_values("i", kind="stable"); r = np.zeros(T); pos = []; j = 0; rows = list(Q.itertuples())
    if order is not None: order.shuffle(rows); rows.sort(key=lambda z: z.i)
    eq = 1.; cal = np.diff(days.astype(int), prepend=days[0].astype(int))
    if not rows: return r
    for t in range(rows[0].i, T):
        pnl = 0.
        for z in pos:
            px = z["p"][t - z["lo"]]; px = z["last"] if not np.isfinite(px) else px
            pnl += -z["ns"] * (px - z["last"]); h = z["nh"] * hr[t] if hedge else 0.; pnl += h; z["nh"] += h
            pnl -= z["ns"] * px * bor * cal[t] / 365; z["last"] = px; z["c"] += -0
            if t >= z["x"]:
                pnl -= z["ns"] * px * z["cs"] + (z["nh"] * .0005 * cm if hedge else 0); z["done"] = True
                if log is not None: log.append((z["tk"], days[z["i"]], days[t], px / z["p0"] - 1, z["h0"]))
        pos = [z for z in pos if not z.get("done")]; e0 = eq; eq += pnl
        while j < len(rows) and rows[j].i == t:
            z = rows[j]; j += 1
            if len(pos) >= slots: continue
            u = U[z.n]; p0 = u["p"][t - u["lo"]]; N = w * eq; cs = (.0008 if z.mc >= 1e9 else .002) * cm
            pos.append(dict(p=u["p"], lo=u["lo"], last=p0, p0=p0, ns=N / p0, nh=N if hedge else 0., x=min(z.e + x, T - 1), cs=cs, c=0, tk=z.tk, i=t, h0=0)); eq -= N * (cs + (.0005 * cm if hedge else 0))
        r[t] = eq / e0 - 1
        if eq <= 0: r[t] = -1; break
    return r

def st(r, m=None):
    x = r if m is None else r[m]; e = np.cumprod(1 + x); return round((e[-1] ** (252 / len(x)) - 1) * 100, 1), round(x.mean() / (x.std() + 1e-12) * 252 ** .5, 2), round((e / np.maximum.accumulate(np.r_[1, e])[1:] - 1).min() * 100, 1)

def chain(B, start=2014, top=5, vers=VERS, verbose=False):
    out = np.zeros(T); pk = {}
    for y in range(start, 2027):
        m = (yr >= 2011) & (yr < y); s = np.array([b[m].mean() / b[m].std() if b[m].std() > 0 else -9 for b in B]); q = np.argsort(-s)[:top]; pk[y] = [vers[k] for k in q]; out[yr == y] = np.mean([B[k][yr == y] for k in q], 0)
    m = yr >= start; Y = {y: round((np.prod(1 + out[yr == y]) - 1) * 100, 1) for y in range(start, 2027)}
    return st(out, m), Y, pk, out

if __name__ == "__main__":
    C = cands(); C.to_pickle(O / "cands.pkl"); print(len(C), "gain>=30 & big at b=15 by year", C[(C.b == 15) & ok(C, "both", 1e7)].groupby(yr[C[(C.b == 15) & ok(C, "both", 1e7)].i]).size().to_dict())
    B = [sim(C, v) for v in VERS]; pickle.dump(B, open(O / "B.pkl", "wb")); s, Y, pk, out = chain(B); print("BASE", s, Y); print(pk[2014], pk[2020], pk[2026])
    pd.DataFrame({"date": days[yr >= 2014], "ret": out[yr >= 2014].round(6)}).to_csv(O / "own_lock.csv", index=False)
    lab = pd.read_csv(O.parent.parent / "us_factory/returns_lockup_fade.csv", parse_dates=["date"]); lr = pd.Series(lab.ret.values, lab.date.values.astype("datetime64[D]")).reindex(days[yr >= 2014]); print("corr with lab", round(np.corrcoef(lr.fillna(0), out[yr >= 2014])[0, 1], 3))
    for n, kw in {"2x cost": dict(cm=2), "borrow 50": dict(bor=.5), "borrow 100": dict(bor=1.), "borrow 0": dict(bor=0), "no hedge": dict(hedge=False)}.items(): s, Y, *_ = chain([sim(C, v, **kw) for v in VERS]); print(n, s, Y)
    for k in range(4): g = np.random.default_rng(k); s, Y, *_ = chain([sim(C, v, order=g) for v in VERS]); print("random priority", k, s)
    for lt in (1, -1): C1 = cands(late=lt); print("shift trades", lt, chain([sim(C1, v) for v in VERS])[:2])
    for sf in (-60, -45): C1 = cands(shift=sf); print("fake expiry", sf, chain([sim(C1, v) for v in VERS])[:2])
