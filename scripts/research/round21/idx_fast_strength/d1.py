"""Rolling choice: how much fast book to join and which buy clock, each January from earlier years only. Then value per trade as a filter."""
from c2 import *; import itertools
r0 = Q(W0)["2011":]; V = np.load(D / "V_fast.npy"); WF = targets(V); W0m = np.minimum(np.asarray(W0), .1); r1 = np.nan_to_num(lagk(1)); full20 = prank(r20, np.isfinite(C))
def cap1(W): return (W * np.minimum(1, 1 / np.maximum(W.sum(1), .01))[:, None]).astype("float32")
def clock(W, ok, bmax):
    if ok is None: return W
    a = at("2009-12-01"); w0 = np.where(W < .004, 0, np.minimum(W, .1)).astype("float32"); A = np.zeros((T, N), "float32"); cur = w0[a].copy(); wb = np.zeros(N, int)
    for t in range(a, T):
        g = w0[t]; u = g > cur + .01; act = ~(u & ~ok[t] & (wb < bmax)); wb = np.where(u & ~act, wb + 1, 0); cur = np.where(act, g, cur); A[t] = cur
    return cap1(A)
CK = {"none": (None, 0), "up5": (r1 > 0, 5), "up10": (r1 > 0, 10), "upfast10": ((r1 > 0) & (full20 > .8), 10)}
G = list(itertools.product((0., .15, .25, .35, .5), CK)); mk = lambda f, c: clock(cap1((1 - f) * W0m + f * WF), *CK[c])
if __name__ == "__main__":
    R = pd.DataFrame({f"{f}|{c}": Q(mk(f, c))["2011":] for f, c in G}); R2 = pd.DataFrame({f"{f}|{c}": Q(mk(f, c), k=2.)["2011":] for f, c in G}); R.to_parquet(D / "d1.parquet"); log("d1", len(G), "share of fast book x buy clock")
    ex = lambda r: (r - bl.reindex(r.index)).mean() / r.std() * 243 ** .5
    print(pd.DataFrame({c: {f: f"{ex(R[f'{f}|{c}']):.2f} {cagr(R[f'{f}|{c}']):.1f}% {dd(R[f'{f}|{c}']):.0f}% 2x {ex(R2[f'{f}|{c}']):.2f}" for f in (0., .15, .25, .35, .5)} for c in CK}).to_string())
    b = r0["2013":]; line("Vote Book 2013-26", b, None, True); E = R.sub(bl.reindex(R.index), axis=0); mar = lambda x: cagr(x) / (dd(x) + 5)
    for how, sc in (("Sharpe", lambda x: ex(x)), ("return per fall", mar)):
        for M in (1, 5, 20):
            pk = {y: R[R.index.year < y].apply(sc).nlargest(M).index for y in range(2013, 2027)}; W = np.zeros((T, N), "float32")
            for f, c in G:
                yy = [y for y in pk if f"{f}|{c}" in pk[y]]
                if yy: z = np.isin(YR, yy); W[z] += mk(f, c)[z] / M
            r = Q(W, start="2013-01-02"); line(f"rolling, best {M} by {how}", r, b, M == 1 or M == 20); 
            if M == 1: print("   chosen", {y: list(q)[0] for y, q in pk.items()})
            line("   2x costs", Q(W, start="2013-01-02", k=2.), Q(W0, start="2013-01-02", k=2.))
            if M == 20: np.save(D / "W_all20.npy", W)
    log("d1", 6, "rolling choice of share and clock")
    v = np.nan_to_num(d_("val")); q = np.nan_to_num(d_("freq")); ro = lambda x, n: pd.DataFrame(x).rolling(n, min_periods=int(.7 * n)).sum().to_numpy("float32"); vpt = ro(v, 20) / ro(q, 20) / (ro(v, 100) / ro(q, 100)); pv = prank(vpt); a = "2020-07-01"; b0 = r0[a:]; bf = Q(WF)["2011":][a:]
    line("Vote Book, mid-2020 on", b0); line("fast, mid-2020 on", bf); pv = np.nan_to_num(pv, nan=.5)
    for nm_, B, base in (("Vote Book", W0m, b0), ("fast", WF, bf)):
        for th in (.3, .5): line(f"{nm_}: new buys wait (max 20) for value per trade rank >{th}", Q(clock(B, pv > th, 20))[a:], base)
        for lo, hi in ((.5, 1.5), (0, 2)): line(f"{nm_}: tilt {lo}-{hi} by value per trade", Q((B * (lo + (hi - lo) * pv)).astype("float32"))[a:], base)
    log("d1", 8, "value per trade as buy clock and tilt")
