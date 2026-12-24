"""The picks earn +4% a day-pick but only +2% a stock-month: a name that stays on the list is counted again and again. So: what does a name earn when it is NEW on the list, and when it has been there?
   persist.py first   new names against names seen in the last 20 sessions, app and new rank
   persist.py grid    accounts (20 names, no repeats) of rank forms x smoothing of the rank over 1, 5, 10, 20 sessions x hold x breadth gate -> data/persist.npz
   persist.py roll    the version chosen each January by the account's earlier years only (Sharpe), 2016 to 2026 -> persist.csv, returns_*.csv"""
import sys; what = sys.argv[1]; sys.argv = ["final.py", "order"]
from final import *
import itertools
FORMS = {"six 5%": (SIX, .95), "six 2.5%": (SIX, .975), "six 10%": (SIX, .9), "six mean": (SIX, None), "n+v 2.5%": (["n", "v"], .975), "learned 5%": (SIX[2:], .95), "n+v+ret 5%": (["n", "v", "ret"], .95), "calm strength": (None, None)}
SM = (1, 5, 10, 20); HOLD = (20, 40); GT = ("none", "b40"); V = list(itertools.product(FORMS, SM, HOLD, GT))
def form(n):
    ks, c = FORMS[n]
    if ks is None: return np.where(L, M["c"], np.nan)
    return six(c, ks)[1] if c else np.where(L & np.isfinite(SC["ret"]), sum(nz(M["v"] if q == "v" else SC[q]) for q in ks) / len(ks), np.nan)
def smooth(s, w): return s if w == 1 else np.where(np.isfinite(s) & L, pd.DataFrame(nz(s)).rolling(w, min_periods=1).mean().to_numpy("float32"), np.nan)
def seen(o, w=20):
    """True where the name was already among the three in one of the last w sessions."""
    b = np.zeros((len(o), N + 1), "float32"); np.put_along_axis(b, np.where(o < 0, N, o), 1., 1); b[:, N] = 0; c = pd.DataFrame(b).rolling(w, min_periods=1).sum().shift(1).fillna(0).to_numpy(); return np.take_along_axis(c, np.maximum(o, 0), 1) > 0
if what == "first":
    s0 = form("six 5%")
    for n, o, y0 in [("app", APP, 2013), ("new, shipped form", top(NEW, L), 2013), ("new, rolling choice", np.load(D / "rolling_lean_30.npy"), 2015)] + [(f"six 5%, mean of {w} sessions", top(smooth(s0, w), L), 2013) for w in SM[1:]]:
        k = YR >= y0; z = seen(o)
        for t, m in (("new on the list", ~z), ("seen in the last 20", z)):
            q = np.where(m, o, -1)[k]; a = []
            for h in HS: x = np.take_along_axis(M[f"f{h}"][k], np.maximum(q, 0), 1); g = (q >= 0) & np.isfinite(x); a.append(f"h{h} {100 * x[g].mean():+.2f} up {100 * (x[g] > 0).mean():.0f}%")
            u = pd.Series(np.where(g, x, np.nan).ravel()).groupby(np.repeat(MO[k], 3)).mean().dropna(); print(f"{n:32} {t:20} n {int(g.sum()):5} | " + " | ".join(a) + f" | t {u.mean() / u.std() * len(u) ** .5:.1f}", flush=True)
elif what != "none": import book as K
if what == "grid":
    R = []
    for f, w in itertools.product(FORMS, SM):
        o = top(smooth(form(f), w), L)
        for h, g in itertools.product(HOLD, GT): R.append(K.run(np.where((M["breadth"] >= .4)[:, None], o, -1) if g == "b40" else o, h, 1 / 20, start=2013, skip=True)); s = K.stat(R[-1]); print(f"{f:14} w{w:<3} h{h} {g:5} a year {s['cagr']:6.1f} sharpe {s['sharpe']:.2f} dd {s['dd']:.0f} exbest {s['exbest']:.1f} inv {s['inv']:.0f}", flush=True)
    np.savez(D / "persist.npz", r=np.stack([x.to_numpy("float32") for x in R]), inv=np.array([x.attrs["inv"] for x in R]), days=R[0].index.values.astype("datetime64[D]"))
if what == "roll":
    z = np.load(D / "persist.npz"); r, inv, dd = z["r"], z["inv"], pd.DatetimeIndex(z["days"]); y = dd.year.to_numpy(); rows = []
    sets = {"all versions": list(range(len(V))), "without calm strength": [q for q, v in enumerate(V) if v[0] != "calm strength"], "hold 20, no gate": [q for q, v in enumerate(V) if v[2] == 20 and v[3] == "none" and v[0] != "calm strength"]}
    for sn, ids in sets.items():
        ids = np.array(ids)
        for k in (1, 5, 15):
            a = np.zeros(len(dd), "float32"); old = set(); ch = {}
            for Y in range(2016, 2027):
                p = y < Y; s = r[ids][:, p]; b = ids[np.argsort(-(s.mean(1) / s.std(1)))[:k]]; q = np.flatnonzero(y == Y); a[q] = r[b][:, q].mean(0); new = len(set(b) - old) / k; a[q[0]] -= new * inv[b].mean() * .016 * (1 if old else .5); old = set(b); ch[Y] = V[b[0]]    # a changed version is sold and bought again: 1.6% with ticks
            x = pd.Series(a, dd)[dd.year >= 2016]; x.attrs["inv"] = float(inv[b].mean()); s = K.show(f"{sn}, best {k}", x); rows.append(dict(name=f"{sn}, best {k}", **s))
            if k == 15: x.rename("ret").rename_axis("date").to_csv(D / f"chain_{sn.split(',')[0].replace(' ', '_')}_{k}.csv")
            if k == 1: print("  chosen", {Y: "/".join(map(str, v)) for Y, v in ch.items()})
    pd.DataFrame(rows).to_csv(ME / "persist.csv", index=False)
