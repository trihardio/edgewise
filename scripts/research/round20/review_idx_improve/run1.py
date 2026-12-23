"""First build, from the claim's text alone. python run1.py [const 1|0]"""
import sys, time
from core import *
const = bool(int(sys.argv[1])) if len(sys.argv) > 1 else True; t0 = time.time(); D = load(); days = D["days"]; T, N = D["C"].shape; _ = 0
a = days.searchsorted(pd.Timestamp("2009-12-01")); w0 = days.searchsorted(pd.Timestamp("2010-01-01")); yr = days.year.to_numpy(); print("loaded", round(time.time() - t0))
S = Sim(D); cand = order(D["smp"], D["lead"], 60); RL = np.stack([S.leaders(v, a, cand, const=const) for v in LV]); print("leaders", round(time.time() - t0), flush=True)
net = np.load(ME / "data/net_lab.npy"); net = np.where(D["pool"], net, np.nan); SC = [net, .75 * net + .25 * D["smp"]]
RK = [np.ascontiguousarray(pd.DataFrame(s).rank(axis=1, ascending=False, method="first").fillna(0).to_numpy("int32")) for s in SC]; TP = [order(s, D["pool"], 15) for s in SC]; RN = np.stack([S.neural(v, w0, RK, TP, const=const) for v in NV])
np.savez(ME / f"data/votes_{int(const)}.npz", RL=RL.astype("float32"), RN=RN.astype("float32"))
def pick(R, top):
    P = {}
    for Y in range(2011, 2027): r = R[:, (yr >= 2010) & (yr < Y)]; s = r.mean(1) / (r.std(1) + 1e-12); P[Y] = np.argsort(-s, kind="stable")[:top]
    return P
PL, PN = pick(RL, 40), pick(RN, 20); WL, WN = np.zeros((T, N)), np.zeros((T, N))
for V, P_, W_, top in ((LV, PL, WL, 40), (NV, PN, WN, 20)):
    for n in sorted(set(np.concatenate(list(P_.values())))):
        on = np.isin(yr, [Y for Y in P_ if n in P_[Y]])
        if V is LV: S.leaders(V[n], a, cand, W_, on, const=const)
        else: S.neural(V[n], w0, RK, TP, W_, on, const=const)
    W_ /= top
W = .5 * WL + .5 * WN; np.savez(ME / f"data/weights_{int(const)}.npz", WL=WL.astype("float32"), WN=WN.astype("float32"))
W = np.where(W < .015, 0, W); W *= np.minimum(1.25, 1 / np.maximum(W.sum(1), 1e-9))[:, None]; b0 = days.searchsorted(pd.Timestamp("2011-01-01")); rate = rates(days)
for nm_, cx, rt, lag, cst in (("claim", 1., rate, 0, True), ("growing account", 1., rate, 0, False), ("no interest", 1., 0 * rate, 0, True), ("2x costs", 2., rate, 0, True), ("one session late", 1., rate, 1, True)):
    q = S.account(b0, W, rt, const=cst, cx=cx, lag=lag); out = q["ret"]
    print(f"{nm_:18}", stat(out, days), "turn/yr", round(q["turn"][b0:].sum() / (T - b0) * 243, 1), "invested", round(q["inv"][b0:].mean(), 2), flush=True)
    if nm_ == "claim": pd.DataFrame(dict(date=days[b0:].date, ret=out[b0:])).to_csv(ME / f"data/first_{int(const)}.csv", index=False)
print("leaders median cagr", np.median([(1 + r[b0:]).prod() ** (243 / (T - b0)) - 1 for r in RL]).round(3), "nets", np.median([(1 + r[b0:]).prod() ** (243 / (T - b0)) - 1 for r in RN]).round(3), round(time.time() - t0))
