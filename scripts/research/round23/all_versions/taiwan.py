"""Taiwan Sales, both boards: the pick of each January among 27 versions (live) against the summed positions of many versions in one account."""
import sys, os
from common import *
os.chdir(RES / "round20/review_asia_stocks"); sys.path.insert(0, "."); a0 = sys.argv; sys.argv = ["x"]
import core
from core import tick
from dead import fm
sys.argv = a0
LATE = "2881 2882 2891 2885 2886 2887 2892 2880 2883 5880 2832 2850 2851 2852 2816 2867 2905 2207".split()


def multi(A, Sc, Rr, choice, year, mult=1., minfee=0., acct=3e6, fee=.001, tax=.003):
    """choice(year) -> versions. Each version keeps its own list (state `have`) in 1/V of the account; the account trades the summed change."""
    r, gone, cb, cs, px = Rr; T, N = A["T"], A["N"]; W, ret, nord = {}, np.full(T, np.nan), np.zeros(T)
    for t in range(T):
        vs = choice(year[t]); V = len(vs); old = sum(W.values()) if W else np.zeros(N); new = {}
        for v in vs:
            K, keep, s = v[1], v[2], Sc[v[0]][t]; w = W.get(v, np.zeros(N))
            if v not in W and W and V == 1: w = old.copy()                     # a new pick takes over what is held
            have = w > 1e-9
            if np.isfinite(s).sum() < K:
                new[v] = np.zeros(N); continue
            order = np.argsort(np.where(np.isfinite(s), -s, 9), kind="stable"); rk = np.empty(N, int); rk[order] = np.arange(N); rk[~np.isfinite(s)] = 10 ** 6
            stay = have & (rk < keep * K)
            if stay.sum() > K: stay &= rk < np.sort(rk[stay])[K - 1] + 1
            stuck = have & ~stay & ~cs[t]; want = stay.copy(); n = stay.sum() + stuck.sum()
            for i in order:
                if n >= K or not np.isfinite(s[i]): break
                if want[i] or stuck[i]: continue
                n += 1
                if cb[t, i]: want[i] = True
            tgt = np.where(want, 1 / K / V, 0.); tgt = np.where(stuck, w, tgt)
            tgt = np.where(want & have & ~cb[t] & (tgt > w), w, tgt); tgt = np.where(want & have & ~cs[t] & (tgt < w), w, tgt)
            if tgt.sum() > 1 / V and (want & ~stuck).any(): x = want & ~stuck; tgt[x] *= max(0, 1 / V - tgt[stuck].sum()) / tgt[x].sum()
            new[v] = tgt
        for v in W:                                                             # a version dropped in January sells what can be sold
            if v not in new and V > 1: new[v] = np.where(cs[t], 0, W[v])
        tot = sum(new.values())
        if tot.sum() > 1: tot = tot / tot.sum(); new = {v: x / sum(new.values()).sum() for v, x in new.items()}
        d = tot - old; tk = np.nan_to_num(np.where(np.isfinite(px[t]), tick(np.nan_to_num(px[t], nan=50.)) / px[t], 0)); a = np.abs(d); f = np.where(a > 1e-9, np.maximum(a * fee, minfee / acct), 0)
        cost = mult * (f.sum() + (a * tk).sum() + tax * np.maximum(-d, 0).sum()); g = np.nan_to_num(r[t]); gr = (tot * g).sum()
        ret[t] = (1 - cost) * (1 + gr) - 1; nord[t] = (a > 2e-4).sum(); W = {v: np.where(gone[t], 0, x * (1 + g)) / (1 + gr) for v, x in new.items()}
    return ret, nord


if __name__ == "__main__":
    out = {}
    for board, (b, y0, c0) in {"main": ("sii", 2004, 2007), "tpex": ("otc", 2012, 2015)}.items():
        A = core.panel(b, extra_rev=fm()); Gg = core.facts(A); _, Sc = core.scores(A, Gg)
        for v in Sc.values(): v[np.ix_(np.array(A["fms"]) >= "2026-02", np.isin(A["codes"], LATE))] = np.nan
        Rr = core.returns(A); year = pd.to_datetime(A["ent"]).year.values; VV = core.VERS; rets = {v: np.r_[core.book(A, Sc[v[0]], Rr, v[1], v[2], last=True)[0][:-1], np.nan] for v in VV}
        X = np.array([rets[v] for v in VV]); his, ch = core.chain(rets, A, y0, c0); ok = year >= c0; ent = pd.DatetimeIndex(A["ent"])
        print(f"== {board}: versions {len(VV)}, entries {ent[0].date()} to {ent[-1].date()}, stocks {A['N']}", flush=True)
        def ser(x): return pd.Series(x, ent)[ok][:-1]
        show("check: his chain of refilled years", ser(his))
        def top(k):
            P = {}
            for Y in range(year.min(), year.max() + 1):
                tr = (year < max(Y, c0)) & (year >= y0) & np.isfinite(X).all(0) & (X != 0).any(0); P[Y] = [VV[i] for i in np.argsort(-(X[:, tr].mean(1) / X[:, tr].std(1, ddof=1)), kind="stable")[:k]]
            return P
        def do(nm, choice, k):
            a, n = multi(A, Sc, Rr, choice, year); a2 = multi(A, Sc, Rr, choice, year, 2.)[0]; m3 = multi(A, Sc, Rr, choice, year, minfee=80)[0]; a, a2, m3 = ser(a), ser(a2), ser(m3); out[board, nm] = a
            go("tw_sales_" + board, nm + f" [{n[ok].mean():.0f} orders a month]", k, a, a2); print(f"      with TWD 80 an order on TWD 3m: {st(m3)['cagr']} / {st(m3)['sharpe']}"); return a
        P1 = top(1); live = do("pick each January (live)", lambda y: P1[y], 1)
        for nm, vs in {"all 27": VV, "9: mix score only": [v for v in VV if v[0] == "mix"], "3: 20 names, keep 2, three scores": [v for v in VV if v[1:] == (20, 2)], "3: mix, 20 names, keep 1 2 4": [v for v in VV if v[0] == "mix" and v[1] == 20],
                       "3: mix, 10 20 40 names, keep 2": [v for v in VV if v[0] == "mix" and v[2] == 2], "4: mix, 10 and 20 names, keep 2 and 4": [v for v in VV if v[0] == "mix" and v[1] < 40 and v[2] > 1]}.items():
            r = do(nm, lambda y: vs, len(vs)); print("      minus live, t:", *map(float, diff_t(r, live)), flush=True)
        for k in (5, 9): P = top(k); r = do(f"best {k} each January", lambda y: P[y], k); print("      minus live, t:", *map(float, diff_t(r, live)), flush=True)
    pd.DataFrame({" ".join(k): v for k, v in out.items()}).to_parquet(H / "data/taiwan.parquet")
