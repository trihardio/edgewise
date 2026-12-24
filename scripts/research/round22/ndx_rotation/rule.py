"""Strongest Few, simple form, written again from the words of the report with nothing but closes: today's list from a table of dividend-adjusted closes.
wanted(close, index, member) -> weights on the last evening. close: date x ticker, index: QQQ on the same dates, member: date x ticker, True while the stock is in the Nasdaq-100. Needs about 2 years of closes before the first list (274 sessions for the measures, a year so that kept names settle)."""
import numpy as np, pandas as pd
NAMES, KEEP, FLOOR = 3, 9, .03
def measures(close, index):
    x = np.log(close.ffill()); r = close.ffill().pct_change(); q = index.pct_change(); mean = lambda a, n, m: a.rolling(n, min_periods=m).mean()
    beta = (mean(r.mul(q, axis=0), 126, 100) - mean(r, 126, 100).mul(q.rolling(126, min_periods=100).mean(), axis=0)).div(q.rolling(126, min_periods=100).var(), axis=0); own = r - beta.shift(1).mul(q, axis=0)          # the move the index does not explain
    return [x - x.shift(126), x.shift(21) - x.shift(126), mean(own, 105, 80).shift(21) / own.rolling(252, min_periods=126).std()]
def wanted(close, index, member, start=275):
    ranks = [m.where(member).rank(axis=1, ascending=False).to_numpy() for m in measures(close, index)]; r = close.ffill().pct_change().fillna(0).to_numpy(); n = len(close); w = np.zeros((3, 5, close.shape[1]))
    for t in range(start, n):
        w *= 1 + r[t]; s = w.sum(2, keepdims=True); w = np.divide(w, s, out=np.zeros_like(w), where=s > 0); day = t % 5          # each fifth of the money has its own turn
        for i, rk in enumerate(ranks):
            order = np.argsort(np.where(np.isfinite(rk[t]), rk[t], np.inf)); held = [k for k in order[:KEEP] if w[i, day, k] > 0 and np.isfinite(rk[t, k])][:NAMES]; new = held + [k for k in order[:2 * NAMES] if k not in held][:NAMES - len(held)]; w[i, day] = 0; w[i, day, new] = 1 / NAMES
    out = w.mean((0, 1)); out[out < FLOOR] = 0; return pd.Series(out / out.sum(), close.columns).loc[lambda v: v > 0].sort_values(ascending=False)
if __name__ == "__main__":          # self-check: rebuilds the research list of three evenings from closes cut off at that evening
    from book import days, R, M, NAME, qqq, z
    from picks import simple, atleast
    d = pd.to_datetime(days); P = pd.DataFrame(np.exp(np.cumsum(np.log1p(R), 0)), d).where(np.isfinite(z["P"]).cumsum(0) > 0); Q = pd.Series(np.cumprod(1 + qqq), d); S = atleast(simple(), FLOOR)
    for day in ("2018-06-29", "2022-11-30", "2026-12-21"):
        t = int(np.searchsorted(d, pd.Timestamp(day))); a = t - 700; a -= (a - (np.flatnonzero(d >= "2011-01-01")[0] - 1)) % 5; v = wanted(P.iloc[a:t + 1], Q.iloc[a:t + 1], pd.DataFrame(M, d).iloc[a:t + 1], start=300); f = pd.Series(S[t]).loc[lambda x: x > 0].sort_values(ascending=False); show = lambda s: [(str(NAME[k]), round(float(x), 2)) for k, x in s.items()]
        gap = float(v.reindex(range(len(NAME))).fillna(0).sub(pd.Series(S[t]), fill_value=0).abs().sum() / 2); print(day, "rebuilt", show(v), "| research", show(f), "| share that differs", round(gap, 3)); assert gap < .1, "the rebuilt list is another list"
    print("self-check passed")
