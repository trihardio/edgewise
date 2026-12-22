"""Runners for X1 and X2 over every coin (4 worker processes), slices, controls, tables.

Window guard: `run_x1(..., window=...)` / `run_x2(..., window=...)` keep only trades whose entry falls in the window;
"validation" is refused until FREEZE.md exists in this folder.
"""
from __future__ import annotations

import os
import zlib
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import lib  # noqa: E402
import listing  # noqa: E402
import x1  # noqa: E402
import x2  # noqa: E402

WORKERS = 2   # round17 brief: at most 2 processes
_REG = None


def _reg():
    global _REG
    if _REG is None:
        _REG = lib.regimes()
    return _REG


def coins() -> pd.DataFrame:
    u = lib.universe()
    keep = u["use_series"].astype(bool) & ~u["not_a_coin"].astype(bool)
    if "exclude_suggested" in u:
        keep &= ~u["exclude_suggested"].astype(bool)
    u = u[keep].copy()
    u["cls"] = [lib.coin_class(s) for s in u["symbol"]]
    return u.reset_index(drop=True)


def _guard(window: str) -> None:
    if window in ("validation", "all") and not (lib.HERE / "FREEZE.md").exists():
        raise RuntimeError("validation is read only after FREEZE.md exists")


def _in_window(t: pd.Series, strat: str, window: str) -> np.ndarray:
    sl = lib.slice_x1(t) if strat == "x1" else lib.slice_x2(t)
    if window == "all":
        return np.ones(len(t), bool)
    if window == "design":
        return np.isin(sl, ["choose", "check"])
    return sl == window


def _fund(exchange: str, sym: str, start, end) -> tuple[pd.Series, str]:
    f = lib.funding(exchange, sym)
    if f is None or f.empty:
        return lib.fallback_funding(start, end), "fallback"
    return f, "real"


# ── X1 ───────────────────────────────────────────────────────────────────────────────────────────────────────────
def _x1_worker(a: dict) -> pd.DataFrame:
    row, ver, window, k = a["row"], a["ver"], a["window"], a["k"]
    df = lib.bars(row["exchange"], row["symbol"], "15m", row.get("last_traded_bar"), row.get("first_traded_bar"))
    if df is None or len(df) < 96 * 20:
        return pd.DataFrame()
    fund, src = _fund(row["exchange"], row["symbol"], df.index[0], df.index[-1])
    cn = x1.Coin(row["symbol"], df, 15, lib.FEE[row["exchange"]], lib.SLIP[row["cls"]], fund, _reg(), row["exchange"])
    if cn.ndays < 16:
        return pd.DataFrame()
    v = x1.Ver(**ver)
    sl = (lib.slice_x1(pd.Series(cn.days)))
    if window == "design":
        ok = np.isin(sl, ["choose", "check"])
    elif window == "all":
        ok = np.ones(cn.ndays, bool)
    else:
        ok = sl == window
    days = np.flatnonzero(ok)
    forced = a.get("forced")
    day_ok = None
    if a.get("tier_ok") is not None:      # tier gate: allowed tiers per month, point in time
        day_ok = _tier_days(row, cn.days, a["tier_ok"])
    t = x1.frame(x1.run_coin(cn, v, k, days=days, forced=forced, day_ok=day_ok), cn)
    if a.get("make_controls") and not t.empty:
        return _x1_controls(cn, v, k, t, ok, a["make_controls"])
    if t.empty:
        return t
    t["fund_src"] = src
    return t


def _tier_days(row: dict, days: pd.DatetimeIndex, allowed: tuple) -> np.ndarray:
    tiers = lib.rank_tier(pd.Series([row["exchange"]] * len(days)), pd.Series([row["symbol"]] * len(days)),
                          pd.Series(days))
    return np.isin(tiers, allowed)


def _x1_controls(cn, v, k, t: pd.DataFrame, ok: np.ndarray, seed: int) -> pd.DataFrame:
    """(a) random: same coin, side and decision bar (hour), a random allowed day with the same regime label;
    (b) shift: the same entry moved 1-7 days later (kept only if that day is allowed)."""
    rng = np.random.default_rng(zlib.crc32(cn.sym.encode()) + seed)
    out = []
    allowed = np.flatnonzero(ok)
    reg = cn.reg
    fa, fb = [], []
    for r in t.itertuples():
        pool = allowed[reg[allowed] == reg[r.day]]
        if len(pool):
            fa.append((int(rng.choice(pool)), int(r.j), int(r.side)))
        d2 = int(r.day) + int(rng.integers(1, 8))
        if d2 < cn.ndays and ok[d2]:
            fb.append((d2, int(r.j), int(r.side)))
    for name, fl in (("ctl_random", fa), ("ctl_shift", fb)):
        if fl:
            c = x1.frame(x1.run_coin(cn, v, k, forced=fl), cn)
            if not c.empty:
                c["ctl"] = name
                out.append(c)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


