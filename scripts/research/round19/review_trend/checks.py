"""Attacks on the rotation: frozen or odd bars, missing coins, fills, concentration, choice of how to choose, luck, plain market exposure."""
import json
from rot import *
import rot
R = np.load(H / "data/grid.npz")["R"]; a0 = ybounds(2020)[0]; dd = dates[a0:]; Zc = np.load(H / "data/chain.npz"); r, WW = Zc["r"], Zc["WW"].astype(np.float64)
hi, lo = Z["high"], Z["low"]; a22 = ybounds(2022)[0] - a0
def show(n, x): s, t = stats(x, dd), stats(x[a22:], dd[a22:]); print(f"{n:34} {s['cagr']:6.1f} sh {s['sh']:.2f} dd {s['dd']:.0f} | 2022 on {t['cagr']:6.1f} sh {t['sh']:.2f} dd {t['dd']:.0f} |", " ".join(f"{v:.0f}" for v in s["yr"].values()), flush=True); return x
show("base", r)
# frozen bars: high == low all day means nothing really traded
froz = np.isfinite(cl) & (hi == lo); held = np.vstack([np.zeros((1, N)), WW[:-1]]); f2 = froz & (held > 0); f2[:a0] = False
print("frozen held coin-days", int(f2.sum()), [(names[i], str(dates[t].date()), round(held[t, i], 3)) for t, i in zip(*np.nonzero(f2))][:10])
o2, c2 = op.copy(), cl.copy(); o2[froz] = np.nan; c2[froz] = np.nan; show("cannot trade in frozen bars", sim(WW, o=o2, c=c2)[0][a0:])
# positions that ended with the coin's last bar
en = [(names[i], str(dates[last[i]].date()), round(WW[last[i], i], 3)) for i in range(N) if last[i] < T - 1 and last[i] >= a0 and WW[last[i], i] > 0]; print("held into the last bar", en)
show("50% loss on a held coin that ends", sim(WW, delist=.5)[0][a0:])
# fills
W1 = np.vstack([np.zeros((1, N)), WW[:-1]]); show("one day late", sim(W1)[0][a0:])
mid = np.where(np.isfinite(op), (hi + lo) / 2, np.nan); worst = np.where(np.isfinite(op), op + .1 * (hi - op), np.nan)
show("fill at the day's middle price", sim(WW, o=mid)[0][a0:]); show("2x costs", sim(WW, 2 * COST)[0][a0:]); show("3x costs", sim(WW, 3 * COST)[0][a0:])
# concentration
pc = np.vstack([np.full((1, N), np.nan), cl[:-1]]); g = np.nan_to_num(held * (cl / op - 1)); tot = g[a0:].sum(0); o = np.argsort(-tot)
print("coin sums", [(names[i], round(tot[i], 2)) for i in o[:8]], "all", round(tot.sum(), 2)); s = np.sort(r)[::-1]
print("best 10 days sum", round(s[:10].sum(), 2), "cagr without best 10 days", stats(np.where(r >= s[9], 0, r), dd)["cagr"], "without best 20", stats(np.where(r >= s[19], 0, r), dd)["cagr"])
print("without 2021", stats(r[dd.year != 2021], dd[dd.year != 2021])["cagr"], "without 2020-21", stats(r[a22:], dd[a22:])["cagr"])
# market exposure
btcr = np.r_[0, cl[1:, btc] / cl[:-1, btc] - 1]; gb = np.r_[0.0, GATE["btc100"][:-1].astype(float)]; bt = btcr * gb - np.abs(np.diff(np.r_[0, gb])) * COST[btc]
for n, a in (("all", a0), ("2022 on", a0 + a22)):
    y, X = r[a - a0:], np.column_stack([np.ones(T - a), bt[a:]]); b, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ b; se = np.sqrt(e.var() * np.linalg.inv(X.T @ X)[0, 0]); print(n, "beta to BTC trend", round(b[1], 2), "alpha %/yr", round(b[0] * 36500, 1), "t", round(b[0] / se, 2))
show("BTC trend 100d", bt[a0:])
# how to choose: count and criterion
def cagr(x): return np.log1p(np.maximum(x, -.99)).sum(1)
def mar(x): q = np.cumsum(np.log1p(np.maximum(x, -.99)), 1); return np.expm1(q[:, -1] * 365 / q.shape[1]) / np.maximum(1 - np.exp((q - np.maximum(np.maximum.accumulate(q, 1), 0)).min(1)), .05)
for nm, k in (("sharpe", None), ("mar", mar), ("cagr", cagr)):
    for n in (1, 5, 10, 20, 50, 100): show(f"choose {n} by {nm}", chain(R, n, key=k)[0])
eqw = R[:, a0:].mean(0); show("average of every version (returns)", eqw)
