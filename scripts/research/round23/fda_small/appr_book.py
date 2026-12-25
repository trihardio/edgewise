"""APPROVAL FADE. First 8-K (no 2.02) that names the brand within six days of FDA's approval; company $20m to 2bn, $1+; short at the first opening after acceptance (dead names without an opening: first close), XBI hedge, holds 5/10/21. Prints 2010-Oct 2019 (unseen when the rule was fixed) apart."""
from bad_news import *
def appr(types=("ORIG",)): e = pd.read_parquet(W / "e_appr.parquet"); e = e[(e.p >= 1) & (e.mc >= 2e7) & (e.mc < 2e9) & ~e.er & e.typ.isin(types) & (e.lag >= 0)].copy(); e["f2"] = [np.nanmax([a, FEE[min(int(k) + 1, T - 1), int(j)]]) for a, k, j in zip(e.fee, e.k, e.j)]; e = e.sort_values(["j", "k"]); e["since"] = e.k - e.groupby("j").k.shift(1); return e[~(e.since <= 5)]
CUT = int(np.searchsorted(days, np.datetime64("2019-11-01")))
def three(q, **kw): return avg({H: sim(q, H, **kw) for H in HOLD})
if __name__ == "__main__":
    hs = (1, 3, 5, 10, 21, 42, 60); a = appr(); print("events", len(a), "companies", a.j.nunique(), "first", days[a.k.min()])
    for nm, m in (("UNSEEN 2010-Oct 2019", a.k < CUT), ("seen Nov 2019-26", a.k >= CUT)):
        line(a[m], nm, hs)
        for lo, hi in ((2e7, 3e8), (3e8, 2e9)): line(a[m & (a.mc >= lo) & (a.mc < hi)], f"   cap {lo/1e6:.0f}-{hi/1e6:.0f}m", hs)
        line(a[m & (a.f2 < .5)], "   fee<50%", hs)
    q = a[a.f2 < .5]; show("approval fade", three(q), three(q, cost=2, borrow=2)); show("  no fee cap", three(a), three(a, cost=2, borrow=2)); show("  w 10%", three(q, w=.1)); show("  cap<300m", three(q[q.mc < 3e8])); show("  one session late", three(q.assign(op=0)))
    b = events(); b = b[b.f2 < .5]; u = pd.concat([b, q]).sort_values("ent"); show("bad news + approvals", three(u), three(u, cost=2, borrow=2)); show("bad news alone", three(b), three(b, cost=2, borrow=2)); r1, r2 = three(b)["ret"][D0:], three(q)["ret"][D0:]; print("correlation of the two", np.corrcoef(r1, r2)[0, 1].round(2), "overlap", len(set(zip(q.j, q.k)) & set(zip(b.j, b.k))))
    print(a.groupby("y")[["x5", "x21"]].mean().mul(100).round(1).assign(n=a.groupby("y").size()).T.to_string()); print("net a trade", (100 * three(q)["tr"].groupby(yr[three(q)["tr"].k]).net.mean()).round(1).to_dict())
    print(a.assign(d=days[a.k], sym=np.load(F19 / "meta.npz")["YS"][a.j])[["sym", "b", "d", "mc", "gap", "x5", "x21", "f2"]].sort_values("x21").iloc[np.r_[0:6, -5:0]].round(2).to_string())
