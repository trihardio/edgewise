"""Fast path: a version's trades from the features (entry rules) and its exit map (engine outcomes per entry day).

Sequencing = the engine's: one position per coin, an entry at the next open after a signal, and the next signal no
earlier than the bar the previous trade exits on. Entries only in point-in-time member months (top 40 or top 100).
`verify.py` checks these trades against full engine runs with the same member-month entries.

Random-entry baselines (search score only; finalists get the 200-draw checks):
  any day : the same coin, any day of the same window with the version's regime true (and member, finite stop)
  same day: any other coin eligible on the same signal day (member, regime, finite stop)
z = (mean R - mean of the matched random means) / sd of the random mean, i.e. the normal approximation of the draw
test (the share of draws below the real mean ~ Phi(z)).
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import common as C  # noqa: E402
import maps as M  # noqa: E402
import search as S  # noqa: E402
import space as P  # noqa: E402

FE = M.build_features()
_X = M.build_extra()
if _X is not None:
    FE = FE.merge(_X, on=["sym", "k", "i"], how="left", validate="one_to_one")
    assert len(FE) == len(M.build_features())
_g = FE.groupby(["sym", "k"], sort=False)["t"]
FE["et"] = _g.shift(-1)                                   # entry bar = the next bar of the same listing
_em = FE["et"].dt.strftime("%Y-%m").fillna("")
for n in (40, 100):
    pairs = {(s, m) for m, v in C.members(n).items() for s in v}
    FE[f"m{n}"] = pd.MultiIndex.from_arrays([FE["sym"], _em]).isin(list(pairs))
SYMC = FE["sym"].astype("category").cat.codes.to_numpy()
KK, II = FE["k"].to_numpy(), FE["i"].to_numpy()
ET = FE["et"].to_numpy()
SYMA, TT = FE["sym"].to_numpy(), FE["t"].to_numpy()
CONF = {"L": FE[[f"CL{j}" for j in range(5)]].sum(axis=1).to_numpy(), "S": FE[[f"CS{j}" for j in range(5)]].sum(axis=1).to_numpy()}
_POS = pd.Series(np.arange(len(FE)), index=pd.MultiIndex.from_arrays([FE["sym"], FE["k"], FE["i"]]))
_MAPS: dict[str, tuple[np.ndarray, np.ndarray]] = {}
_COL: dict[str, np.ndarray] = {}
_POOL: dict[tuple, tuple] = {}


def col(name: str) -> np.ndarray:
    if name not in _COL:
        _COL[name] = FE[name].to_numpy(bool)
    return _COL[name]
TRAIN_LO = pd.Timestamp("2017-08-17", tz="UTC")


def exit_arrays(x: dict) -> tuple[np.ndarray, np.ndarray]:
    key = P.xid(x)
    if key not in _MAPS:
        m = M.build_map(x)
        R, XI = np.full(len(FE), np.nan), np.full(len(FE), -1, dtype=np.int64)
        pos = _POS.reindex(pd.MultiIndex.from_arrays([m["sym"], m["k"], m["i"]])).to_numpy()
        assert not np.isnan(pos).any()
        pos = pos.astype(np.int64)
        R[pos], XI[pos] = m["r"].to_numpy(float), m["xi"].to_numpy(np.int64)
        _MAPS[key] = (R, XI)
    return _MAPS[key]


def need_rows(v: dict, which: str) -> np.ndarray:
    """Rows a version's stats read from its exit map: member month, regime true, inside the window."""
    v = P.full(v)
    return col(f"m{v['uni']}") & regime(v) & in_window(ET, which, v)


def ensure(vs: list[dict], which: str) -> None:
    """Fill every exit map these versions use with the rows they read (main process, before workers start)."""
    import maps as M
    groups: dict[str, tuple[dict, np.ndarray]] = {}
    seen: set = set()
    for v in vs:
        v = P.full(v)
        x = P.exit_cfg(v)
        k = P.xid(x)
        sig = (k, v["uni"], v["mkt"], v["side"], str(S.train_end(v)))
        if sig in seen:
            continue
        seen.add(sig)
        m = need_rows(v, which)
        groups[k] = (x, m if k not in groups else groups[k][1] | m)
    for k, (x, m) in groups.items():
        p = np.flatnonzero(m)
        M.build_map(x, need=pd.DataFrame({"sym": SYMA[p], "k": KK[p], "i": II[p]}))
        _MAPS.pop(k, None)


def regime(v: dict) -> np.ndarray:
    v = P.full(v)
    if v["mkt"] == "none":
        return np.ones(len(FE), bool)
    return col(f"{'ML' if v['side'] == 'L' else 'MS'}:{v['mkt']}")


def base_mask(v: dict) -> np.ndarray:
    """Eligible signal days: member month, regime true, a simulated (finite-stop) entry in the exit map."""
    v = P.full(v)
    R, _ = exit_arrays(P.exit_cfg(v))
    return col(f"m{v['uni']}") & regime(v) & ~np.isnan(R)


