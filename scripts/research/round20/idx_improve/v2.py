from vote import *
S = "12 votes more"; f = lambda t, W, **k: fin(W, tag=t, S=S, **k)
L, Nn, Tr, E = votes("L", 40), votes("N", 30), votes("T", 15), eventW(); W = .5 * L + .5 * Nn
def falls(n, r, k=5):
    e = (1 + r).cumprod(); d = e / e.cummax() - 1; o = []
    for _ in range(k):
        t = d.idxmin(); s = e[:t].idxmax(); u = e[t:][e[t:] >= e[s]]; u = u.index[0] if len(u) else e.index[-1]; o.append(f"{s.date()}>{t.date()} {100 * d[t]:.0f}% back {u.date()}"); d = d.drop(d[s:u].index)
    print("   ", n, "falls:", o)
# share of voters that hold a stock: a plain yes or no book
HC = {}
def held(b, M, how="sharpe"):
    k = ("held", b, M, how)
    if k not in HC:
        A = np.zeros((T, N), "float32"); V = voters(b, M, None, how)
        for n in sorted({x for y, q in V.items() if y <= YR[-1] for x in q}): sc = np.array([(1. / len(V[y]) if n in V.get(y, []) else 0.) for y in YR]); x = np.zeros((T, N), "float32"); s = ver(b, n); run([w(s, 1.)], start="2009-12-01", wout=x); A += (x > 0) * sc[:, None].astype("float32")
        HC[k] = A
    return HC[k]
def yes(A, a, b, slot, size=None):
    """In at an agreement of a, out under b; the slot size is set on the way in."""
    H = np.zeros(N, "float32"); W = np.zeros((T, N), "float32")
    for t in range(T): H[A[t] < b] = 0; new = (H == 0) & (A[t] >= a); H[new] = slot * (1 if size is None else size[t]); W[t] = H
    return W
sz = np.clip(.5 + 4 * (BR - .4), .5, 1.5)
g = lambda W, x: W * np.minimum(x, 1 / np.maximum(W.sum(1), .01))[:, None]
print("== 2023-07 on: with the event book"); F = dict(frm="2023-07", minw=.02)
f("L+N", W, **F); 
for a in (.2, .33, .5): f(f"L+N x{1 - a:.2f} + event x{a}", (1 - a) * W + a * E, **{**F, "minw": .012}); f(f"L+N + event x{a} on top, max 100%", g(W + a * E, 1.), **{**F, "minw": .012})
