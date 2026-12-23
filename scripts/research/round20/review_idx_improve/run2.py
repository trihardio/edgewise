"""The rebuild after reading the lab's code: same voters' scoring (accounts without breadth sizing, Leaders from June 2006), orders fixed at the close. One change at a time."""
import sys, time
from core import *
R = lambda x: np.ascontiguousarray(x)
class Book:
    def __init__(s, D, net, labq=1, from06=True, plain=True, cx=1., const=True):
        s.S = S = Sim(D); S.L.set_labq(labq); s.D, s.days, s.yr, s.cx, s.const = D, D["days"], D["days"].year.to_numpy(), cx, const; at = lambda x: s.days.searchsorted(pd.Timestamp(x)); s.a, s.w0, s.b0 = at("2009-12-01"), at("2010-01-01"), at("2011-01-01")
        s.cand = order(D["smp"], D["lead"], 60); n = np.where(D["pool"], net, np.nan); SC = [n, .75 * n + .25 * D["smp"]]; s.RK = [R(pd.DataFrame(x).rank(axis=1, ascending=False, method="first").fillna(0).to_numpy("int32")) for x in SC]; s.TP = [R(order(x, D["pool"], 15)) for x in SC]
        a0 = at("2006-06-01") if from06 else s.a; lo = a0 if from06 else s.w0; k = dict(cx=cx, const=const, sized=not plain)
        s.RL = np.stack([S.leaders(v, a0, s.cand, **k) for v in LV]); s.RN = np.stack([S.neural(v, s.w0, s.RK, s.TP, **k) for v in NV]); s.PL, s.PN = s.pick(s.RL, 40, lo), s.pick(s.RN, 20, s.w0); s.PN.setdefault(2010, np.arange(40))
    def pick(s, X, top, lo):
        P = {}
        for Y in range(2010, 2028):
            i = np.arange(lo, np.searchsorted(s.yr, Y)); 
            if len(i) > 100: r = X[:, i]; P[Y] = np.argsort(-(r.mean(1) / (r.std(1) + 1e-12)), kind="stable")[:top]
        return P
    def weights(s, PL=None, PN=None):
        o = []
        for V, P_, L in ((LV, PL or s.PL, True), (NV, PN or s.PN, False)):
            W = np.zeros((s.S.T, s.S.N)); sz = {Y: len(q) for Y, q in P_.items()}
            for n in sorted(set(np.concatenate(list(P_.values())))):
                on = np.isin(s.yr, [Y for Y in P_ if n in P_[Y]]); k = dict(W=W, on=on, cx=s.cx, const=s.const)
                s.S.leaders(V[n], s.a, s.cand, **k) if L else s.S.neural(V[n], s.w0, s.RK, s.TP, **k)
            for Y, q in sz.items(): W[s.yr == Y] /= q
            o.append(W)
        s.WL, s.WN = o; return o
    def target(s, a=.5, fl=.015, x=1.25, WL=None, WN=None): W = a * (s.WL if WL is None else WL) + (1 - a) * (s.WN if WN is None else WN); W = np.where(W < fl, 0, W); return W * np.minimum(x, 1 / np.maximum(W.sum(1), .01))[:, None]
    def run(s, W, rate=None, **k): return s.S.account(s.w0, W, rates(s.days) if rate is None else rate, **{**dict(cx=s.cx), **k})
def show(n, q, days): z = stat(q["ret"], days); b = days.searchsorted(pd.Timestamp("2011-01-01")); print(f"{n:44} {z['cagr']:5} Sh {z['sharpe']:4} DD {z['dd']:4} ex1 {z['ex1']:5} ex2 {z['ex2']:5} t/o {q['turn'][b:].mean() * 243:4.1f} inv {q['inv'][b:].mean():.2f} | {z['years']}", flush=True); return z
if __name__ == "__main__":
    D = load(); d = D["days"]; net = np.load(ME / "data/net_lab.npy")
    for n, k in (("blind rules", dict(labq=0, from06=False, plain=False)), ("+ scored without sizing", dict(labq=0, from06=False)), ("+ Leaders scored from June 2006", dict(labq=0)), ("+ orders fixed at the close (as lab)", {})):
        B = Book(D, net, **k); B.weights(); W = B.target(); q = B.run(W); show(n, q, d)
    np.savez(ME / "data/final_W.npz", W=W.astype("float32")); o = q["ret"][B.b0:]; pd.DataFrame(dict(date=d[B.b0:].date, ret=o.round(8))).to_csv(ME / "data/rebuilt.csv", index=False)
    print("leaders all 864: median a year", round(np.median([stat(r, d)["cagr"] for r in B.RL[::8]]), 1))
