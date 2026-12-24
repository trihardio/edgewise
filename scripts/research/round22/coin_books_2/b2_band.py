"""The way of trading of each coin book, chosen each January from earlier days only, against the book as it trades now. Then the luck check: the same share of trades skipped at random."""
from books import *
C = ["live", "band .1%", "band .2%", "band .5%", "winners to 1.5x", "zone .8-1.25", "zone .67-1.5", "cost band 3", "cost band 2x", "cost band, zone"]
def test(b, seeds=40):
    R = pd.read_parquet(ME / f"data/a5_{b}.parquet"); R = R[C]; v0 = R["live"]; q = R / R.std() * v0.std(); y0 = q.index[0].year; out, pk = [], []
    for y in range(y0 + 1, 2027):
        p = q[:f"{y - 1}-12-30"]; k = (p.mean() / p.std()).idxmax(); pk.append(k); out.append(R[k][str(y)])
    x = pd.concat(out); line(f"{b}: as it trades", v0[x.index]); line(f"{b}: January choice", x, v0[x.index]); print("    ", pk)
    B = load(b); W, ret, net, al, side = B["W"], B["ret"], B["net"], B["al"], B["side"]; x2, tn2 = ride(B, bj=side / .0015 * .001); x0, tn0 = ride(B, band=B["band"]); line(f"{b}: cost band", x2, x0, tn2); s2 = st(x2); r = np.random.default_rng(5); z = []
    y2, _ = ride(B, bj=side / .0015 * .001, k=2.); y0_, _ = ride(B, band=B["band"], k=2.); line(f"{b}: cost band, 2x costs", y2, y0_)
    lo, hi = .02, .95; T, N = W.shape
    def rnd(p, seed):
        g = np.random.default_rng(seed); h = np.zeros(N); out = np.zeros(T); tn = np.zeros(T)
        for t in range(T): w = np.where(al[t], W[t], 0); go = (g.random(N) > p) | ((np.abs(w) < 1e-9) & (h != 0)); n = np.where(go, w, h); e = np.abs(n - h); pn = (n * net[t]).sum(); c = (e * side).sum(); out[t] = pn - c; tn[t] = e.sum(); h = n * (1 + ret[t]) / (1 + pn - c)
        return pd.Series(out, B["d"])[B["start"]:], tn[B["d"] >= B["start"]].mean()
    for _ in range(7):
        m = (lo + hi) / 2; lo, hi = (m, hi) if rnd(m, 0)[1] > tn2 else (lo, m)
    for s in range(seeds): z.append(st(rnd(m, s)[0])["sr"])
    print(f"     random skips with the same turnover (skip {m:.0%} of trades): Sharpe {np.mean(z):.2f} on average, best {max(z):.2f}; the cost band {s2['sr']:.2f}, as it trades {st(x0)['sr']:.2f}", flush=True)
if __name__ == "__main__":
    for b in sys.argv[1].split(","): test(b)
