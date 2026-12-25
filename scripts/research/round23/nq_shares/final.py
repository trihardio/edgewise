"""All tables of the lab in one run. final.py sizes | late | files"""
import sys
from book import *
D = shares.D
def load(minute=False): return {t: shares.market(t, minute_late=minute) for t in shares.TAGS}
def s2(x, n, **k): s = lib.stats(x); return k | dict(what=n, cagr=s["cagr"], sharpe=s["sharpe"], dd=s["dd"], sr2326=lib.stats(x["2023":])["sharpe"], cagr2326=lib.stats(x["2023":])["cagr"], y26=round(100 * ((1 + x["2026":]).prod() - 1), 1), orders=round(x.attrs["orders"], 1), cost_bp=round(x.attrs["cost_bp"], 2))
if __name__ == "__main__":
    what = sys.argv[1]; ps = load(); R, r, ws = weights(ps); q = {t: parts(p) for t, p in ps.items()}; qa = {t: parts(p, votes_end=74) for t, p in ps.items()}      # qa: night decided at 15:45, bought in the closing auction
    if what == "sizes":
        print(ws.to_string()); show("chain, fractions, no lots", r); show(" its day half", system.chain(R, use=[c for c in R if c.split(".")[1] in ("band", "fade", "orb")])[0]); show(" its night half", system.chain(R, use=[c for c in R if "night" in c])[0]); rows = []
        for cn, c in (("free", free), ("ib", ib)):
            for u in (("day", "night"), ("day",)):
                for E in (2e3, 5e3, 1e4, 13.5e3, 25e3, 5e4, 1e5):
                    for th in (0, .1, .2, .3, .5): rows.append(s2(simulate(qa, ws, E, com=c, scale=TODAY, fixed=True, theta=th, use=u, half_night=0.005), "+".join(u), com=cn, E=E, theta=th))
        t = pd.DataFrame(rows); t.to_csv(D / "sizes.csv", index=False)
        for u in ("day+night", "day"):
            for v in ("sharpe", "cagr"): print(u, v); print(t[t.what == u].pivot(index=["com", "E"], columns="theta", values=v).to_string())
    if what == "late":
        pm = load(True); qm = {t: parts(p) for t, p in pm.items()}; rows = []
        for u in (("day", "night"), ("day",), ("night",)):
            n = "+".join(u); f = lambda a, name, **k: rows.append(s2(simulate(a, ws, 1e6, fixed=True, theta=.2, use=u, scale=TODAY, **k), n, how=name))
            f(q, "at once"); f(qm, "1 minute late")
            for lag in (1, 2, 3, 4, 6): f({t: parts(p, lag) for t, p in ps.items()}, f"{5 * lag} minutes late")
            f(q, "2x costs", mult=2); f(q, "3x costs", mult=3)
            if "night" in u:
                for e, h in ((74, "15:45"), (71, "15:30"), (68, "15:15")): f({t: parts(p, votes_end=e) for t, p in ps.items()}, f"night decided {h}, closing auction", half_night=.005)
        t = pd.DataFrame(rows); t.to_csv(D / "late.csv", index=False); print(t.drop(columns=["cagr2326", "cost_bp", "orders"]).to_string(index=False))
