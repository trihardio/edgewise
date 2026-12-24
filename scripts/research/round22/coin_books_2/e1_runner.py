"""Exits that let the few big winners run, on every coin book. A long that is up by `gain` since it was opened is neither trimmed nor sold when the book says so, only when it falls `trail` from its best price;
the extra money is hedged with a bitcoin short, so the book stays as neutral as it was. side 's' does the same with shorts (extra hedged with a bitcoin long). Costs as everywhere: every trade, 1% on memecoins."""
from books import *
def runner(B, gain, trail, sd="l", k=1.):
    W, ret, net, al, side = B["W"], B["ret"], B["net"], B["al"], B["side"]; bj = side / .0015 * .001; T, N = W.shape; b = B["cols"].index("BTCUSDT"); h = np.zeros(N); X = np.ones(N); pk = np.ones(N); out, tn, ex = np.zeros(T), np.zeros(T), np.zeros(T); hb = 0.
    sg = 1 if sd == "l" else -1
    for t in range(T):
        w = np.where(al[t], W[t], 0.); core = h.copy(); core[b] -= hb; g = (np.abs(w - core) > bj) | ((np.abs(w) < 1e-9) & (core != 0)); n = np.where(g, w, core)
        run = (core * sg > 0) & al[t] & (n * sg < core * sg); ok = (X >= 1 + gain) & (X >= pk * (1 - trail)) if sg > 0 else (X <= 1 - gain) & (X <= pk * (1 + trail)); run &= ok; run[b] = False
        extra = ((core - n) * run).sum(); n = np.where(run, core, n); x_ = -extra; new = n.copy(); new[b] += x_; d = np.abs(new - h); c = k * (d * side).sum(); p = (new * net[t]).sum(); out[t] = p - c; tn[t] = d.sum(); ex[t] = abs(extra)
        fresh = (core * n <= 0) & (n != 0); X = np.where(fresh | (n == 0), 1., X); pk = np.where(fresh | (n == 0), 1., pk); X = X * (1 + ret[t]); pk = np.maximum(pk, X) if sg > 0 else np.minimum(pk, X); e = 1 + p - c; h = new * (1 + ret[t]) / e; hb = x_ * (1 + ret[t, b]) / e
    return pd.Series(out, B["d"])[B["start"]:], tn[B["d"] >= B["start"]].mean(), ex[B["d"] >= B["start"]].mean()
if __name__ == "__main__":
    R = {}
    for b in sys.argv[1].split(","):
        B = load(b); x0, tn, _ = runner(B, 1e9, .1); line(f"{b}: cost band", x0, None, tn); R[b] = x0
        for sd in "ls":
            for gain in ((.2, .5, 1.) if sd == "l" else (.1, .25, .4)):
                for trail in (.1, .2, .35): x, tn, ex = runner(B, gain, trail, sd); R[f"{b}|{sd}|{gain}|{trail}"] = x; line(f"  {b} {'long' if sd == 'l' else 'short'} {'up' if sd == 'l' else 'down'} {gain:.0%} trail {trail:.0%} ({ex:.2f})", x, x0, tn)
    pd.DataFrame(R).to_parquet(ME / "data/e1.parquet")
