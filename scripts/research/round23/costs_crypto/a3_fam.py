"""Second look: which part of the formula matters, all to the edge; and closing at once against closing to the edge; and a smoothed target."""
from bands import *
BK = sys.argv[1].split(","); Q = (.1, .15, .2, .25, .3, .35, .4, .5, .6); ALLR = {}
for b in BK:
    B = load(b); P = parts(B); lg = LIVE.get(b, 0.) if b != "lean_all" else B["side"] / .0015 * .001
    for k in (1., 2.):
        K = int(k); ALLR[b, "live", 0, K] = acct(B, lg, k=k)[0]
        for f in ("theory", "own", "booketa", "nosig", "nocost", "half", "sqrtc"):
            for q in Q: ALLR[b, f, q, K] = acct(B, gap(B, f, q, P), "edge", k)[0]
        for q in (.04, .06, .08, .1, .13, .16, .2): ALLR[b, "mean", q, K] = acct(B, gap(B, "mean", q, P), "edge", k)[0]
        for q in (.15, .2, .3, .4): ALLR[b, "theory_noclose", q, K] = acct(B, gap(B, "theory", q, P), "edge", k, close=False)[0]
        for hl in (2, 4):
            W = np.where(B["al"], pd.DataFrame(B["W"]).ewm(span=hl, adjust=False).mean().to_numpy(), 0); W[np.abs(W) < 1e-5] = 0
            for q in (0, .15, .3): ALLR[b, f"smooth{hl}", q, K] = acct(B, gap(B, "theory", q, P), "edge", k, W=W)[0]
    print(b, "done", flush=True)
pd.DataFrame(ALLR).to_pickle(ME / f"data/a3_{'_'.join(BK)[:40]}.pkl")