def run_x1(ver: x1.Ver, window: str, k: float = 1.0, rows: pd.DataFrame | None = None, controls: int = 0,
           tier_ok: tuple | None = None) -> pd.DataFrame:
    _guard(window)
    rows = coins() if rows is None else rows
    vd = asdict(ver)
    for kk in ("sides", "regimes", "fast_ok", "weekdays", "tiers"):
        if vd.get(kk) is not None:
            vd[kk] = tuple(vd[kk])
    args = [{"row": r, "ver": vd, "window": window, "k": k, "make_controls": controls, "tier_ok": tier_ok}
            for r in rows.to_dict("records")]
    with ProcessPoolExecutor(WORKERS) as ex:
        parts = [p for p in ex.map(_x1_worker, args, chunksize=4) if not p.empty]
    if not parts:
        return pd.DataFrame()
    t = pd.concat(parts, ignore_index=True)
    return _annotate(t, rows, "x1", window)


# ── X2 ───────────────────────────────────────────────────────────────────────────────────────────────────────────
def listing_day(row: dict) -> tuple[pd.Timestamp | None, str]:
    if row["exchange"] == "binance":
        f, pair = listing.binance_listing(row["symbol"])
        return f, ("binance_spot:" + pair) if f is not None else "no_spot_pair"
    f = row.get("first_traded_bar")
    if f is None or pd.isna(f):
        return None, "no_bars"
    return pd.Timestamp(f).tz_convert("UTC") if pd.Timestamp(f).tzinfo else pd.Timestamp(f, tz="UTC"), "bybit_first_bar"


def _x2_worker(a: dict) -> pd.DataFrame:
    row, p, window, k = a["row"], a["p"], a["window"], a["k"]
    lst, how = listing_day(row) if a.get("listing_fn") is None else a["listing_fn"](row)
    if lst is None:
        return pd.DataFrame()
    h1 = lib.bars(row["exchange"], row["symbol"], "1h", row.get("last_traded_bar"), row.get("first_traded_bar"))
    if h1 is None or h1.empty:
        return pd.DataFrame()
    if os.environ.get("SEAL"):      # round17: design re-run never loads bars past the exits of design trades
        h1 = h1[h1.index < lib.X2_CUT + pd.Timedelta(days=90)]
    d = x2.daily(h1)
    if len(d) < 6:
        return pd.DataFrame()
    fund, src = _fund(row["exchange"], row["symbol"], d.index[0], d.index[-1] + pd.Timedelta(days=1))
    P = x2.P(**p)
    if a.get("gates"):
        P.extra = {"gates": {g: GATES[g] for g in a["gates"]}}
    if os.environ.get("SEAL"):      # no signal whose entry would be on or after the cut
        P.extra = {"gates": {**P.extra.get("gates", {}), "seal": lambda d, age: d.index < lib.X2_CUT - pd.Timedelta(days=1)}}
    slip = lib.SLIP[row["cls"]]
    fee = lib.FEE[row["exchange"]]
    t = pd.DataFrame(x2.run(d, lst, P, fee, slip, mode="real", fund=None if src == "fallback" else fund, k=k,
                            sym=row["symbol"]))
    if a.get("make_controls"):
        if t.empty:
            return t
        return _x2_controls(d, lst, P, fee, slip, fund, src, k, row["symbol"], t, a["make_controls"], window)
    if t.empty:
        return t
    t["fund_src"] = src
    t["listing_src"] = how
    return t


def _x2_controls(d, lst, P, fee, slip, fund, src, k, sym, t, seed, window) -> pd.DataFrame:
    rng = np.random.default_rng(zlib.crc32(sym.encode()) + seed)
    reg = _reg()["regime"].reindex(d.index - pd.Timedelta(days=1)).fillna("none").to_numpy(object)
    sl = lib.slice_x2(pd.Series(d.index + pd.Timedelta(days=1)))   # the entry day (signal day + 1)
    ok = _in_window_arr(sl, window)
    pos = {ts: i for i, ts in enumerate(d.index)}
    out = []
    for name in ("ctl_random", "ctl_shift", "ctl_month"):   # month: round17 brief
        s = np.zeros(len(d), bool)
        for r in t.itertuples():
            i = pos.get(r.sig_day)
            if i is None:
                continue
            if name == "ctl_random":
                pool = np.flatnonzero(ok & (reg == reg[i]))
                pool = pool[pool < len(d) - 1]
                if len(pool):
                    s[int(rng.choice(pool))] = True
            elif name == "ctl_month":          # same coin, side, entry year-month, any regime
                m = (d.index + pd.Timedelta(days=1)).strftime("%Y-%m")
                pool = np.flatnonzero(ok & (m == m[i]))
                pool = pool[pool < len(d) - 1]
                if len(pool):
                    s[int(rng.choice(pool))] = True
            else:
                i2 = i + int(rng.integers(1, 8))
                if i2 < len(d) - 1 and ok[i2]:
                    s[i2] = True
        c = pd.DataFrame(x2.run(d, lst, P, fee, slip, mode="real", fund=None if src == "fallback" else fund, k=k,
                                sym=sym, sig_override=s))
        if not c.empty:
            c["ctl"] = name
            out.append(c)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


