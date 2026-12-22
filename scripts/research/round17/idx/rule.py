"""THE RULE: IDX Leaders Book v1. One place for its settings; design checks and the sealed read both import it."""
from book import *

SCORE = ["mom63", "smooth", "hi52", "volshock", "resmom", "dy"]     # equal-weight mean of percentile ranks
KW = dict(N=10, keep=25, trail=4, risk=.01, wmax=.10, gmax=3)


def setup(m):
    f = feats(m); P = prep(m); U = (m["liq"] | m["mid"]) & (P["atr"] >= .005)      # a stuck price has no usable stop
    g = np.ones(len(P["idx"]), bool)                   # never forced out by the market; new buys at half size in weak breadth
    return f, P, U, zmix(f, SCORE, U), g, dict(look=weekly(P["idx"]), group=groups(m), scale=np.where(m["br50"] > .5, 1.0, .5), **KW)


def row(e, T, mask=None):
    c = stats(e, T, mask); return {k: round(float(v), 2) for k, v in c.items()}
