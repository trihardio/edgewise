"""R-B2 plateau (one setting at a time) and the short mirror. Design only."""
import flush as F
import hx
import numpy as np
import pandas as pd


def crowd(D, top=100, win=72, base=720):
    f = pd.DataFrame(np.diff(D.cf, axis=0, prepend=0)).rolling(win).sum().to_numpy()
    u = D.U[top]
    s = pd.Series(np.where(u, f, 0).sum(1) / np.maximum(u.sum(1), 1), D.T)
    return (s - s.rolling(base, min_periods=base // 2).mean()).to_numpy()


def go(D, K=3.0, top=100, win=72, base=720, gate=True, **kw):
    ev = F.signal(D, top, K)[1]
    return F.run(D, top=top, hedge=False, ev=ev[crowd(D, top, win, base)[ev] > 0] if gate else ev, **kw)


def mirror(D, K=3.0, H=24, T=3, gate=True):
    z = F.signal(D, 100, K)[0].to_numpy()
    ev = np.nonzero((z >= K) & (D.T >= D.start) & ((crowd(D) < 0) | (not gate)))[0]
    x = F.run(D, hedge=False, ev=ev, H=H, T=T, worst=False)
    x["g"] = -x["g"]
    return x


if __name__ == "__main__":
    D = F.prep()
    V = {"centre": {}, "K2.5": dict(K=2.5), "K3.5": dict(K=3.5), "K4": dict(K=4.0), "top40": dict(top=40), "q10%": dict(q=.1), "q50%": dict(q=.5), "best fifth": dict(worst=False),
         "H4": dict(H=4), "H8": dict(H=8), "H12": dict(H=12), "H36": dict(H=36), "H48": dict(H=48), "H72": dict(H=72), "crowd24h": dict(win=24), "crowd168h": dict(win=168),
         "base60d": dict(base=1440), "T1": dict(T=1), "T6": dict(T=6)}
    rows = {k: F.stats(go(D, **v), v.get("T", 3), 3.5) for k, v in V.items()}
    rows["MIRROR short, crowded"] = F.stats(mirror(D), 3, 3.5)
    rows["MIRROR short, any"] = F.stats(mirror(D, gate=False), 3, 3.5)
    pd.DataFrame(rows).T.to_csv(hx.HERE / "out/flush_v3.csv")
