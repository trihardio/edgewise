"""Stage 4: exits. Base: L and N, half each."""
from ex import *; from facts import *
np.seterr(all="ignore"); S = "4 exits"; L0, N0 = leaders(), neural(); w = lambda s, x, **k: {**s, "wt": x, **k}
br, C = np.nan_to_num(m("br")), m("C"); o = lambda a, *b: np.bitwise_or.reduce([a, *[np.asarray(x).astype("uint8") for x in b]])
def both(xl=None, xn=None, **k): return [w(L0, .5, ex=L0["ex"] if xl is None else xl, **k), w(N0, .5, ex=N0["ex"] if xn is None else xn)]
line("base", both(), S)
for tm in (2., 2.5, 3., 4.): line(f"N also trails at {tm} atr", both(xn=o(N0["ex"], exitf(tm))), S)
for tm in (3., 4.): line(f"L trails at {tm}", both(xl=exitf(tm)), S)
weak = (br < .4)[:, None]; strong = (br > .6)[:, None]
for a, b in ((2.5, 1.5), (3., 2.), (3., 1.5), (4., 2.)): line(f"trail {a} when breadth>.4, else {b}: L", both(xl=np.where(weak, exitf(b), exitf(a))), S); line(f"  the same for L and N", both(xl=np.where(weak, exitf(b), exitf(a)), xn=o(N0["ex"], np.where(weak, exitf(b), 0))), S)
line("N trails 2.5 only when breadth<.4", both(xn=o(N0["ex"], np.where(weak, exitf(2.5), 0))), S); line("N trails 2 only when breadth<.4", both(xn=o(N0["ex"], np.where(weak, exitf(2.), 0))), S)
sr = np.asarray(fact("secr")); SL = level(sr); s50 = roll(SL, 50); s20 = SL / np.vstack([np.ones((20, N)), SL[:-20]]) - 1; own = np.asarray(m("h22")); 
for t, k in (("sector under its 50d", SL < s50), ("sector -10% in 20d", s20 < -.10), ("sector -15% in 20d", s20 < -.15)): line(f"exit: {t}", both(o(L0["ex"], k), o(N0["ex"], k)), S)
line("sector under 50d: N only", both(xn=o(N0["ex"], SL < s50)), S)
r5 = m("r5"); up60 = C / np.vstack([np.full((60, N), np.nan), C[:-60]]) - 1
line("exit after +50% in 5 days", both(o(L0["ex"], r5 > .5), o(N0["ex"], r5 > .5)), S); line("exit after +150% in 60 days", both(o(L0["ex"], up60 > 1.5), o(N0["ex"], up60 > 1.5)), S)
lock = np.asarray(m("nosell")).astype(bool); r = m("r"); line("exit after a day down 10%+", both(o(L0["ex"], r < -.1), o(N0["ex"], r < -.1)), S); line("exit after a day down 6.5%+", both(o(L0["ex"], r < -.065), o(N0["ex"], r < -.065)), S)
line("exit: neural rank under .5 for L", both(xl=o(L0["ex"], m("netsm") < .5)), S); line("exit: strength under .7 for N", both(xn=o(N0["ex"], m("rsm") < .7)), S); line("N: no stop", both(), S)
N0b = neural(keep=2.); line("N keeps best 20", [w(L0, .5), w(N0b, .5)], S); line("N keeps best 60", [w(L0, .5), w(neural(keep=6.), .5)], S)
line("N with 5 atr stop", [w(L0, .5), w(N0, .5, stop=5.)], S); line("L without stop", [w(L0, .5, stop=0.), w(N0, .5)], S); line("L and N 60-day cap", [w(L0, .5, tcap=60), w(N0, .5, tcap=60)], S)
