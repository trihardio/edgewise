"""Stress the rolling listing chain on the own engine: costs, stop slippage, delay, liquidity, hedge, concentration, no selection."""
import pickle
from a2 import *
res = pickle.load(open(H / "data/grid.pkl", "rb")); r0, pk = roll(res); res = {k: v.tz_localize(None) for k, v in res.items()}; r0.index = r0.index.tz_localize(None)
c = candidates(); h = hedge(); mix = mixh(); alt = (h.alt - .00105 * h.turn).to_numpy(); btc = h.btc.to_numpy()
def chain(hd=mix, hk=1., pre=None, bk={}, pk=pk, post=None, **kw):
    out, T, memo = [], [], {}
    for Y, g in pk:
        if g not in memo:
            s = pick(c, g[0], g[1], g[2], g[4]); s = s if pre is None else pre(s)
            t = trades(s, **{**EX[g[3]], **kw}); t = t if post is None else post(t); memo[g] = (book(t, hd, .00105 * hk, **bk)[0], t)
        out.append(memo[g][0][str(Y)]); t = memo[g][1]; yr = (D0 + pd.to_timedelta(t.day, unit="D")).dt.year; T.append(t[yr == Y])
    return pd.concat(out).tz_localize(None), pd.concat(T)
def p(n, r):
    s = stats(r); print(f"{n:26s} {float(s['cagr']):6.1f} sr {float(s['sharpe']):.2f} dd {float(s['dd']):.1f}", " ".join(str(int(v)) for v in s["years"].values()), flush=True)
if __name__ == "__main__":
    r, T = chain(); p("chain", r); assert abs(r - r0).max() < 1e-9
    r.index.name = "date"; r.rename("ret").round(8).to_csv(H / "returns_listing_short_review.csv")
    lab = pd.read_csv(H.parent / "shorts/returns_listing_short.csv", index_col=0, parse_dates=True).ret
    print("trades", len(T), "coins", T.k.nunique(), "R", round(T.R.mean(), 3), "corr with lab daily", round(r.corr(lab), 3))
    p("lab csv", lab)
    p("2x costs", chain(hk=2, slip=2.)[0]); p("stop slip 1%", chain(extra=.01)[0]); p("stop slip 3%", chain(extra=.03)[0]); p("enter 1h late", chain(delay=1)[0]); p("enter 6h late", chain(delay=6)[0])
    for v in (1e6, 3e6, 1e7): p(f"volume over {v/1e6:.0f}m", chain(pre=lambda s: s[s.qv14 > v])[0])
    for n, x in (("no hedge", None), ("btc hedge", btc), ("alt hedge", alt)): p(n, chain(hd=x)[0])
    p("Binance only", chain(pre=lambda s: s[M.key.to_numpy()[s.k].astype(str).astype("U7") == "binance"])[0]); p("Bybit only", chain(pre=lambda s: s[M.key.to_numpy()[s.k].astype(str).astype("U5") == "bybit"])[0])
    p("one trade a coin", chain(reenter=False)[0])
    p("mean of all 360", sum(v["2022":] for v in res.values()) / 360)
    a = pd.DataFrame({"r": r, "b": h.btc.tz_localize(None).reindex(r.index), "a": h.alt.tz_localize(None).reindex(r.index)}).dropna()
    A = np.column_stack([np.ones(len(a)), a.b, a.a]); co, *_ = np.linalg.lstsq(A, a.r, rcond=None); e = a.r - A @ co
    se = (e.var() * np.linalg.inv(A.T @ A)[0, 0]) ** .5; print("alpha %/yr", round(co[0] * 36525, 1), "t", round(co[0] / se, 2), "beta btc", round(co[1], 2), "alt", round(co[2], 2))
    p("without best year", r[r.index.year != 2025]); s = r.sort_values(ascending=False); p("without best 10 days", r.drop(s.index[:10]))
    m = (1 + r).groupby(r.index.to_period("M")).prod() - 1; print("months up", round((m > 0).mean(), 2), "worst", round(m.min(), 3), "last 12", (m[-12:] * 100).round(1).tolist())
