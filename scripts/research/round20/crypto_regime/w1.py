"""Weight rules side by side, all from earlier data, chained 2023 to Nov 2026. Weekly decisions, Monday 00:00 UTC."""
import numpy as np, pandas as pd
from lib import *
R = books()[:"2026-11-30"]; F = pd.read_parquet(D / "facts.parquet")
DAYS = pd.date_range("2022-01-01", "2026-11-30"); T0 = "2023-01-01"
WK = DAYS[DAYS.day_of_week == 0]
VOL = {}                                                            # January sizes: every earlier day, 15% prior worth half a year
for y in range(2022, 2027):
    q = R[:f"{y - 1}-12-30"]; n = q.notna().sum(); VOL[y] = np.sqrt((q.pow(2).sum() * 365 + 182 * .15 ** 2) / (n + 182))
V = pd.DataFrame({d: VOL[d.year] for d in WK}).T
def norm(w): return w.div(w.sum(axis=1), axis=0)
BASE = norm(1 / V)
def daily(w): return w.reindex(DAYS).ffill().fillna(0)
def ev(w, nm, kind="weights", quiet=False, k=1): return log(kind, nm, run(daily(w), R.reindex(DAYS), k)[T0:], quiet)
Rl = R.shift(2).reindex(DAYS); Fl = F.shift(1).reindex(DAYS)        # what a decision on day d may see
if __name__ == "__main__":
    ev(BASE * 0 + 1 / 9, "equal units"); ev(BASE, "equal risk, January (base)")
    for n in (60, 120, 250): ev(norm(1 / (Rl.rolling(n, min_periods=30).std().loc[WK] * 365 ** .5).fillna(.15).clip(lower=.05)), f"equal risk, trailing {n}d")
    pv = (R[NM].fillna(0) * BASE.reindex(DAYS).ffill().fillna(0)).sum(axis=1)
    for n in (20, 60): s = pv.shift(2).rolling(n).std() * 365 ** .5; ev(BASE.mul((.07 / s.loc[WK]).clip(upper=2).fillna(1), axis=0), f"base x whole-book vol target {n}d", "voltarget")
    U = Rl / (V.reindex(DAYS).ffill() / 365 ** .5)                  # book returns in units of their own risk
    for n in (30, 60, 90, 180, 365):
        t = U.rolling(n, min_periods=20).mean().loc[WK] * n ** .5   # t-statistic of the last n days
        ev(BASE * (t > 0), f"book on if last {n}d up", "bookmom"); ev(norm(BASE * (1 + .5 * t.clip(-2, 2)).fillna(1)), f"book tilt by last {n}d", "bookmom"); ev(norm(BASE * (1 - .5 * t.clip(-2, 2)).fillna(1)), f"book tilt AGAINST last {n}d", "bookmom")
    # one fact at a time, whole portfolio on when the fact is on the good side of its trailing two-year median, side picked by hand from the map = in-sample ceiling
    P = Fl.rolling(730, min_periods=180).rank(pct=True).loc[WK]
    o = {}
    for f in F:
        for sgn in (1, -1): o[f, sgn] = ev(BASE.mul(1 + sgn * 2 * (P[f].fillna(.5) - .5), axis=0), f"size by {f} {sgn:+d}", "onefact", True)["sr"]
    o = pd.Series(o).unstack().round(2); print("size the whole mix by one fact, Sharpe with + and - sign"); print(o.T.to_string())
