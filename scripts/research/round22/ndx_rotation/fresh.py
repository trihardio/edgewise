"""Fresh ground for the lead: the same rule (3, 5, 10 strongest by six-month return, monthly, keep to twice the count) on lists and years the search never saw: the Nasdaq-100 from February 2007 to 2010, the S&P 500 and S&P 400 from 2008. Yahoo prices, so companies that died are partly missing (said by year)."""
import sys
from walk import spells
from sim import D, COST, np, pd
u = np.load(D.parents[2] / "round19/rescue_stocks/data/us.npz"); dt = pd.to_datetime(u["day"]); C = pd.DataFrame(u["C"]).ffill(limit=5).values.astype("f8"); sy = list(u["sym"].astype(str)); T, K = C.shape; yr = dt.year.to_numpy(); R = np.nan_to_num(C[1:] / C[:-1] - 1); R = np.clip(np.vstack([np.zeros(K), R]), -.95, 5); q = R[:, sy.index("QQQ")]; sp = R[:, sy.index("SPY")]; bil = np.nan_to_num(R[:, sy.index("BIL")])
L = np.cumsum(np.log1p(R), 0); L[~np.isfinite(C)] = np.nan; lag = lambda a, n: np.vstack([np.full((n, K), np.nan), a[:-n]])
SC = {"r126": L - lag(L, 126), "r126_21": lag(L, 21) - lag(L, 126), "r252_21": lag(L, 21) - lag(L, 252)}
m, _, _ = spells(); ren = dict(FB="META", PCLN="BKNG", CTRP="TCOM", RIMM="BB", FISV="FISV", SYMC="GEN", WLTW="WTW", FOXA="FOXA", LBTYA="LBTYA", GOOG="GOOG"); N7 = np.zeros((T, K), bool); want = np.zeros(T)
for r in m.itertuples():
    a, b = np.searchsorted(dt, r.a), np.searchsorted(dt, min(r.b, pd.Timestamp("2026-12-22"))); want[a:b] += 1; s = ren.get(r.tk, r.tk)
    if s in sy: N7[a:b, sy.index(s)] = True
N7 &= np.isfinite(C); U = {"Nasdaq-100 2007-10": (N7, 2007, 2010, q), "Nasdaq-100 2011-26 (Yahoo names)": (N7, 2011, 2026, q), "S&P 500 2008-15": (u["sp500"], 2009, 2015, sp), "S&P 500 2016-26": (u["sp500"], 2016, 2026, sp), "S&P 400 2011-18": (u["sp400"], 2012, 2018, sp), "S&P 400 2019-26": (u["sp400"], 2019, 2026, sp)}
def run(S, M, N, H, off, a0, b0):
    out = np.zeros((T, len(off)))
    for oi, o in enumerate(off):
        hold, w = np.array([], int), np.array([])
        for t in range(a0 - 1 + o, b0, H):
            s = np.where(M[t], S[t], -np.inf); od = np.argsort(-s)[:2 * N]; od = od[np.isfinite(s[od])]; st = [k for k in od if k in hold][:N]; new = np.array(st + [k for k in od if k not in st][:N - len(st)], int); wn = np.full(len(new), 1 / max(len(new), 1)); old = dict(zip(hold, w)); tr = sum(abs(x - old.pop(k, 0)) for k, x in zip(new, wn)) + sum(old.values()); e = min(T - 1, t + 1 + H)
            if t + 2 > e: break
            g = np.cumprod(1 + R[t + 2:e + 1, new], 0) * wn; v = np.r_[1, g.sum(1)]; out[t + 2:e + 1, oi] = v[1:] / v[:-1] - 1; out[t + 1, oi] -= tr * COST; hold, w = new, g[-1] / g[-1].sum()
    return out
rng = np.random.default_rng(3)
for lab, (M, a, b, bench) in U.items():
    a0, b0 = np.searchsorted(yr, a), np.searchsorted(yr, b + 1); a0 = max(a0, np.flatnonzero(M.any(1))[0] + 1); u_ = slice(a0, b0); y = (bench - bil)[u_]; cg = lambda r: 100 * ((1 + r[u_]).prod() ** (252 / (b0 - a0)) - 1); cov = f"{(M[u_].sum(1) / np.maximum(want[u_], 1)).mean():.2f}" if "Nasdaq" in lab else "-"
    print(f"{lab}: names {M[u_].sum(1).mean():.0f}, share of the list with a price {cov}, index {cg(bench):.1f}% a year")
    for nm, S in list(SC.items()) + [("random", None)]:
        for N in (3, 5, 10):
            rr = [run(np.repeat(rng.random((T // 63 + 1, K)), 63, 0)[:T] if S is None else S, M, N, 21, range(0, 21, 4), a0, b0) for _ in range(6 if S is None else 1)]; r = np.concatenate(rr, 1); x = r[u_] - bil[u_, None]; be = ((x - x.mean(0)) * (y - y.mean())[:, None]).mean(0) / y.var(); al = x.mean(0) - be * y.mean(); e = x - be * y[:, None]; eq = np.cumprod(1 + r[u_], 0); dd = (1 - eq / np.maximum.accumulate(eq, 0)).max(0)
            print(f"   {nm:8s} {N:2d} names: {np.mean([cg(r[:, i]) for i in range(r.shape[1])]):5.1f}% a year, Sharpe {(x.mean(0) / x.std(0)).mean() * 252 ** .5:.2f} (index {y.mean() / y.std() * 252 ** .5:.2f}), alpha {25200 * al.mean():5.1f}, t {(al / e.std(0) * len(y) ** .5).mean():4.1f}, worst fall {100 * dd.mean():.0f}%", flush=True)
