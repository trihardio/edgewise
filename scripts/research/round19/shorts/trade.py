"""Trade-level tester for young-coin shorts: daily signals (known at 00:00 UTC), 1h path, real funding, fixed quantity."""
import ctypes, zlib
from base import *

class PS(ctypes.Structure):
    _fields_ = [(k, ctypes.c_double) for k in "tgt part_r part be_r trail hard".split()]+[("tstop", ctypes.c_int), ("stop_tf", ctypes.c_int), ("fee", ctypes.c_double), ("slip", ctypes.c_double), ("gap", ctypes.c_int)]
SO = ctypes.CDLL(str(HERE/"data/sim.so"))
DEF = dict(tgt=2., part_r=1., part=.5, be_r=1., trail=0., hard=3., tstop=60, stop_tf=1)

class Data:
    def __init__(self, npz="h1.npy", meta="h1_meta.csv"):
        self.A = np.load(HERE/"data"/npz, mmap_mode="r"); self.m = pd.read_csv(HERE/"data"/meta)
        self.coins = {}
        for r in self.m.itertuples():
            a = self.A[r.i0:r.i1]; hrs = a[:, 0].astype(np.int64)
            at = np.flatnonzero(hrs % 24 == 0)
            self.coins[r.key] = (a, dict(zip((hrs[at]//24).tolist(), at.tolist())), r.cls)

def run(D, sig, dist, k=1.0, fee=None, gap=0, late=0, xstop=0, **kw):
    """sig: bool frame day x coin (enter at that day's open); dist: stop distance as a fraction of the entry. Returns trades, marks."""
    p = {**DEF, **kw}; days = (sig.index.values.astype("datetime64[D]")).astype(int); T = []; M = []; n = 0
    for key in sig.columns[sig.to_numpy().any(axis=0)]:
        if key not in D.coins: continue
        a, at, cls = D.coins[key]; s = sig[key].to_numpy(); ds = dist[key].to_numpy()
        ei = [(at[d]+late, x) for d, x in zip(days[s], ds[s]) if d in at and np.isfinite(x)]
        if not ei: continue
        e = np.array([x[0] for x in ei], np.int32); dd = np.array([x[1] for x in ei], np.float64)
        ps = PS(p["tgt"], p["part_r"], p["part"], p["be_r"], p["trail"], p["hard"], p["tstop"], p["stop_tf"],
                k*(fee or (5e-4 if key.startswith("binance") else 5.5e-4)), k*lib.SLIP[cls], xstop)
        out = np.empty((len(e), 5)); mk = np.empty((len(a)//24*2+len(e)*3+10, 4)); nm = ctypes.c_int()
        f = lambda x: x.ctypes.data_as(ctypes.c_void_p)
        a = np.array(a, order="C")
        if gap:                                        # independent overlapping tranches, at least `gap` days apart
            oo, mm, c, lastd = [], [], 0, -10**9
            for q in range(len(e)):
                if e[q]-lastd < gap*24: continue
                lastd = int(e[q]); o1 = np.empty((1, 5)); e1 = e[q:q+1].copy(); d1 = dd[q:q+1].copy()
                if SO.run(f(a), len(a), f(e1), f(d1), 1, ctypes.byref(ps), f(o1), f(mk), ctypes.byref(nm), len(mk)):
                    z = mk[:nm.value].copy(); z[:, 0] = c+n; mm.append(z); oo.append(o1); c += 1
            if not c: continue
            out, mk = np.concatenate(oo), np.concatenate(mm)
        else:
            c = SO.run(f(a), len(a), f(e), f(dd), len(e), ctypes.byref(ps), f(out), f(mk), ctypes.byref(nm), len(mk))
            out, mk = out[:c], mk[:nm.value].copy(); mk[:, 0] += n
        dm = dict(zip(e.tolist(), dd.tolist()))
        for j in range(c):
            i0, i1 = int(out[j, 0]), int(out[j, 1])
            T.append((key, int(a[i0, 0]//24), int(a[i1, 0]//24), dm[i0], out[j, 2], out[j, 3], int(out[j, 4])))
        M.append(mk); n += c
    T = pd.DataFrame(T, columns="key d0 d1 dist R pnl why".split()); T["t"] = pd.to_datetime(T.d0, unit="D")
    return T, (np.concatenate(M) if M else np.empty((0, 4)))

def book(T, M, risk=.01, cap=.10, gross=1.5, hedge=None, hk=1.0, start="2020-01-01", end=None, order=0, coin=None, info=None):
    """Equity marked daily. Size at entry = equity x min(risk/dist, cap), as long as gross short stays under `gross`.
    hedge: daily return series net of funding, bought with the same dollars as the open short, re-set each day at 7 bps a side x hk."""
    if T.empty: return pd.Series(dtype=float)
    a = int(pd.Timestamp(start).timestamp()//86400); z = int(max(T.d1.max(), T.d0.max())) if end is None else int(pd.Timestamp(end).timestamp()//86400)
    by = {}
    for t, g in pd.DataFrame(M, columns="t d p x".split()).groupby("t"): by[int(t)] = dict(zip(g.d.astype(int), zip(g.p, g.x)))
    h = [zlib.crc32(f"{k}{order}".encode()) for k in T.key]; ent = {}
    for i in np.lexsort((h, T.d0)): ent.setdefault(int(T.d0[i]), []).append(int(i))
    key = T.key.to_numpy(); eq = 1.; op = {}; expo = {}; ret = []; hp = 0.; dist = T.dist.to_numpy(); d1 = T.d1.to_numpy()
    hed = None if hedge is None else dict(zip(hedge.index.tz_localize(None).values.astype("datetime64[D]").astype(int).tolist(), hedge.tolist()))
    for d in range(a, z+1):
        g = sum(expo.values())
        for i in ent.get(d, []):
            w = eq*min(risk/dist[i], cap)
            if coin and sum(expo[j] for j in expo if key[j] == key[i])+w > coin*eq: continue
            if g+w <= gross*eq: op[i] = w; expo[i] = w; g += w
        pnl = 0.
        if hed is not None:
            pnl += g*hed.get(d, 0.)-abs(g-hp)*7e-4*hk; hp = g
        for i in list(op):
            p, x = by[i].get(d, (0., expo[i]/op[i])); pnl += op[i]*p; expo[i] = op[i]*x
            if d >= d1[i]: del op[i], expo[i]
        if info is not None: info.append((d, g/eq, len(op)))
        r = pnl/eq; eq *= 1+r; ret.append(r)
    return pd.Series(ret, pd.date_range(start, periods=len(ret), freq="D"))

def summ(T, x, a=None):
    s = stat(x, a); tt = T if a is None else T[T.t >= a]
    w = tt.R[tt.R > 0].mean(); l = -tt.R[tt.R <= 0].mean()
    return dict(n=len(tt), R=round(tt.R.mean(), 3), win=round((tt.R > 0).mean()*100, 1), be=round(l/(l+w)*100, 1), cagr=round(s["cagr"], 1), sr=round(s["sr"], 2), dd=round(s["dd"], 1), yrs=years(x[a:] if a else x))