def signal_mask(v: dict) -> np.ndarray:
    v = P.full(v)
    pre = "L:" if v["side"] == "L" else "S:"
    m = base_mask(v) & (CONF[v["side"]] >= v["ms"])
    for c in v["conds"]:
        m &= col(pre + c)
    return m


def trades(v: dict) -> pd.DataFrame:
    v = P.full(v)
    R, XI = exit_arrays(P.exit_cfg(v))
    cand = np.flatnonzero(signal_mask(v))
    sel, last, nf = [], (-1, -1), -1
    for p in cand:
        key = (SYMC[p], KK[p])
        if key != last:
            last, nf = key, -1
        if II[p] >= nf:
            sel.append(p)
            nf = XI[p]
    sel = np.asarray(sel, dtype=np.int64)
    return pd.DataFrame({"pos": sel, "symbol": SYMA[sel], "sig_t": TT[sel],
                         "entry_time": ET[sel], "r": R[sel]})


ET_I = pd.DatetimeIndex(FE["et"])
_WIN: dict[tuple, np.ndarray] = {}


def in_window(et: np.ndarray | pd.Series, which: str, v: dict) -> np.ndarray:
    if et is ET:  # the whole feature frame: cached per window and training end
        key = (which, str(S.train_end(v)) if which == "train" else "")
        if key not in _WIN:
            _WIN[key] = in_window(ET_I, which, v)
        return _WIN[key]
    if len(et) == 0:
        return np.zeros(0, bool)
    et = pd.to_datetime(et, utc=True)
    if which == "train":
        return np.asarray((et >= TRAIN_LO) & (et < S.train_end(v) + pd.Timedelta("1D")))
    return np.asarray((et >= C.VAL_START) & (et < C.VAL_END + pd.Timedelta("1D")))


def baselines(v: dict, T: pd.DataFrame, which: str) -> dict:
    """Matched random-entry means and the z of the real mean against them (normal approximation of the draws)."""
    v = P.full(v)
    if T.empty:
        return {"z_any": None, "z_same": None}
    key = (P.xid(P.exit_cfg(v)), v["mkt"], v["side"], v["uni"], which, str(S.train_end(v)))
    if key not in _POOL:
        R, _ = exit_arrays(P.exit_cfg(v))
        ok = base_mask(v) & in_window(ET, which, v)
        pool = pd.DataFrame({"sym": SYMA[ok], "t": TT[ok], "r": R[ok]})
        g = pool.groupby("sym")["r"].agg(["mean", "var", "count"])
        d = pool.groupby("t")["r"].agg(["sum", "count"])
        d["sq"] = pool.assign(q=pool["r"] ** 2).groupby("t")["q"].sum()
        _POOL[key] = (g, d)
    g, d = _POOL[key]
    out = {}
    a = g.reindex(T["symbol"])
    mu, var = a["mean"].to_numpy(), a["var"].fillna(0).to_numpy()
    n = len(T)
    out["any_base"] = float(np.nanmean(mu))
    sd = np.sqrt(np.nansum(var)) / n
    out["z_any"] = float((T["r"].mean() - np.nanmean(mu)) / sd) if sd > 0 else None
    b = d.reindex(T["sig_t"])
    cnt = b["count"].to_numpy() - 1                       # other coins: leave the trade's own coin out
    r_self = T["r"].to_numpy()
    s1, s2 = b["sum"].to_numpy() - r_self, b["sq"].to_numpy() - r_self ** 2
    okc = cnt >= 1
    m_same = np.where(okc, s1 / np.maximum(cnt, 1), np.nan)
    v_same = np.where(cnt >= 2, (s2 - s1 ** 2 / np.maximum(cnt, 1)) / np.maximum(cnt - 1, 1), 0.0)
    out["same_base"] = float(np.nanmean(m_same))
    sd2 = np.sqrt(np.nansum(v_same[okc])) / okc.sum() if okc.sum() else 0
    out["z_same"] = float((r_self[okc].mean() - np.nanmean(m_same)) / sd2) if sd2 > 0 else None
    out["same_no_peer"] = int((~okc).sum())
    return out


def stats(v: dict, which: str = "train", with_base: bool = True) -> dict:
    T = trades(v)
    T = T[in_window(T["entry_time"], which, v)]
    st = C.r_stats(T["r"].to_numpy())
    tt, nd = C.t_by_day(T.assign(entry_time=pd.to_datetime(T["entry_time"]))) if len(T) >= 3 else (float("nan"), 0)
    yrs = ((S.train_end(v) - TRAIN_LO).days if which == "train" else (C.VAL_END - C.VAL_START).days + 1) / 365.25
    out = {**st, "t_day": round(tt, 3) if np.isfinite(tt) else None, "days": nd, "per_yr": round(len(T) / yrs, 1),
           "coins": int(T["symbol"].nunique()),
           "years": {int(y): [int(len(g)), round(float(g.mean()), 3)]
                     for y, g in T.groupby(pd.to_datetime(T["entry_time"]).dt.year)["r"]}}
    if with_base and len(T) >= 3:
        out |= {k: (round(x, 3) if isinstance(x, float) else x) for k, x in baselines(v, T, which).items()}
    return out
