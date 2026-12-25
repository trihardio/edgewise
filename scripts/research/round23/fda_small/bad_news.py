"""BAD NEWS SHORT. Drug company (SIC 2833-2836, 8731), $20m to 2bn and $1+ the evening before, $0.3m+ a day, an 8-K with item 8.01 or 7.01 and none of 2.02, 1.01, 3.02 accepted since the last close, opening at least 10/15/20/30% lower at $1 or more, model fee under 50% a year.
Short at that opening (or at that day's close), 5% of the account a name, the same amount of XBI bought, covered at the close of session 5, 10 or 21. All 24 versions share one account equally."""
from book import *
def events():
    d = pd.read_parquet(W / "e_gd.parquet"); d = d[(d.p >= 1) & (d.mc >= 2e7) & (d.mc < 2e9) & (d.gap > -3) & (d.op == 1)].copy(); I = d["items"]; d = d[I.str.contains("8.01|7.01") & ~I.str.contains("2.02|3.02|1.01")]; d["pa"] = d.p * np.exp(d.gap)
    d["f2"] = [np.nanmax([a, FEE[min(int(k) + 1, T - 1), int(j)]]) for a, k, j in zip(d.fee, d.k, d.j)]; d = d[(d.pa >= 1) & (d.dv > 3e5) & (d.gap < np.log(.9))]; r = np.full(len(d), np.nan); return d.reset_index(drop=True)
THR = (.9, .85, .8, .7); HOLD = (5, 10, 21)
def versions(d, w=.05, fc=.5, modes=("open", "close"), **kw):
    o = {}
    for x in THR:
        for H in HOLD:
            q = d[(d.gap < np.log(x)) & (d.f2 < fc)]
            for m in modes: o[(x, H, m)] = sim(q if m == "open" else q.assign(op=0), H, -1, w, **kw)
    return o
def avg(V, sel=None): k = [a for a in V if sel is None or sel(a)]; return dict(ret=np.mean([V[a]["ret"] for a in k], 0), g=np.mean([V[a]["g"] for a in k], 0), n=np.mean([V[a]["n"] for a in k], 0), tr=pd.concat([V[a]["tr"] for a in k]))
if __name__ == "__main__":
    d = events(); V = versions(d); C = versions(d, cost=2, borrow=2); print("events", len(d), "with fee under 50%", (d.f2 < .5).sum(), "days", d[d.f2 < .5].k.nunique(), "companies", d[d.f2 < .5].j.nunique())
    for nm, s in (("all 24", None), ("opening", lambda a: a[2] == "open"), ("first close", lambda a: a[2] == "close"), ("hold 5", lambda a: a[1] == 5), ("hold 10", lambda a: a[1] == 10), ("hold 21", lambda a: a[1] == 21), ("10%", lambda a: a[0] == .9), ("30%", lambda a: a[0] == .7)): show(nm, avg(V, s), avg(C, s))
    show("no hedge", avg(versions(d, hedge=None))); show("IWM hedge", avg(versions(d, hedge="IWM"))); show("borrow 1/3 (as on IBKR's list)", avg(versions(d, borrow=.33))); show("no fee cap", avg(versions(d, fc=9))); show("borrow 3x", avg(versions(d, borrow=3))); show("stop 50%", avg(versions(d, stop=.5)))
    r = avg(V)["ret"]; np.save(W / "final_ret.npy", r); y = r[D0:]; b = np.array([stats(np.delete(y, np.flatnonzero(yr[D0:] == u)), 0)["cagr"] for u in range(2012, 2027)]); print("without best year", b.min().round(1)); t = V[(.9, 10, "open")]["tr"]; print("10%/10 sessions/opening: worst", (100 * t.net.nsmallest(5)).round(0).tolist(), "best", (100 * t.net.nlargest(5)).round(0).tolist(), "R avg", round(t.net.mean() / t.net[t.net < 0].abs().mean(), 2))
    pd.DataFrame({"date": days[D0:], "ret": y}).to_csv(ME / "returns_bad_news_short.csv", index=False)
