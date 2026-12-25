"""Quarter Opener: best of 24 versions each January (live) against many versions in one account. WORLD=yahoo: 2010-2020, survivors only."""
import sys, os
from common import *
sys.path.insert(0, str(RES / "round20/review_idx_ownership"))
import core as q
from core import *
KIND, PART, NUM = ("mom", "val+mom", "fib+mom"), range(4), (10, 20)
A0, Z0 = (("2010-12-01", "2020-12-01") if YAHOO else ("2021-01-01", "2026-12-01"))
QQ = [i for i in QS if pd.Timestamp(A0) <= DAYS[i] <= pd.Timestamp(Z0) and i >= 241]; memo = {}
def sc(i, k):
    if (i, k) not in memo: memo[i, k] = list(score(i, k).index[:20])
    return memo[i, k]
def runw(entries, acct=1e8, cost=1., hold=15):
    """entries: (decision row, {code: share of the account}); may overlap by one session. Cash account in rupiah, lots, ticks, locks, 5% of the turnover for the summed order."""
    E = {i: w for i, w in entries}; cash, pos, out, orders = acct, [], [], 0; last = acct; Fv, Dv, Cv, Lv = F.to_numpy(), DPS.to_numpy(), C.to_numpy(), None
    lo = min(E) + 1
    for t in range(lo, len(DAYS)):
        for z in pos: z["sh"] /= Fv[t, z["j"]]; cash += z["sh"] * Dv[t, z["j"]] * .9
        eq0 = cash + sum(z["sh"] * Cv[t - 1, z["j"]] * (1 / Fv[t, z["j"]] if False else Fv[t, z["j"]]) for z in pos)
        for z in list(pos):
            j = z["j"]
            if t >= z["x"] and TR.iat[t, j] and not DNL.iat[t, j] and VW.iat[t, j] > 0:
                s = VW.iat[t, j]; cash += z["sh"] * (s - cost * tick(s)) * (1 - .0025 * cost); pos.remove(z); orders += 1
        if t - 1 in E:
            eq = min(last, 1e30); want = []
            for c, w in E[t - 1].items():
                j = C.columns.get_loc(c)
                if not TR.iat[t, j] or UPL.iat[t, j] or not VW.iat[t, j] > 0: continue
                p = VW.iat[t, j]; p += cost * tick(p); n = min(eq * w, .05 * V20.iat[t - 1, j], cash) // (p * (1 + .0015 * cost) * 100) * 100
                if n > 0: cash -= n * p * (1 + .0015 * cost); pos.append(dict(j=j, sh=n, x=t + hold)); orders += 1
        now = cash + sum(z["sh"] * Cv[t, z["j"]] for z in pos); out.append(now / last - 1); last = now
    r = pd.Series(out, DAYS[lo:]); r.attrs["orders"] = orders / max(1, len(E)); return r[A0:]
def targets(vs, scale=1.):
    """summed shares of the account by decision row; vs: list, or function of the year"""
    E = {}
    for i in QQ:
        for part in PART:
            d = i - 1 + 15 * part
            if d >= len(DAYS) - 1: continue
            V = vs(DAYS[i].year) if callable(vs) else vs
            for k, p, n in V:
                if p == part:
                    for c in sc(d, k)[:n]: E.setdefault(d, {}); E[d][c] = E[d].get(c, 0) + scale / len(V) / n
    return sorted(E.items())
G = [(k, p, n) for k in KIND for p in PART for n in NUM]
B = pd.concat([pd.read_parquet(q.D / "b24_yahoo.parquet")[:"2020-12-31"], pd.read_parquet(q.D / "b24_exch.parquet")["2021":]])
def past(y): x = B[B.index.year < y]; return x.mean() / x.std()
def pick(y): k, p, n = past(y).idxmax().split("|"); return [(k, int(p), int(n))]
def part_pick(y): s = past(y); g = s.groupby([c.split("|")[1] for c in s.index]).mean(); return [v for v in G if v[1] == int(g.idxmax())]
if __name__ == "__main__":
    print("WORLD", "yahoo" if YAHOO else "exchange", "quarters", len(QQ), DAYS[-1].date()); out = {}
    def do(nm, vs, k, scale=1., acct=1e8):
        a, b = runw(targets(vs, scale), acct), runw(targets(vs, scale), acct, 2.); out[nm] = a; go("quarter_opener" + ("_2010_2020" if YAHOO else ""), nm + f" [{a.attrs['orders']:.0f} orders a turn]", k, a, b); return a
    v0 = [("fib+mom", 0, 10)]
    if not YAHOO:
        his, _ = run([(i - 1, sc(i - 1, "fib+mom")[:10]) for i in QQ]); show("check: his engine, fib+mom|0|10", his[A0:]); print({y: pick(y) for y in range(2021, 2028)}, {y: part_pick(y)[0][1] for y in range(2021, 2028)})
        live = do("pick each January (live)", pick, 1)
        fam = do("6: best part of the quarter each January, all ranks and sizes", part_pick, 6)
        print("   minus live, t:", *map(float, diff_t(fam, live)))
    else: live = do("fib+mom|0|10, today's rule", v0, 1)
    for nm, (vs, s) in {"6: first part, all": ([v for v in G if v[1] == 0], 1), "3: first part, all ranks, 10 names": ([v for v in G if v[1] == 0 and v[2] == 10], 1), "2: first part, ownership rank, 10 and 20": ([v for v in G if v[1] == 0 and v[0] == "fib+mom"], 1),
                  "24: all, a quarter invested": (G, 1), "24: all, fully invested": (G, 4)}.items():
        r = do(nm, vs, len(vs), s); print("   minus live, t:", *map(float, diff_t(r, live)))
    pd.DataFrame(out).to_parquet(H / f"data/quarter{'_yahoo' if YAHOO else ''}.parquet")
