"""Why my numbers differ from the lab's: fixed rule, perps, hourly stop, BTC funding free; then the lab's own series with BTC funding taken off."""
import pickle
from eng import *
D = load(); rsi, E, rk = pickle.load(open(H / "data/ind.pkl", "rb")); L = pd.read_pickle(H.parent / "rescue_crypto/data/grid_perp_s.pkl")[(60, 200, 40, 336, 1)]["2020-07":"2026-11-30"]
def p(nm, r):
    r = r["2020-07":"2026-11-30"]; s = stat(r); k = pd.concat([r, L], axis=1).dropna().corr().iloc[0, 1]; print(f"{nm:34s} {float(s['cagr']):.1f} sh {float(s['sharpe']):.2f} dd {float(s['dd']):.1f} corr {k:.3f} | {s['yrs']}")
p("lab", L); p("mine", run(D, signals(D["C4"], rsi, E[200], rk))[0]); r2 = ranks(D["QV"]); s2 = signals(D["C4"], rsi, E[200], r2); p("mine, BTC keeps its rank", run(D, s2)[0])
f = pd.Series(D["F"][: len(L) * 24 + 200 * 24, D["b"]]); f = f.groupby(np.arange(len(f)) // 24).sum(); f.index = T0 + pd.to_timedelta(f.index, unit="D")
r, t, g = run(D, s2); u = (g / 20 * .5).reindex(L.index).fillna(0); print("BTC funding a year %.1f%%, average BTC long %.2f of the account" % (36525 * f["2020-07":"2026-11-30"].mean(), u.mean())); p("lab minus BTC funding", L - u * f.reindex(L.index).fillna(0)); print("share of lab signals that are BTC shorts", round((s2[1] == D["b"]).mean(), 3))
