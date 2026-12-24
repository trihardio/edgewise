"""Voters of the Vote Book, chosen each January, on one table, with the weekly neural voters on each of the five start days. votes.py old|new [cost] -> data/<table>/WL.npy, WN<phase>.npy"""
from eng import *
import time
w = sys.argv[1]; cx = float(sys.argv[2]) if len(sys.argv) > 2 else 1.; tag = "" if cx == 1 else f"_cx{cx:.0f}"; s = D(w); t0 = time.time()
NV = list(itertools.product((0, 1), (3, 5, 8, 10, 15), (2, 4), (0, 2))); pool = np.array(s.g("pool")); n = np.where(pool, s.g("net"), np.nan); smp = np.array(s.a["smp"])
cand = order(smp, np.array(s.g("lead")), 60); SC = [n, .75 * n + .25 * smp]; RK = [ranks(x, np.isfinite(x)) for x in SC]; TP = [order(x, pool, 15) for x in SC]
def pick(X, top, lo): return {Y: np.argsort(-(X[:, lo:np.searchsorted(s.yr, Y)].mean(1) / (X[:, lo:np.searchsorted(s.yr, Y)].std(1) + 1e-12)), kind="stable")[:top] for Y in range(2010, 2028) if np.searchsorted(s.yr, Y) - lo > 100}
def weights(run, P_):
    W = np.zeros((s.T, s.N)); 
    for i in sorted(set(np.concatenate(list(P_.values())))): run(i, W=W, on=np.isin(s.yr, [Y for Y in P_ if i in P_[Y]]))
    for Y, q in P_.items(): W[s.yr == Y] /= len(q)
    return W.astype("float32")
rl = lambda i, **k: s.leaders(LV[i], cand, a="2006-06-01", cx=cx, **k)["ret"].to_numpy()
RL = np.stack([rl(i) for i in range(len(LV))]).astype("float32"); np.save(s.path / f"RL{tag}.npy", RL); PL = pick(RL, 40, s.at("2006-06-01"))
np.save(s.path / f"WL{tag}.npy", weights(lambda i, **k: s.leaders(LV[i], cand, a="2009-12-01", cx=cx, sized=1, **k), PL)); print("leaders", round(time.time() - t0), "s; best voter 2011", LV[PL[2011][0]], "2026", LV[PL[2026][0]], flush=True)
for ph in range(5):
    def rn(i, sized=0, **k): j, K, mu, g = NV[i]; return s.weekly(RK[j], TP[j][:, :K], K, mu * K, gate=g, off=ph, cx=cx, sized=sized, **k)["ret"].to_numpy()
    RN = np.stack([rn(i) for i in range(40)]).astype("float32"); PN = pick(RN, 20, s.at("2010-01-01")); PN.setdefault(2010, np.arange(40)); np.save(s.path / f"WN{ph}{tag}.npy", weights(lambda i, **k: rn(i, 1, **k), PN)); print("neural phase", ph, round(time.time() - t0), "s; median voter", round(float(np.median([st(s.ser(x))["cagr"] for x in RN])), 1), flush=True)
def target(WL, WN, a=.5, fl=.015, x=1.25): W = a * WL.astype("float64") + (1 - a) * WN; W = np.where(W < fl, 0, W); return W * np.minimum(x, 1 / np.maximum(W.sum(1), .01))[:, None]
WL = np.load(s.path / f"WL{tag}.npy"); WNs = [np.load(s.path / f"WN{p}{tag}.npy") for p in range(5)]; W0 = target(WL, WNs[0])
if w == "old" and cx == 1: print("gap to the reviewer's targets", np.abs(W0 - np.load(RR / "round20/review_idx_improve/data/final_W.npz")["W"]).max())
base = s.account(W0, cx=cx)["ret"]; line("vote book, neural day 0", base)
for p in range(1, 5): line(f"neural day {p}", s.account(target(WL, WNs[p]), cx=cx)["ret"], base)
line("neural voters on all five days", s.account(target(WL, sum(WNs) / 5), cx=cx)["ret"], base)
np.save(s.path / f"W5{tag}.npy", target(WL, sum(WNs) / 5).astype("float32"))
