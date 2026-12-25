"""Final family only: gap = q x (cost x max(target today, half the mean target)^2 / 30-day swing^2)^(1/3), to the edge. Gross and cost of every size, memecoins at 1% and at 0.15%, plus today's form: data/g0_<book>.npz. Also the netted account 'both' = 56% Flow Book v2 with the list + 44% both leans, traded at 04:00."""
from d1_checks import *
from hours import at
from c1_net import join
QF = (.02, .03, .04, .05, .06, .075, .1, .13, .17); SH = (.56, .44)
def get(b): return load(b) if b != "both" else join([at(load("flow_list"), 4, "2026-11-30"), at(load("lean_two"), 4, "2026-11-30")], SH)
if __name__ == "__main__":
    for b in sys.argv[1].split(","):
        B0 = get(b); s, _, m = parts(B0); O = {}
        for lab, sd in (("1", B0["side"]), ("15", np.minimum(B0["side"], .0015))):
            B = B0 | dict(side=sd); G, C, N = [], [], []; r, t, c = acct(B, 0. if b == "both" else live(b, B)); G.append(r + c); C.append(c); N.append(0.); u1 = own(B, 1., size="now", sg=s, m=m)
            r, t, c = acct(B, 0.); G.append(r + c); C.append(c); N.append(-1.)
            for q in QF: r, t, c = acct(B, q * u1, "edge"); G.append(r + c); C.append(c); N.append(q)
            O |= {f"G{lab}": np.array(G), f"C{lab}": np.array(C)}
        np.savez(ME / f"data/g0_{b}.npz", N=np.array(N), d=r.index.to_numpy(), **O); print(b, r.index[0].date(), r.index[-1].date(), flush=True)
