"""A standing crash position: bitcoin puts, 7 days, 10% or 15% under the price, rolled every day in sevenths so that no start day matters, on the size of the long leg (0.5 a crypto dollar at 1x). Priced with Black-Scholes at last 30 days' swings + 10 points (no option history on disk: a guess, real crash puts cost more).
And a standing short in small coins: the long leg cut by a tenth is rule "longs x0.9" of r1.py."""
from cg import *; from math import erf
N = np.vectorize(lambda x: .5 * (1 + erf(x / 2 ** .5))); c = pd.Series(np.load(D / "feat.npz")["c"][:, IX["BTCUSDT"]].astype(float), DAYS)["2021-06":]; v = np.log(c).diff().rolling(30).std() * 365 ** .5 + .10; T = 7 / 365
for k in (.9, .85):
    d1 = (np.log(1 / k) + v ** 2 / 2 * T) / (v * T ** .5); p = k * N(-(d1 - v * T ** .5)) - N(-d1); pay = np.maximum(k - c.shift(-7) / c, 0); r = (pay - p).dropna(); y = r.groupby(r.index.year).mean() * 365 / 7 * .5 * 100
    s, vv = .84, v["2025-10-10"] + .4; d = (np.log(s / k) + vv ** 2 / 2 * T) / (vv * T ** .5); val = k * N(-(d - vv * T ** .5)) - s * N(-d); print(f"put at {100*k:.0f}%: premium {100*np.nanmean(p):.2f}% a week, result a year in % of the crypto money {r.mean()*365/7*50:.1f}, by year {y.round(1).to_dict()}; worth on 10 Oct 2025 at bitcoin -16%, swings +40 points: {50*val:.1f}% of the crypto money against a mark of 20.3% and a final loss of 4.6% if all shorts are lost")
