"""The filing rulebook: each January keep the event types that earlier years proved (closed trades only), short every fresh event of the year, IWM hedge, model borrow fee. Trades 2014 on. Prints settings side by side and saves daily returns."""
from book import *
from pbook import feemat
import sys
def events():
    e = pd.read_parquet(W / "lib_e.parquet", columns=["o", "j", "k", "ent", "y", "x63", "a63", "fee", "mc", "sd60", "age"]).set_index("o"); t = pd.read_parquet(W / "lib_t.parquet"); t = t[t.since > 21]
    dead = LAST[e.j.values] < e.ent.values + 63; e["a"] = np.where(dead, e.x63, e.a63).clip(-1, 3); return e, t   # a stock that ends inside the hold is judged against IWM up to its end
def rules(e, t, Y, tmin, mmin, nmin=150, side=-1):
    c = int(np.searchsorted(days, np.datetime64(f"{Y}-01-01"))); z = e[(e.k + 64 < c)]; q = t[t.o.isin(z.index)]; a = z.a.reindex(q.o.values).values; k = z.k.reindex(q.o.values).values; o = []
    for ty, ix in q.groupby("ty").indices.items():
        if len(ix) < nmin: continue
        m, s, n, d = tstat(a[ix], k[ix])
        if side * m > mmin and side * s > tmin: o.append(ty)
    return o
def picks(e, t, tmin, mmin, side=-1, y0=2014, show=False):
    P_ = []
    for Y in range(y0, 2027):
        r = rules(e, t, Y, tmin, mmin, side=side); z = t[t.ty.isin(r)].o.unique(); z = e.loc[z]; P_.append(z[z.y == Y])
        if show: print(Y, len(r), "types,", len(P_[-1]), "events, a63 %.1f%%" % (100 * P_[-1].a.mean()), "|", "; ".join(x.replace("8-K ", "") for x in r)[:230], flush=True)
    return pd.concat(P_)
if __name__ == "__main__":
    e, t = events(); FE = feemat(); Z = {}
    for tm, mm in ((3, .02), (4, .02), (3, .03), (5, .025)):
        p = picks(e, t, tm, mm, show=(tm, mm) == (4, .02)); a0 = int(np.searchsorted(days, np.datetime64("2014-01-01")))
        for H_ in (42, 63, 126):
            S = run(wants(p.j.values, p.k.values, H_), -1, cap=.04, fee=FE, a0=a0); print(stats(S["ret"], S["t"], f"t{tm} m{mm} H{H_}")[0], f"| n {S['n'].mean():.0f} g {S['gross'].mean():.2f} b {25200 * S['borrow'].mean():.1f}% to {252 * S['turn'].mean():.0f}", flush=True); Z[f"{tm}|{mm}|{H_}"] = S["ret"]
    np.savez(W / "rulebook.npz", **Z)
