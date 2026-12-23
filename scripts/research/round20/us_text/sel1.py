"""Paper-seller shorts with a borrow ceiling, and hedges other than IWM: which ETFs, and a trailing regression hedge."""
from allbooks import *
from lib import etf
have = {}
for s in ("IWM", "XBI", "IWO", "QQQ", "IWC", "ARKK", "SPY", "IBB", "PSCH"):
    try: r = etf(s); have[s] = (np.count_nonzero(r), days[np.flatnonzero(r)[0]])
    except Exception as x: have[s] = str(x)[:40]
print(have)
O, F2 = sets(); a0 = A0
def hedged(S, names, win=126, cap=1.5):
    """replace the 1:1 IWM hedge by a trailing ridge regression on several ETFs (betas from the days before, renewed every 5 sessions)"""
    t = S["t"]; X = np.column_stack([etf(n)[t] for n in names]); y = S["ret"]; b = np.zeros(X.shape[1]); o = np.zeros(len(y)); B_ = np.zeros((len(y), X.shape[1]))
    for i in range(len(y)):
        if i >= 60 and i % 5 == 0: a = slice(max(0, i - win), i); A = X[a]; nb = np.linalg.solve(A.T @ A + 1e-4 * np.eye(A.shape[1]) * len(A) / 126 * 2, -A.T @ y[a]).clip(-cap, cap); o[i] -= np.abs(nb - b).sum() * .0005; b = nb
        o[i] += y[i] + X[i] @ b; B_[i] = b
    return o, B_.mean(0)
if __name__ == "__main__":
    for nm in ("rules t3 m30", "both", "trees 0.01", "trees 0.02", "rules t3 m20"):
        for cp in (.03, .06, .2):
            p = O[nm]; p = p[p.f2 < cp]; w = wants(p.j.values, p.k.values, 42); S = run(w, -1, cap=.05, fee=F2, a0=a0); G = run(w, -1, cap=.05, fee=F2, a0=a0, hedge=0); g = " ".join(f"{100 * v:.0f}" for v in [0]); C2 = run(w, -1, cap=.05, fee=F2, a0=a0, cost=2., borrow=2.)
            print(stats(S["ret"], S["t"], f"{nm}|{cp}")[0], f"| n {S['n'].mean():.0f} b {25200 * S['borrow'].mean():.1f}% | c2", stats(C2["ret"], C2["t"])[0][27:50], flush=True)
            for hs in (("IWM", "XBI"), ("IWM", "XBI", "QQQ")): h, b = hedged(G, hs); print("      ", "+".join(hs), b.round(2), stats(h, S["t"], "")[0][27:], flush=True)
