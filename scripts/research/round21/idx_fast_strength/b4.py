"""The one clock that helped: do not buy what fell today. Variants, and random waits that hold back the same share of buys."""
from fs import *
r0 = Q(W0)["2011":]; C, H, L = m("C"), m("H"), m("L"); fin = np.isfinite(C); p20 = prank(lagk(20), fin); r1 = np.nan_to_num(lagk(1)); a = at("2009-12-01"); w0 = np.where(np.asarray(W0) < .004, 0, np.minimum(W0, .1)).astype("float32")
def timed(buy, bmax=5, new_only=False):
    A = np.zeros((T, N), "float32"); cur = w0[a].copy(); wb = np.zeros(N, int); held = tot = 0
    for t in range(a, T):
        g = w0[t]; up = (g > cur + .01) & ((cur == 0) | (not new_only)); act = ~(up & ~buy[t] & (wb < bmax)); wb = np.where(up & ~act, wb + 1, 0); held += (~act).sum(); tot += up.sum(); cur = np.where(act, g, cur); A[t] = cur
    s = A.sum(1); return (A * np.minimum(1, 1 / np.maximum(s, 1e-9))[:, None]).astype("float32"), held / tot
if __name__ == "__main__":
    md = np.nanmedian(np.where(m("U"), r1, np.nan), axis=1)[:, None]; mk = pd.Series(np.nanmean(np.where(m("U"), r1, np.nan), axis=1)).fillna(0).to_numpy()[:, None]; pos = np.nan_to_num((C - L) / np.where(H > L, H - L, np.nan), nan=.5)
    V = {"up day": r1 > 0, "up or flat": r1 >= 0, "up 1%+": r1 > .01, "up 2%+": r1 > .02, "beat the median": r1 > md, "beat the median and up": (r1 > md) & (r1 > 0), "close in top half": pos >= .5, "close in top fifth": pos >= .8, "pool up that day": np.broadcast_to(mk > 0, (T, N)),
         "up day and p20>.8": (r1 > 0) & (p20 > .8), "up day or p20>.9": (r1 > 0) | (p20 > .9), "not down 2%": r1 > -.02}
    n = 0
    for k, v in V.items():
        for bm in (3, 10):
            W, h = timed(v, bm); line(f"{k}, max {bm} (held {100 * h:.0f}%)", Q(W)["2011":], r0); n += 1
    W, h = timed(V["up day"], 5, True); line("up day, new names only", Q(W)["2011":], r0)
    W, h = timed(V["up day"], 5); k = lambda r: (r - bl.reindex(r.index)).mean() / r.std() * 243 ** .5; x = k(Q(W)["2011":]) - k(r0); z = []
    share = (V["up day"] & (w0 > 0))[a:].sum() / (w0 > 0)[a:].sum(); rng = np.random.default_rng(1)
    for _ in range(60): z.append(k(Q(timed(rng.random((T, N)) < share, 5)[0])["2011":]) - k(r0))
    print(f"up day: Sharpe over bills {x:+.3f}; random waits with the same odds ({share:.2f}): mean {np.mean(z):+.3f} sd {np.std(z):.3f} best {max(z):+.3f}; beaten by {100 * np.mean(np.array(z) >= x):.0f}%")
    for c in (2.,): line("2x costs, Vote Book", Q(W0, k=c)["2011":]); line("2x costs, up day", Q(W, k=c)["2011":])
    log("b4", n + 1, "variants of waiting for an up day before a buy, 60 random waits")
