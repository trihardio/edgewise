"""Hold less when the holdings move together: the vote book's risk worked out from its own names' last 60 (or 20) sessions, before the trade."""
from hedge import *
S = "16 together"; f = lambda t, W, **k: fin(W, tag=t, S=S, minw=.004, **k); W0 = .5 * votes("L", 40) + .5 * votes("N", 30); W0 = np.where(W0 < .015, 0, W0).astype("float32"); r = np.asarray(m("r")); a = at("2010-01-01"); up = lambda W, x: g(W, x)
def risk(W, n):
    v, c = np.full(T, np.nan), np.full(T, np.nan)
    for t in range(a, T):
        j = np.where(W[t] > 0)[0]
        if len(j) < 3: continue
        x = r[t - n + 1:t + 1][:, j]; q = W[t, j]; s = x.std(0); v[t] = (x @ q).std() * 243 ** .5; b = (q * s).sum() * 243 ** .5; h = ((q * s) ** 2).sum() * 243; c[t] = (v[t] ** 2 - h) / max(b ** 2 - h, 1e-9)       # weighted average correlation
    return v, c
for n in (20, 60):
    v, c = risk(W0, n); print(n, "book risk % a year, quantiles", np.nanpercentile(v[a:] * 100, [10, 50, 90]).round(1), "average correlation", np.nanpercentile(c[a:], [10, 50, 90]).round(2)); f("base", W0) if n == 20 else None
    for tg in (.10, .13, .16, .20): f(f"{n}d risk at most {tg:.0%}", W0 * np.nan_to_num(np.minimum(1, tg / v), nan=1)[:, None].astype("float32"))
    for tg in (.13, .18): f(f"{n}d risk steered to {tg:.0%}, max x1.8", up(W0 * np.nan_to_num(np.clip(tg / v, .3, 1.8), nan=1)[:, None].astype("float32"), 1.))
    hi = np.nanpercentile(c[a:at("2015-01-01")], 75); f(f"{n}d half when correlation over {hi:.2f} (top quarter to 2014)", W0 * np.where(c > hi, .5, 1.)[:, None].astype("float32")); f(f"{n}d scale 1.3-2c", up(W0 * np.nan_to_num(np.clip(1.3 - 2 * c, .4, 1.3), nan=1)[:, None].astype("float32"), 1.))
f("simple x0.7", W0 * .7); f("simple x0.5", W0 * .5)
