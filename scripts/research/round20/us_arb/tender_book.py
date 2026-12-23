"""Tender Expiry Fade: short a company's stock just before its own tender offer ends, long IWM against it, cover about a week later."""
from tender2 import *
from cef import st, yrs
ev = events(); ix = pd.DatetimeIndex(days); DVa = DV
def build(mult=1.0, borrow=.20, shift=0, minp=3, flip=1):
    """all events with their causal facts and the daily net path of the short from close i+a"""
    out = []
    for q in ev.itertuples():
        i, j = q.i + shift, q.j
        if i < 130 or i > T - 4 or LAST[j] < i + 14: continue
        r = np.asarray(R[:, j]).astype("f8"); p = np.asarray(P[max(0, i + 8):i + 18, j]); p = p[np.isfinite(p)]
        if len(p) < 3 or p[-1] < minp or np.std(r[i - 120:i]) < .008: continue
        dv = np.nanmedian(np.asarray(DVa[i - 30:i, j])) if SRC[j] else 0; run = np.prod(1 + r[i - 1:min(T, i + 17)]) - 1 - iwm[i - 1:min(T, i + 17)].sum(); out.append((i, j, run, dv, np.std(r[i + 3:i + 17]) / np.std(r[i - 120:i])))
    return out
def run(E_, thr, mindv, a, b, slots=4, mult=1.0, borrow=.20):
    """enter close i+a (facts end at i+16), leave close i+b"""
    w = np.zeros(T); act = []; res = np.zeros(T); n = 0; tr = []
    for i, j, rn, dv, pin in sorted(E_):
        if rn < thr or dv < mindv or i + a >= T - 1: continue
        act = [k for k in act if k > i + a]
        if len(act) >= slots: continue
        e = min(T - 1, i + b); act.append(e); r = np.asarray(R[i + a + 1:e + 1, j]).astype("f8"); c = (.0015 if dv > 1e6 else .004) + .0005; pnl = -(r - iwm[i + a + 1:e + 1]) - borrow / 252; pnl[0] -= c * mult; pnl[-1] -= c * mult; res[i + a + 1:e + 1] += pnl / slots; n += 1; tr.append(pnl.sum())
    return pd.Series(res, ix)["2011":], n, np.array(tr)
if __name__ == "__main__":
    E_ = build(); G = {}; k = 0
    for thr in (-9, .03, .08):
        for dv in (0, 1e6):
            for a in (17, 19):
                for b in (23, 26, 30):
                    s, n, tr = run(E_, thr, dv, a, b); G[(thr, dv, a, b)] = s; k += 1; q = st(s)
                    if b == 26: print(f"run>{thr} ${dv/1e6:.0f}m+ short d{a} cover d{b}: {q['cagr']:5.1f}% vol {q['vol']:4.1f} sr {q['sr']:5.2f} dd {q['dd']:.0f} trades {n} net each {100*tr.mean():.2f}% | 18+ {st(s['2018':])['cagr']} {st(s['2018':])['sr']}")
    A = pd.DataFrame(G); out = [];
    for y in range(2014, 2027): m = A[A.index.year < y]; out.append(A[(m.mean() / m.std()).idxmax()][A.index.year == y])
    c = pd.concat(out); print(k, "versions; yearly choice 2014 on", st(c), yrs(c)); print("average of all", st(A["2014":].mean(axis=1)))
    for sh in (-15, 15, 30, 45): e2 = build(shift=sh); print("false expiry", sh, [st(run(e2, .03, d, 19, 26)[0])["cagr"] for d in (0, 1e6)])
    print("2x costs", st(run(E_, .03, 1e6, 19, 26, mult=2)[0]), "borrow 60%", st(run(E_, .03, 1e6, 19, 26, borrow=.6)[0])); c.rename("ret").rename_axis("date").to_csv(H / "data/tender_chain.csv")
