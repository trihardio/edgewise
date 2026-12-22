"""Ways to make the failed-bounce short better: flow filter, maker entries, other hedges, joining the Flow Book."""
import rally as Q
from common import *
import trades_book as T
import book as BK, xs_model as X
pd.set_option("display.width", 220); LOG = []
f = lambda r, a="2020-10": {k: v if isinstance(v, str) else round(float(v), 2) for k, v in T.stat(r, a).items()}
def show(nm, r): s = f(r); LOG.append(dict(name=nm, **s)); print(f"{nm:44s}", s, flush=True)
B = BK.Book(seal=None); m = X.rk <= 80
RB = X.xsrank(X.Xb[:, [X.nb.index("taker7"), X.nb.index("fund3")]], m); F = np.full((X.ND, X.NC), np.nan); F[X.di[m], X.ci[m]] = (RB[:, 0] - RB[:, 1])[m]
F = pd.DataFrame(F, X.days, X.cols); FR = F.rank(axis=1, pct=True); fl = B.pnl(X.weights(F, 14)); fl2 = B.pnl(X.weights(F, 14), 2)
main = Q.signals(60, 200, 40); c = {k: i for i, k in enumerate(X.cols)}; km = np.array([c.get(k, -1) for k in T.KEYS])
def flowrank(x): return FR.to_numpy()[np.maximum(x.e.to_numpy() // 24 - 1, 0), km[x.k.to_numpy()]]      # yesterday's finished day
def fundr(x): return B.F["fund3"].to_numpy()[np.maximum(x.e.to_numpy() // 24 - 1, 0), km[x.k.to_numpy()]]
r0 = Q.book(main, 336) * .5; show("failed bounce 1x", r0); show("flow book top80 14d", fl)
q = flowrank(main)
for th in (.7, .5, .3): show(f"failed bounce, flow rank < {th}", Q.book(main[q < th], 336) * .5)
show("failed bounce, flow rank > .5", Q.book(main[q > .5], 336) * .5)
show("failed bounce, funding >= 0", Q.book(main[fundr(main) >= 0], 336) * .5)
w100 = Q.signals(60, 200, 80); show("top 80", Q.book(w100, 336) * .5); show("top 80, flow rank < .5", Q.book(w100[flowrank(w100) < .5], 336) * .5)
show("top 80, flow rank < .3", Q.book(w100[flowrank(w100) < .3], 336) * .5)
# maker entry: sell limit at the open price for four hours, else taker at the end of them
hi = {}
def maker(x):
    x = Q.hold(x, 336); y = T.slots(x, 20); e = y.e.to_numpy(); k = y.k.to_numpy(); L = T.px[k, e].astype(float); fill = np.zeros(len(y), bool)
    for j in np.unique(k):
        h = hourly(T.KEYS[j])["high"].reindex(T.idx).to_numpy(float); z = k == j
        fill[z] = np.nanmax(np.stack([h[np.minimum(e[z] + a, T.N - 1)] for a in range(4)]), 0) > L[z] * 1.0005
    y = y.copy(); y.loc[~fill, "e"] += 4; y["e"] = np.minimum(y.e, y.w - 1); y["ret"] = T.px[k, np.minimum(y.w, T.N - 1)] / T.px[k, y.e.to_numpy()] - 1
    g = T.account(y, 20, -1, 1, 0); full = T.account(y, 20, -1, 1, 1); sv = pd.Series(np.bincount(np.minimum(y.e // 24, T.ND - 1), fill * (13e-4 - 0) / 20, T.ND), T.days)
    return full + sv, fill.mean()
r, p = maker(main); show(f"maker entry (filled {p:.0%})", r * .5)
blend = lambda a, b, w=.5: w * a.reindex(b.index).fillna(0) + (1 - w) * b
x2 = Q.book(main, 336, cost=2) * .5
show("half flow book, half failed bounce", blend(r0, fl)); show("  same at 2x costs", blend(x2, fl2))
show("  1/3 bounce", blend(r0, fl, 1 / 3)); print("corr", round(r0["2020-10":].corr(fl), 2))
# flow book with a trend gate on each leg
dist = pd.DataFrame({k: pd.Series(b["dist"][200], T.idx[np.minimum(b["e"] - 1, T.N - 1)]).groupby(lambda t: t.floor("D")).last() for k, b in Q.BARS.items()}).reindex(index=X.days, columns=X.cols)
def gated(H=14, qn=.3):
    v = 1 / B.F["vol30"].clip(lower=.01); L, K = v.where((FR > 1 - qn) & (dist > 0)), v.where((FR <= qn) & (dist < 0))
    L, K = L.div(L.sum(axis=1).clip(lower=v.median(axis=1) * 5), axis=0).fillna(0), K.div(K.sum(axis=1).clip(lower=v.median(axis=1) * 5), axis=0).fillna(0)
    W = (.5 * L - .5 * K).rolling(H, min_periods=1).mean().shift(1).fillna(0); W["binance:BTCUSDT"] -= W.sum(axis=1); return W
for qn in (.2, .3, .5): show(f"flow book, legs gated by trend, q={qn}", B.pnl(gated(qn=qn)))
pd.DataFrame(LOG).to_csv(HERE / "improve.csv", index=False); pd.DataFrame({"bounce": r0, "flow": fl, "bounce2x": x2, "flow2x": fl2}).to_pickle(DATA / "legs.pkl")
