"""Filing Drift in one account: the reviewer's chain against real lots (five versions chosen in January, all 54, the simple form); hedge choice made on the same numbers. -> data/a1.npz"""
from acct import *; import time
t0 = time.time(); H1 = {q: run([q], 3, hedge=(0, 0)) for q in range(54)}; M, V = np.array([H1[q][0] for q in range(54)]), np.array([H1[q][1]["inv"] for q in range(54)]); print("grid", round(time.time() - t0), "s"); M0 = np.array([run([q], 99, hedge=(0, 0))[0] for q in range(54)])
sh = lambda x: x.mean() / x.std() if x.std() > 0 else -9
def hform(r, v):
    """the 11 hedge forms on a plain book; best past Sharpe each January"""
    F = [(0., 0)] + [(h, s) for h in (.5, 1.) for s in range(5)]; B = []
    for h, s in F: w = np.r_[0, (h * SIG[s] * v)[:-1]]; dr = np.r_[0, w[:-1] * (1 + IWM[:-1])]; B.append(r - w * IWM - abs(w - dr) * .0005 - w * .015 / 252)
    return {Y: F[int(np.argmax([sh(x[(yr >= 2015) & (yr < Y)]) for x in B]))] if Y > 2015 else (0., 0) for Y in range(2014, 2027)}
P5 = pickv(M); P5[2014] = P5[2015]; out = dict(M=M, V=V, M0=M0)
ch = np.zeros(T); cv = np.zeros(T)
for Y in range(2015, 2027): ch[yr == Y] = M[P5[Y]][:, yr == Y].mean(0); cv[yr == Y] = V[P5[Y]][:, yr == Y].mean(0)
show("chain of pots, five best versions, plain", ch); hc = hform(ch, cv); print("hedge forms", hc)
for n, v in (("five best versions, lots in one account", P5), ("all 54 versions, lots in one account", list(range(54))), ("simple form", [SIMPLE])):
    r, u = run(v, 3, hedge=(0, 0)); show(n + ", plain", r); hf = hform(r, u["inv"]); r1, u1 = run(v, 3, hedge=hf); show("   hedged by January's choice", r1); r2, u2 = run(v, 3, hedge=(1., 0)); show("   hedged in full, always", r2); r3, _ = run(v, 3, hedge=hf, cost=2.); show("   hedged, 2x costs", r3)
    print("   invested on average", u1["inv"][yr >= 2016].mean().round(2), "highest", u1["inv"].max().round(2), "names", hf); k = n[:6].strip(); out |= {k + "_plain": r, k + "_h": r1, k + "_full": r2, k + "_inv": u1["inv"], k + "_2x": r3}
    if n[0] != "s": r4, u4 = run(v, 99, hedge=(0, 0)); r5, _ = run(v, 99, hedge=hform(r4, u4["inv"])); show("   without the fresh rule, hedged", r5); diff(r1, r5, "fresh rule:")
np.savez(H / "data/a1.npz", **out); print(round(time.time() - t0), "s")
