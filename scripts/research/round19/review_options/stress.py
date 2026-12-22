"""Attacks on the rebuilt book: controls, neighbours, concentration, legs, the years nobody read, account size."""
from run import *
from book import signal
P = paths(); r, t, _ = book(P); show = lambda n, x: print(f"{n:34s}", {k: (v if k != "yr" else [float(z) for z in v.values()]) for k, v in {a: (float(b) if a != "yr" else b) for a, b in stat(x).items()}.items()})
show("base", r)
show("BTC only (expo 1)", book(P, coins=("BTC",), expo=1)[0]); show("ETH only (expo 1)", book(P, coins=("ETH",), expo=1)[0])
F = lambda a, b: (lambda p: (a(p), b(p))); lo = lambda p: np.clip(2 * (.75 - p), 0, 1); hi = lambda p: np.clip(2 * (p - .25), 0, 1); z = lambda p: 0.
show("buying leg", book(P, w_fun=F(lo, z))[0]); show("selling leg", book(P, w_fun=F(z, hi))[0])
show("always on half", book(P, w_fun=F(lambda p: .5, lambda p: .5))[0]); show("flipped", book(P, w_fun=F(hi, lo))[0])
show("hard median", book(P, w_fun=F(lambda p: p < .5, lambda p: p >= .5))[0])
def sg(n):
    o = {}
    for c in O:
        s = SIG[c][0]; rk = lambda m: s.rolling(f"{m}D", min_periods=90).rank(pct=True); o[c] = sum(rk(m) for m in n) / len(n)
    return o
for n in ([90], [180], [365], [730], [365, 180], [365, 180, 90]): show(f"rank window {n}", book(P, sig=sg(n))[0])
lag = {c: s.shift(1) for c, s in ((c, SIG[c][1]) for c in O)}; show("signal a day late", book(P, sig=lag)[0]); show("signal a week late", book(P, sig={c: SIG[c][1].shift(7) for c in O})[0])
e = book(P, drop=False, y0=2020)[0]["2020"]; show("2020, all structures", e)
D0 = pd.Timestamp("2019-07-01", tz="UTC"); ff = book([a for a in P if a[3] < pd.Timestamp("2021-01-01", tz="UTC")], drop=False, y0=2019 + 1)
rng = np.random.default_rng(7); B = []
fr = pd.date_range("2019-06-28", "2026-12-18", freq="7D", tz="UTC"); w = {c: SIG[c][1].reindex(fr).fillna(.5).values for c in O}
for _ in range(150):
    k = int(rng.integers(8, len(fr) - 8)); q = stat(book(P, sig={c: pd.Series(np.roll(w[c], k), fr) for c in O})[0]); B.append((q["cagr"], q["sh"]))
B = np.array(B); print("shifted signal cagr 5/50/95/max", np.percentile(B[:, 0], [5, 50, 95, 100]).round(1), "sharpe 95/max", np.percentile(B[:, 1], [95, 100]).round(2))
# concentration
wk = r.resample("W-FRI").sum(); s = wk.sort_values()[::-1]; print("sum of weekly returns", round(100 * wk.sum()), "best 5/10/20 weeks", [round(100 * s[:n].sum()) for n in (5, 10, 20)], "of", len(wk)); print((100 * s[:6]).round(1).to_dict())
f = t.groupby(["fri", "c"]).pnl.sum().sort_values()[::-1]; print("entry-Friday x coin: total", round(100 * f.sum()), "best 5/10/20", [round(100 * f[:n].sum()) for n in (5, 10, 20)], "of", len(f))
m = (1 + r).resample("ME").prod() - 1; print("t on 28d blocks", round((x := r.resample("28D").sum()).mean() / x.std() * len(x) ** .5, 2), "months up", round((m > 0).mean(), 2))
bt = [np.concatenate([r.values[i:i + 28] for i in rng.integers(0, len(r) - 28, len(r) // 28)]) for _ in range(3000)]; ca = [100 * (np.prod(1 + b) ** (365 / len(b)) - 1) for b in bt]; print("bootstrap cagr 5/25/50/75", np.percentile(ca, [5, 25, 50, 75]).round(1), "P(<4% cash)", round(np.mean(np.array(ca) < 4), 3))
h = .5 * sum(PERP[c][PERP[c].index.hour == 8].pct_change().rename(lambda i: i.normalize()) for c in O).reindex(r.index).fillna(0); print("beta", round(np.cov(r, h)[0, 1] / h.var(), 3), "hold same vol", stat(h * r.std() / h.std())["cagr"])
print("today p", {c: round(float(SIG[c][1].iloc[-1]), 3) for c in O}, "pre-2021 signal days", {c: str(SIG[c][1].first_valid_index())[:10] for c in O})
