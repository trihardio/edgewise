"""Coin ranking: a combined score per coin and day from the books' own scores (row d known at the close of UTC day d)."""
from lib import *

_S = scores("rank", "mqv", "age", "flow", "floww", "tk", "oi", "carry", "lean", "pick", "pmean", "mlb", "vol30", "ban_b", "ban_u", "ls")
close = pd.DataFrame(daily("close"))
qv = pd.DataFrame(daily("qv")).fillna(0)
isbin = coins.exchange.eq("binance").to_numpy()
# causal membership: the 100 (or 200) coins that traded most in the calendar month before
_m = qv.groupby([days.year, days.month]).transform("sum").to_numpy()
_mk = days.year.to_numpy() * 12 + days.month.to_numpy()
_first = np.r_[True, _mk[1:] != _mk[:-1]]
_prev = np.zeros_like(_m)
cur = np.zeros(_m.shape[1])
for t in range(len(days)):
    if _first[t] and t:
        cur = _m[t - 1]
    _prev[t] = cur
_prev[:, ~isbin] = 0
_rk = pd.DataFrame(np.where((_prev > 0) & close.notna().to_numpy(), _prev, np.nan)).rank(axis=1, ascending=False, method="first").to_numpy()
fine = (_S["age"] >= 30) & (_S["mqv"] >= 2e6) & close.notna().to_numpy()
TOP = {n: (_rk <= n) & fine for n in (50, 100, 150, 200)}
BAN = np.nan_to_num(np.nan_to_num(_S["ban_b"]) + np.nan_to_num(_S["ban_u"])) > 0
_S["lowvol"] = -_S["vol30"]

COMBOS = {
    "flow": ("flow",), "floww": ("floww",), "oi": ("oi",), "tk": ("tk",), "lean": ("lean",), "pick": ("pick",), "pmean": ("pmean",), "mlb": ("mlb",),
    "flow+lean": ("flow", "lean"), "flow+pmean": ("flow", "pmean"), "flow+floww": ("flow", "floww"), "oi+tk": ("oi", "tk"),
    "flow+lean+pmean": ("flow", "lean", "pmean"), "oi+tk+carry+lean": ("oi", "tk", "carry", "lean"), "flow+floww+oi+lean+pmean": ("flow", "floww", "oi", "lean", "pmean"),
    "flow+mlb": ("flow", "mlb"), "flow+lean+pmean+mlb": ("flow", "lean", "pmean", "mlb"),
    "flow+lowvol": ("flow", "lowvol"), "all+lowvol": ("flow", "lean", "pmean", "lowvol"),
}


def combined(names, mask):
    """Mean of the percentile ranks inside the slice; a missing fact counts as the middle (0.5) once the first fact exists. Ranked again, 0 to 1."""
    z, first = 0, None
    for n in names:
        p = pct(_S[n], mask)
        z = z + np.where(np.isfinite(p), p, .5)
        first = np.isfinite(p) if first is None else first | np.isfinite(p)
    return pct(np.where(mask & first, z, np.nan))
