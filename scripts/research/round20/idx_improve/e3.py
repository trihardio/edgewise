"""Stage 3: how much of the money may be in stocks. Base: L and N, half each. expo is decided at the close, trims at the next open."""
from ex import *; from facts import *
np.seterr(all="ignore"); S = "3 exposure"; L0, N0 = leaders(), neural(); w = lambda s, x, **k: {**s, "wt": x, **k}; B = [w(L0, .5), w(N0, .5)]
br, brl = np.nan_to_num(m("br")), np.nan_to_num(m("brl")); X = pd.Series(m("X")); ew = pd.Series(fact("ewr")).fillna(0); EW = (1 + ew).cumprod(); ma = lambda s, n: s.rolling(n).mean()
line("base", B, S)
for a, c in ((.4, .6), (.4, .4), (.3, .5), (.3, .3), (.25, 0.), (.2, 0.), (.15, 0.)): line(f"breadth<{a}: at most {c:.0%}", B, S, expo=np.where(br < a, c, 1.), trim=1)
line("smooth: 2.5 x breadth, max 1", B, S, expo=np.clip(2.5 * br, .1, 1), trim=1); line("smooth: 2 x breadth", B, S, expo=np.clip(2 * br, .1, 1), trim=1)
line("breadth 5d avg fell 15 pts in 10d: 50%", B, S, expo=np.where(pd.Series(br).diff(10) < -.15, .5, 1.), trim=1)
line("breadth fell 25 pts in 10d: 40%", B, S, expo=np.where(pd.Series(br).diff(10) < -.25, .4, 1.), trim=1)
for n in (50, 100, 200): line(f"IHSG under {n}d: 50%", B, S, expo=np.where(X < ma(X, n), .5, 1.), trim=1); line(f"equal-weight index under {n}d: 50%", B, S, expo=np.where(EW < ma(EW, n), .5, 1.), trim=1)
line("EW under 50d: 25%", B, S, expo=np.where(EW < ma(EW, 50), .25, 1.), trim=1)
v = ew.rolling(20).std() * 243 ** .5
for t in (.12, .16, .2): line(f"market vol target {t:.0%}", B, S, expo=np.clip(t / v, .2, 1).fillna(1), trim=1)
for d, q in ((.08, .5), (.12, .5), (.1, 0.)): line(f"brake: {d:.0%} under peak, new buys x{q}", B, S, bdd=d, bmul=q)
g = lambda n: {}
for q in (.3, .5, .6): line(f"both gates at {q}", [w(leaders(gate=q), .5), w(neural(gate=q), .5)], S)
line("N without gate", [w(L0, .5), w(neural(gate=-1.), .5)], S)
line("cap at 80% invested", B, S, expo=.8); line("cap at 60% invested", B, S, expo=.6)
