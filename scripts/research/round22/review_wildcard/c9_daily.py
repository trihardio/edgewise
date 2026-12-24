"""Rebuilt daily returns of both claims, marked every hour and booked on the day they happen. The lab books a whole weekend on the Monday."""
import warnings; warnings.filterwarnings("ignore")
import c1_snapback as A
from panel import *
import c2_late as B, c6_gaps as G6
ix = A.ix; HERE = Path(__file__).parent; DAYS = pd.date_range("2026-03-28", "2026-12-21")
def book(steps, nm, f):
    """steps: list of (Series of hourly changes on the account at the start of the break). Compounds by break."""
    a, eq = 1., pd.Series(np.nan, ix)
    for v in steps:
        eq[v.index] = a*(1+v.cumsum()); a = eq[v.index[-1]]
    eq = eq.loc[steps[0].index[0]:].ffill(); d = eq.groupby(eq.index.tz_localize(None).floor("D")).last().reindex(DAYS).ffill().fillna(1.); r = d/d.shift(1, fill_value=1.)-1
    r.rename("ret").rename_axis("date").to_csv(HERE/f); n = len(r)
    wk = (1+r).resample("W-TUE").prod()-1; mo = (1+r).resample("ME").prod()-1
    print(f"{nm}: total {100*(d.iloc[-1]-1):.1f}% | a year {100*(d.iloc[-1]**(365.25/n)-1):.1f}% | daily Sharpe {r.mean()/r.std()*365.25**.5:.2f} | worst fall, every hour {100*(1-eq/eq.cummax().clip(lower=1)).max():.2f}%, by day {100*(1-d/d.cummax()).max():.2f}% | worst day {100*r.min():.2f}% | green days of those that move {100*(r[r != 0] > 0).mean():.0f}% (n {(r != 0).sum()}), weeks {100*(wk > 0).mean():.0f}%, months {100*(mo > 0).mean():.0f}% of {len(mo)}")
    print("   by month %", {str(k)[:7]: round(100*x, 1) for k, x in mo.items()}); return r
# claim 1, the lab's fill one hour after the reading, 4-day volume as in the live code
ALL = [s for s in A.sat if ix[s] >= pd.Timestamp("2026-02-14", tz="UTC") and s+43 < len(ix)]
T = A.entries(delay=1); T = T[T.s0.isin(ALL)]; W = A.weekly(T, A.CAND).reindex(ALL).fillna(0.); r, pk = A.roll_top3(W)
def steps1(picks):
    out = []
    for s in r.index:
        g = T[T.s0 == s]; end = min(s+max(picks(s)), len(ix)-1); v = np.zeros(end-s+1)
        for x in picks(s):
            te = min(s+x, len(ix)-1); i0, j, p, sd = (g[c].to_numpy() for c in ("i", "j", "p", "side")); prev = 0.
            for h in range(s, te+1):
                if len(g) == 0: break
                now = np.where(i0 <= h, sd*(A.OF[h, j]/p-1)-sd*(A.CF[h+1, j]-A.CF[np.minimum(i0+1, h+1), j])-.002, 0).sum()
                if h == te: now -= (.002*A.OF[h, j]/p).sum()
                v[h-s] += (now-prev)/300; prev = now
        out.append(pd.Series(v, ix[s:end+1]))
    return out
a = steps1(lambda s: pk[s]); assert np.allclose([x.sum() for x in a], r.to_numpy(), atol=1e-9); a = book(a, "claim 1, rolling exits", "returns_weekend_snapback_new_exits_rebuilt.csv")
book(steps1(lambda s: [47, 57, 62]), "   paper exits, same simulator", "data/c9_paper.csv")
# claim 2 with the lab's beta (21:00 to 21:00) and volume rule
B.beta = G6.beta21; src = open(HERE/"c2_late.py").read(); s2 = src.replace("(BO[i]/BO[ir]-1)/mo > .2", "(BO[i]/BO[ir]-1)/z > .2"); assert s2 != src
exec(compile(s2[s2.index("def run("):s2.index("GRID =")], "run", "exec"), B.__dict__)
R, ch = B.roll(B.grid(full=True)); tr = {g: dict(tuple(B.run(x=g[0], hs=g[1], he=g[2], filt=g[3], full=True)[1].groupby("brk"))) for g in {q for c in ch.values() for q in c}}; out = []
for b in R.index:
    s = B.at[pd.Timestamp(b, tz="UTC")-pd.Timedelta(hours=24)]; v = np.zeros(32)
    for g in ch[b]:
        t = tr[g].get(b)
        if t is None: continue
        e, x = s+g[1]+1, s+24+g[2]; j = [B.eq.index(q) for q in t.sym]; w, sd, p = (t[c].to_numpy() for c in ("w", "side", "p")); prev = 0.
        for h in range(e, x+1):
            now = (w*(sd*(B.OF[h, j]/p-1)-sd*(B.CF[h+1, j]-B.CF[e+1, j])-.002)).sum()-((w*.002*B.OF[h, j]/p).sum() if h == x else 0); v[h-s] += (now-prev)/5; prev = now
    out.append(pd.Series(v, ix[s:s+32]))
assert np.allclose([x.sum() for x in out], R.to_numpy(), atol=1e-9); b = book(out, "claim 2, rolling", "returns_weekend_snapback_2_rebuilt.csv")
print("correlation of the two, by day", round(a.corr(b), 2), "| by week", round(((1+a).resample("W-TUE").prod()-1).corr((1+b).resample("W-TUE").prod()-1), 2))