def _in_window_arr(sl: np.ndarray, window: str) -> np.ndarray:
    if window == "all":
        return np.ones(len(sl), bool)
    if window == "design":
        return np.isin(sl, ["choose", "check"])
    return sl == window


GATES: dict = {}   # named gate functions (d, age) -> bool array, registered by the pass scripts before a run


def run_x2(p: x2.P, window: str, k: float = 1.0, rows: pd.DataFrame | None = None, controls: int = 0,
           gates: tuple = ()) -> pd.DataFrame:
    _guard(window)
    rows = coins() if rows is None else rows
    pd_ = asdict(p)
    pd_.pop("extra", None)
    args = [{"row": r, "p": pd_, "window": window, "k": k, "make_controls": controls, "gates": gates}
            for r in rows.to_dict("records")]
    if gates:   # gate functions live in this process: run serially (daily bars are fast)
        parts = [p for p in map(_x2_worker, args) if not p.empty]
    else:
        with ProcessPoolExecutor(WORKERS) as ex:
            parts = [p for p in ex.map(_x2_worker, args, chunksize=8) if not p.empty]
    if not parts:
        return pd.DataFrame()
    t = pd.concat(parts, ignore_index=True)
    return _annotate(t, rows, "x2", window)


# ── annotate and tables ─────────────────────────────────────────────────────────────────────────────────────────
def _annotate(t: pd.DataFrame, rows: pd.DataFrame, strat: str, window: str) -> pd.DataFrame:
    t = t[_in_window(t["time"], strat, window)].copy()
    if t.empty:
        return t
    t["slice"] = lib.slice_x1(t["time"]) if strat == "x1" else lib.slice_x2(t["time"])
    info = rows.set_index("symbol")
    t["exchange"] = t["sym"].map(info["exchange"])
    t["cls"] = t["sym"].map(info["cls"])
    t["dead"] = t["sym"].map(info["dead"]) if "dead" in info else np.nan
    t["bybit_only"] = t["sym"].map(info["bybit_only"]) if "bybit_only" in info else False
    t["tier"] = lib.rank_tier(t["exchange"], t["sym"], t["time"])
    t["year"] = pd.to_datetime(t["time"], utc=True).dt.year
    if "regime" not in t:
        reg = _reg()
        t["regime"] = reg["regime"].reindex(pd.to_datetime(t["time"], utc=True).dt.floor("D") - pd.Timedelta(days=1)) \
            .fillna("none").to_numpy()
    return t.reset_index(drop=True)


def group_table(t: pd.DataFrame, by: str, t2: pd.DataFrame | None = None) -> pd.DataFrame:
    rows = []
    for key, g in t.groupby(by):
        s = lib.stats(g)
        s.update({by: key, "n": len(g), "sumR": round(float(g["R"].sum()), 2)})
        if t2 is not None and not t2.empty:
            g2 = t2[t2[by] == key]
            s["meanR_2x"] = round(float(g2["R"].mean()), 4) if len(g2) else np.nan
        rows.append(s)
    cols = [by, "n", "coins", "days", "meanR", "meanR_2x", "win", "be_win", "pf", "sumR"]
    return pd.DataFrame(rows).reindex(columns=[c for c in cols if c in pd.DataFrame(rows).columns or c == by])


def per_coin(t: pd.DataFrame, rows: pd.DataFrame, strat: str) -> pd.DataFrame:
    g = t.groupby("sym")
    pc = pd.DataFrame({"n": g.size(), "meanR": g["R"].mean().round(4), "sumR": g["R"].sum().round(3),
                       "win": g["R"].apply(lambda r: (r > 0).mean()).round(4),
                       "fund_src": g["fund_src"].first() if "fund_src" in t else "",
                       "first_trade": g["time"].min(), "last_trade": g["time"].max()})
    info = rows.set_index("symbol")
    cols = [c for c in ("exchange", "cls", "bybit_only", "dead", "first_traded_bar", "last_traded_bar")
            if c in info]
    pc = pc.join(info[cols], how="left")
    pc.index.name = "symbol"
    return pc.reset_index()
