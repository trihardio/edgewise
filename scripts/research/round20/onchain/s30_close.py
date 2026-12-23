"""Closing numbers: the drain book's picks for the first half of 2027, both survivors at 1x, 2x, 3x with the chance of losing half, weeks as the independent unit, and the two together."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from lib import H, D, st, yr, ex_best
from drainlib import U, IDX, SIG, HS, weights, pnl
WP = {(e, n, h): weights(s, h, True) for (e, n), s in SIG.items() for h in HS}; R = pd.DataFrame({"/".join(map(str, k)): pnl(w, 1, True) for k, w in WP.items()}); top = (R.mean() / R.std()).nlargest(5).index; print("picks for January 2027:", {k: st(R[k])["sh"] for k in top}); a, b = (sum(WP[k][i] for k in WP if "/".join(map(str, k)) in top) / 5 for i in (0, 1)); w = pd.Series(a[-1] - b[-1], U); print("on 22 December, long", (w.nlargest(8) * 100).round(1).to_dict(), "short", (w.nsmallest(8) * 100).round(1).to_dict())
def half(x, l, n=4000, days=1095, fin=.10): r = (x * l - max(l - 1, 0) * fin / 365).to_numpy(); g = np.random.default_rng(1); s = g.integers(0, len(r) - 20, (n, days // 20 + 1)); p = np.cumprod(1 + r[(s[:, :, None] + np.arange(20)).reshape(n, -1)[:, :days]], axis=1); return round(float((p.min(axis=1) < .5).mean()) * 100, 1)
rd = lambda f: pd.read_csv(f, index_col=0, parse_dates=True).ret  # noqa: E731
S = {"exchange drain, rolling": rd(H / "returns_exchange_drain.csv"), "ETF flow, rolling best 10": rd(H / "returns_etf_flow_follow.csv"), "ETF flow, average of all": rd(D / "etf_all.csv")}; S["ETF flow, average of all"].rename("ret").to_csv(H / "returns_etf_flow_average.csv")
for n, x in S.items():
    wk = x.resample("W").sum(); print(n, "| days", len(x), "weeks", len(wk), "t on weeks %.2f" % (wk.mean() / wk.std() * len(wk) ** .5), "| days up %.0f%% weeks up %.0f%%" % ((x > 0).mean() * 100, (wk > 0).mean() * 100), "| ex best year", ex_best(x))
    for l in (1, 2, 3): y = x * l - max(l - 1, 0) * .10 / 365; print(f"   {l}x", st(y), yr(y), "lose half in 3 years %", half(x, l))
c = pd.concat([S["exchange drain, rolling"], S["ETF flow, average of all"]], axis=1).dropna(); c.columns = ["d", "e"]; m = c.d * .7 + c.e * .3; print("correlation of the two %.2f" % c.corr().iloc[0, 1], "| 70/30 mix", st(m), yr(m))
