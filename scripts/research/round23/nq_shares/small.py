"""Fewer orders for a small account at IBKR's 35 cents an order: both markets' signals netted into ONE fund, against two funds. Account sizes at today's prices."""
from book import *
def one(ps, qa, ws, hedge=1.):
    """everything the SPY pieces want is held in QQQ too (times `hedge`), so the two order books become one"""
    n, e = qa["NQ"], qa["ES"]; d = n["days"].intersection(e["days"]); i, j = n["days"].get_indexer(d), e["days"].get_indexer(d); yr = d.year
    k = lambda c: np.array([ws[y][c] if y in ws else 0. for y in yr])
    o = {c: n[c][i] for c in ("orb", "orb_in", "orb_out", "fill", "O", "e16", "div")}
    o["band"] = n["band"][i] * k("NQ.band")[:, None] + hedge * e["band"][j] * k("ES.band")[:, None]; o["fade"] = n["fade"][i] * k("NQ.fade")[:, None] + hedge * e["fade"][j] * k("ES.fade")[:, None]
    o["night"] = n["night"][i] * k("NQ.night") + hedge * e["night"][j] * k("ES.night"); o["days"] = d
    w1 = pd.DataFrame({y: {"NQ.band": 1., "NQ.fade": 1., "NQ.night": 1., "NQ.orb": ws[y]["NQ.orb"]} for y in ws}); return {"NQ": o}, w1
if __name__ == "__main__":
    ps = {t: shares.market(t) for t in shares.TAGS}; R, r, ws = weights(ps); qa = {t: parts(p, votes_end=74) for t, p in ps.items()}; q1, w1 = one(ps, qa, ws, .8); rows = []
    for u in (("day",), ("day", "night")):
        for nm, q, w, un in (("two funds", qa, ws, 1.), ("one fund QQQ", q1, w1, 1.), ("one fund QQQM", q1, w1, MINI["NQ"])):
            for E in (2.5e3, 5e3, 1e4, 13.5e3, 25e3, 5e4, 1e5):
                for th in (.1, .15, .2, .25, .3, .4):
                    x = simulate(q, w, E, com=ib, scale=TODAY, fixed=True, theta=th, use=u, half_night=.005, unit=un); s = lib.stats(x)
                    rows.append(dict(use="+".join(u), how=nm, E=E, theta=th, cagr=s["cagr"], sr=s["sharpe"], dd=s["dd"], orders=round(x.attrs["orders"], 1), cost=round(x.attrs["cost_bp"], 1), sr23=lib.stats(x["2023":])["sharpe"]))
    t = pd.DataFrame(rows); t.to_csv(shares.D / "small.csv", index=False)
    for u in ("day", "day+night"):
        for v in ("sr", "cagr"): print(u, v); print(t[t.use == u].pivot(index=["how", "E"], columns="theta", values=v).round(2).to_string())
    print(t[(t.E == 13500)].pivot(index=["use", "how"], columns="theta", values="orders").to_string())
