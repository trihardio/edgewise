"""All forms of a book, gross return and cost kept apart: data/a5_<book>.npz"""
from bands import *
QS = dict(theory=(.05, .1, .15, .2, .25, .3, .4, .5, .7), own=(.02, .035, .05, .075, .1, .13, .17, .22, .3), booketa=(.05, .1, .15, .2, .25, .3, .4, .5, .7), sqrtc=(.05, .1, .15, .2, .25, .3, .4, .5, .7), size=(.05, .1, .15, .2, .3, .4, .5, .7, 1.), size13=(.05, .1, .15, .2, .3, .4, .5, .7, 1.), size1=(.025, .05, .075, .1, .15, .2, .3, .4, .5), cost=(.00025, .0005, .00075, .001, .0015, .002, .003, .004, .006), flat=(.00025, .0005, .00075, .001, .0015, .002, .003, .004, .006), zone13=(.05, .1, .15, .2, .3, .4, .5, .7, .9))
if __name__ == "__main__":
    for b in sys.argv[1].split(","):
        B = load(b); P = parts(B); N, G, C, U = [], [], [], []
        def add(nm, **a): r, t, c = acct(B, **a); N.append(nm); G.append((r + c).to_numpy()); C.append(c.to_numpy()); U.append(t.to_numpy())
        add("live", gap=LIVE.get(b, 0.) if b != "lean_all" else B["side"] / .0015 * .001); add("none", gap=0.)
        for f, qs in QS.items():
            for i, q in enumerate(qs):
                g = gap(B, f, q, P)
                for e in (1., "edge"): add(f"{f}|{i}|{'E' if e == 'edge' else 'T'}", gap=g, part=e)
        for s in (.7, .5, .35, .25): add(f"speed|{s}|T", speed=s)
        np.savez(ME / f"data/a5_{b}.npz", N=np.array(N), G=np.array(G), C=np.array(C), U=np.array(U), d=B["d"][B["d"] >= B["start"]].to_numpy()); print(b, len(N), flush=True)
