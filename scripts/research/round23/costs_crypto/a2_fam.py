"""First look: each family, a few sizes, each book. Equal-swing gain in points a year at 1x and 2x costs against today's form (book by book), both to target and to the edge."""
from bands import *
import itertools
BK = sys.argv[1].split(","); FAM = dict(flat=(.0005, .001, .002, .004), cost=(.0005, .001, .002), cost13=(.0005, .001, .002, .004), size=(.1, .2, .35, .5, .75), size13=(.1, .2, .35, .5, .75), size12=(.2, .35, .5), size1=(.1, .2, .35), theory=(.05, .1, .2, .3, .45), zone=(.1, .2, .35, .5), zone13=(.2, .35)); ALLR = {}
for b in BK:
    B = load(b); P = parts(B); base = {k: acct(B, LIVE.get(b, 0.) if b != "lean_all" else B["side"] / .0015 * .001, k=k)[0] for k in (1., 2.)}; ALLR[b, "live", 0, 0, 1] = base[1.]; ALLR[b, "live", 0, 0, 2] = base[2.]
    for f, qs in FAM.items():
        for q in qs:
            g = gap(B, f, q, P)
            for e in (1., "edge"):
                for k in (1., 2.): ALLR[b, f, q, str(e), int(k)] = acct(B, g, e, k)[0]
    for s in (.7, .5, .33):
        for k in (1., 2.): ALLR[b, "speed", s, "1.0", int(k)] = acct(B, 0., 1., k, speed=s)[0]
    print(b, "done", flush=True)
X = pd.DataFrame(ALLR); X.to_pickle(ME / f"data/a2_{'_'.join(BK)[:40]}.pkl")
