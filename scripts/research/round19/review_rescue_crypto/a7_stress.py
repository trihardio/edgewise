"""Fill delay, liquidity, concentration, bars, exposure. All with BTC funding charged unless said."""
import pickle
from eng import *
D = load(); rsi, E, rk = pickle.load(open(H / "data/ind.pkl", "rb")); C = D["C4"]; hs, js, rs = S = signals(C, rsi, E[200], rk)
def p(nm, r): s = stat(r); print(f"{nm:28s} cagr {float(s['cagr']):.1f} sh {float(s['sharpe']):.2f} dd {float(s['dd']):.1f} | {s['yrs']}")
r, t, g = run(D, S, btc_fund=True); p("base", r)
for d in (1, 4): p(f"fill {d}h late", run(D, (hs + d, js, rs), btc_fund=True)[0])
p("coin leg only", run(D, S, hedge=False)[0]); p("slip 30bps coin", run(D, S, btc_fund=True, cc=.0035)[0])
b = pd.Series(D["O"][::24, D["b"]].astype(float)); b.index = T0 + pd.to_timedelta(np.arange(len(b)), unit="D"); b = b.pct_change().shift(-1)
U = pd.DataFrame(D["O"][::24]).pct_change(fill_method=None).shift(-1).where(rk <= 40).mean(axis=1); U.index = b.index; X = pd.concat([r, b, U - b], axis=1, keys="r b a".split()).dropna()
A = np.column_stack([np.ones(len(X)), X.b, X.a]); c, *_ = np.linalg.lstsq(A, X.r, rcond=None); e = X.r - A @ c; se = np.sqrt(np.diag(np.linalg.inv(A.T @ A)) * e.var())
print("beta BTC %.3f, beta alt-minus-BTC %.3f, alpha %.1f%% a year (t %.2f), R2 %.2f" % (c[1], c[2], 36500 * c[0], c[0] / se[0], 1 - e.var() / X.r.var()))
p("50% short alts vs BTC static", (-.5 * X.a)); p("trades with best year out", r[r.index.year != 2025])
q = t.sort_values("pnl"); print("sum pnl %.2f top20 %.2f bottom20 %.2f" % (t.pnl.sum(), q.pnl.tail(20).sum(), q.pnl.head(20).sum())); m = t.groupby(t.t0.dt.strftime("%Y-%m")).pnl.sum().sort_values(); print("months", len(m), "best", m.tail(4).round(2).to_dict(), "worst", m.head(3).round(2).to_dict())
print("fold trades", t.sort_values("ret").head(4)[["sym", "t0", "why", "ret"]].values.tolist()); print("coins", t.sym.nunique(), "dead coins traded", (D["last"][t.coin] < D["last"].max() - 800).sum(), "entry bar > 40% move 4h:", int((np.abs(C[t.h0 // 4 - 1, t.coin] / C[np.maximum(t.h0 // 4 - 2, 0), t.coin] - 1) > .4).sum()))
