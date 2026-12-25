"""How noisy the keep and drop rules are: half-year and one-year gaps between old and new form."""
from acct import *; import n1
W = np.load(ME / "data/Wv_refit_1.npy"); a, b = acct(W, .01, 0, pre=2)["ret"][i0], acct(W, .025, 1, pre=2)["ret"][i0]; P = [np.load(ME / f"data/N{k}_refit_1.npy") for k in (1, 6)]; c, d = n1.acc(P[0], .02, 0, pre=2)["ret"][i0], n1.acc(P[1], .04, 1, pre=2)["ret"][i0]
for nm, o, n, H, lim in (("Vote, half a year", a, b, 121, .03), ("Three, a year", c, d, 243, .25)):
    L = lambda r: np.exp(np.convolve(np.log1p(r), np.ones(H), "valid")); g = L(n) - L(o); print(nm, "sd %.1f points, new form behind by more than %.0f points in %.0f%% of windows" % (100 * g.std(), 100 * lim, 100 * (g < -lim).mean()))
H = np.array([acct(W, .025, 1, start=None)["inv"][i0].mean(), acct(W, .01, 0)["inv"][i0].mean()]); print("invested new, old", H.round(3))
