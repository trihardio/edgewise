"""SPAC floor book. Signal at one print, fill at the NEXT print (never the same one). ref = 10 dollars grown by T-bills since the first print.
Buy when price <= ref*(1+a), in K equal slots, cheapest first; sell at +u over ref, on a stop s under entry, or after `age` days alive."""
from spac import *
from cef import st, yrs
x = load(); cal = pd.DatetimeIndex(np.load(U / "meta.npz")["days"]); x["i"] = np.searchsorted(cal.values, x.d.values.astype("datetime64[ns]")) - 1     # a print dated s is the close before s
x = x[x.i >= 0].drop_duplicates(["cusip", "i"], keep="last")
import duckdb as _d
fr = _d.sql(f"select * from '{H.parents[1]}/round19/us_leverage/data/fred.parquet'").df(); tc = [c for c in fr.columns if "DTB3" in c.upper() or "TB3" in c.upper() or "DGS3MO" in c.upper()]; dc = [c for c in fr.columns if "date" in c.lower() or c.lower() in ("d", "index", "__index_level_0__")][0]
bill = pd.Series(fr[tc[0]].astype(float).values, pd.to_datetime(fr[dc])).dropna().reindex(cal, method="ffill").fillna(0) / 100; grow = np.cumprod(1 + bill.to_numpy() / 252); T = len(cal)
S = []
for cu, g in x.groupby("cusip"):
    i, p = g.i.to_numpy(), g.p.to_numpy(); ok = np.r_[True, np.abs(np.diff(np.log(p))) < 1.2]; i, p = i[ok], p[ok]
    if len(i) < 14: continue
    S.append((cu, i, p, 10 * grow[i] / grow[i[0]]))
def run(a, u, stop, K, age=900, cost=.0015, lev=1.0, skip=12, y0="2010-06-01", ret=False):
    B = [[] for _ in range(T)]; tr = []
    # each shell: entry prints and what the trade does if entered at print k (one trade at a time per shell, re-entry allowed)
    for n, (cu, i, p, ref) in enumerate(S):
        q = p / ref - 1
        for k in range(skip, len(i) - 1):
            if q[k] <= a and p[k] > 9.2: B[i[k + 1]].append((q[k], n, k + 1))
    slot = []; val = 1.0; cash = 1.0; out = np.zeros(T); nh = np.zeros(T); pos = {}
    px = {}
    for t in range(cal.searchsorted(pd.Timestamp(y0)), T):
        cash *= 1 + bill.iloc[t] / 252 if cash > 0 else 1 + (bill.iloc[t] + .015) / 252; v0 = val
        for n in list(pos):
            i, p, ref = S[n][1:]; sh, k, e, ex = pos[n]
            while k + 1 < len(i) and i[k + 1] <= t:
                k += 1
                if ex or k == len(i) - 1: cash += sh * p[k] * (1 - cost); del pos[n]; tr.append((n, e, p[k] / e - 1, t)); break
                ex = p[k] / ref[k] - 1 >= u or p[k] / e - 1 <= -stop or i[k] - i[0] > age
                pos[n] = [sh, k, e, ex]
        val = cash + sum(v[0] * S[n][2][v[1]] for n, v in pos.items())
        for q, n, k in sorted(B[t]):
            if len(pos) >= K * lev: break
            if n in pos: continue
            m = val / K; p = S[n][2][k]
            if cash - m < -(lev - 1) * val - 1e-9: break
            pos[n] = [m * (1 - cost) / p, k, p, False]; cash -= m
        val = cash + sum(v[0] * S[n][2][v[1]] for n, v in pos.items()); out[t] = val / v0 - 1; nh[t] = len(pos)
    r = pd.Series(out, cal)[y0:]; return (r, pd.DataFrame(tr, columns=["n", "e", "r", "t"]), pd.Series(nh, cal)[y0:]) if ret else r
if __name__ == "__main__":
    print(len(S), "shells; bills", tc[0], "a year %.2f%%" % (100 * bill.mean())); res = {}
    for a in (-.02, -.01, 0, .01):
        for u in (.05, .10, .2, .5):
            for stop in (.04, .5):
                r, tr, nh = run(a, u, stop, 25, ret=True); res[(a, u, stop)] = r; s = st(r)
                w = (1 + r).resample("W").prod() - 1
                print(f"a {a:5} sell +{u:.2f} stop {stop}: {s['cagr']:5.1f}% vol {s['vol']:4.1f} sr {s['sr']:.2f} (weekly {w.mean()/w.std()*52**.5:.2f}) dd {s['dd']:4.1f} trades {len(tr):4} avg {100*tr.r.mean():5.2f}% win {100*(tr.r>0).mean():.0f} held {nh.mean():.0f}", flush=True)
    pd.to_pickle(pd.DataFrame(res), D / "spac_grid.pkl"); b = max(res, key=lambda k: res[k].mean() / res[k].std()); print(b, yrs(res[b]))
