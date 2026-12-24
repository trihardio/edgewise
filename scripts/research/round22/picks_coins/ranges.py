"""How far a coin usually travels in a week: SG[d, i] = its usual 7-day move (log, the app's 1-week mix of config/horizons/coin.json), and `level`: the price distance that a share q
of earlier coin-weeks did not touch. The shares are measured on the years before the signal's year only."""
import json

from rank import *

_cfg = json.loads((RS.parents[1] / "config/horizons/coin.json").read_text(encoding="utf-8"))["families"]["coin"]["spans"]["1w"]
_x = np.log(close.clip(lower=1e-12))
_r2 = _x.diff() ** 2
_a, _b, _rest = _cfg["mix"]
_long = _r2.ewm(halflife=756, min_periods=20).mean() if _rest == "slow" else _r2.expanding(20).mean()
SG = np.sqrt(7 * (_a * _r2.ewm(alpha=.06, min_periods=20).mean() + _b * _r2.ewm(halflife=63, min_periods=20).mean() + (1 - _a - _b) * _long)).to_numpy("float32")
_F = np.load(H / "data/fwd.npz")
_up, _dn = np.log1p(_F["mfe7"]) / SG, np.log1p(np.maximum(_F["mae7"], -.99)) / SG
YR = days.year.to_numpy()
_Q = {}
for _y in range(2021, 2027):
    _m = (np.arange(len(days)) < days.get_loc(pd.Timestamp(f"{_y}-01-01")) - 9)[:, None] & TOP[200]
    _Q[_y] = tuple(np.sort(v[_m][np.isfinite(v[_m])]) for v in (_up, _dn))


def level(d, i, side, kind, q, h=7):
    """Distance from the entry as a share of price. kind "stop" = against the trade, "target" = with it. h days: scaled by the square root of time."""
    above = (side > 0) == (kind == "target")
    z = np.empty(len(d))
    for y in np.unique(YR[d]):
        z[YR[d] == y] = np.quantile(_Q[y][0], q) if above else np.quantile(_Q[y][1], 1 - q)
    return np.minimum(np.abs(np.expm1(z * SG[d, i] * (h / 7) ** .5)), 9 if above else .95)
