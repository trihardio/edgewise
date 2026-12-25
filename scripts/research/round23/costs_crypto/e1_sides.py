"""Size of the gap when memecoins cost 0.15%, and separate gaps for adding and for cutting. Actual gain and the low-noise yardstick."""
from d1_checks import *
def acct2(B, ga, gr, k=1.):
    """ga: gap when the trade makes a position bigger (or opens it), gr: when it makes it smaller"""
    W, ret, net, al, sd = B["W"], B["ret"], B["net"], B["al"], B["side"] * k; T, N = W.shape; h = np.zeros(N); out, co = np.zeros(T), np.zeros(T)
    for t in range(T):
        w = W[t]; e = w - h; g = np.where(e * h >= 0, ga[t], gr[t]); n = np.where(np.abs(e) > g, w - np.sign(e) * g, h); n = np.where((w == 0) | ~al[t], 0, n); c = (np.abs(n - h) * sd).sum(); p = (n * net[t]).sum(); out[t] = p; co[t] = c; h = n * (1 + ret[t]) / (1 + p - c)
    s = B["d"] >= B["start"]; f = lambda x: pd.Series(x[s], B["d"][s]); return f(out), f(co)
if __name__ == "__main__":
    b = sys.argv[1]; B0 = load(b); s, _, m = parts(B0); rows = []
    for lab, sd in (("meme 1%", B0["side"]), ("meme .15%", np.minimum(B0["side"], .0015)), ("meme .3%", np.minimum(B0["side"], .003))):
        B = B0 | dict(side=sd); L = acct(B, live(b, B)); g0 = L[0] + L[2]; U = acct(B, 0.); u = U[0] + U[2]; u1 = own(B, 1., size="now", sg=s, m=m); srg = u.mean() / u.std() * 365 ** .5; v0 = g0.std() * 365 ** .5
        for qa, qr in [(q, q) for q in (.02, .03, .04, .05, .06, .075, .1, .13)] + ([(a, r) for a in (.03, .05, .075, .1, .15) for r in (.03, .05, .075, .1, .15) if a != r]):
            G, C = acct2(B, qa * u1, qr * u1); o = dict(cost=lab, qa=qa, qr=qr, paid=36500 * C.mean()); v = G.std() * 365 ** .5; rho = np.corrcoef(G, u)[0, 1]
            for k in (1, 2): o[f"gain{k}"] = gain(G - k * C, L[0] - (k - 1) * L[2])[0]; f = lambda r, c, vv: .75 * r * srg - k * c * 365 / vv; o[f"yard{k}"] = 100 * v0 * (f(rho, C.mean(), v) - f(np.corrcoef(g0, u)[0, 1], L[2].mean(), v0))
            rows.append(o)
    pd.DataFrame(rows).assign(book=b).to_csv(ME / f"data/e1_{b}.csv", index=False); print(b, "ok", flush=True)
