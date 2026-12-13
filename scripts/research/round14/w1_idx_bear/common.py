"""Round 14 W1 shared helpers: panel, regime labels, IDX ticks and price limits by date, the event simulator and the
metrics. Rules in PREREG.md. The simulator is round 13 W3's (`idx_round13/w3_events/common.py`, read-only there),
copied here with the limit schedule extended back to 2000 and the windows of this round."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CACHE = HERE / "cache"
OUT = HERE / "out"
BUY_FEE, SELL_FEE = 0.0015, 0.0025          # config/markets.yaml idx.fees
LOT = 100
SPLIT = pd.Timestamp("2018-01-01")         # design = signal session before, validation = from
END = pd.Timestamp("2026-12-11")           # last session of the panel
DAY0 = pd.Timestamp("1970-01-01")


def dnum(s) -> int:
    return int((pd.Timestamp(s) - DAY0).days)


def dstr(d: int) -> str:
    return str((DAY0 + pd.Timedelta(days=int(d))).date())


# ── data ─────────────────────────────────────────────────────────────────────
@lru_cache(maxsize=1)
def regimes() -> pd.DataFrame:
    d = pd.read_csv(ROOT / "scripts/research/round14/regimes_idx.csv", index_col=0, parse_dates=True)
    d.index = d.index.tz_convert(None).normalize()
    return d


@lru_cache(maxsize=1)
def episodes() -> pd.DataFrame:
    e = pd.read_csv(ROOT / "scripts/research/round14/episodes.csv")
    e = e[(e.market == "idx") & (e.regime == "bear")].copy()
    e["first"], e["last"] = pd.to_datetime(e["first"]), pd.to_datetime(e["last"])
    return e.reset_index(drop=True)


def prime_regime() -> None:
    """Pin the DSL's `regime("idx")` (src/edgewise/data/regime.py, new this round) to the shared labels of
    regimes_idx.csv: no network, and the exact labels this research uses. Checked on two known sessions."""
    import time

    from edgewise.data import regime as rg
    lab = regimes()["regime"].map({"bull": 1.0, "mixed": 0.0, "bear": -1.0})  # "none" -> NaN
    rg._MEMO["idx"] = (lab, time.monotonic() + 1e9)
    probe = pd.DataFrame({"close": [1.0, 1.0]}, index=pd.DatetimeIndex(["2026-12-10", "2007-06-01"]).tz_localize("UTC"))
    probe.attrs["symbol"] = "IDX:BBRI"
    got = rg.for_bars(probe, "idx").tolist()
    assert got == [-1.0, 1.0], got


def episode_of(day: pd.Timestamp) -> str:
    for _, r in episodes().iterrows():
        if r["first"] <= day <= r["last"]:
            return f"{r['first'].date()}..{r['last'].date()}"
    return "other"


def period_of(day: pd.Timestamp) -> str:
    return "design" if day < SPLIT else "validation"


@lru_cache(maxsize=1)
def panel() -> dict[str, pd.DataFrame]:
    """{sym: bars indexed by naive session date}; rows with high < low dropped (16 in the panel)."""
    p = pd.read_parquet(CACHE / "panel.parquet")
    p = p[p["high"] >= p["low"]]
    return {s: g.drop(columns="sym").set_index("day").sort_index() for s, g in p.groupby("sym")}


# ── ticks and price limits ───────────────────────────────────────────────────
def tick(p):
    """IDX tick by price band (edgewise.screener.hunt.idx_tick), vectorised."""
    p = np.asarray(p, float)
    return np.select([p < 200, p < 500, p < 2000, p < 5000], [1, 2, 5, 10], 25)


# (start date, ARA rule, ARB rule): "tiers" = 35/25/20% by price, a number = flat %, "ara" = same as the ARA. Sources:
# detikFinance 2008-10-31 and 2009-01-19 for 2008-2009; round 13 W3 PREREG for 2015 on. 30% before 2008-10-13 is
# taken back to 2000 (the 2008 article's "semula 30%"; no older source read).
_LIMITS = [("1990-01-01", 30.0, "ara"), ("2008-10-13", 10.0, "ara"), ("2008-10-31", 20.0, 10.0),
           ("2009-01-19", "tiers", "ara"), ("2015-08-25", "tiers", 10.0), ("2017-01-03", "tiers", "ara"),
           ("2020-03-10", "tiers", 10.0), ("2020-03-13", "tiers", 7.0), ("2023-06-05", "tiers", 15.0),
           ("2023-09-04", "tiers", "ara"), ("2025-04-08", "tiers", 15.0), ("2026-10-19", "tiers", 7.0)]
_LIM_D = np.array([dnum(a) for a, _, _ in _LIMITS])


def _tiers(ref):
    ref = np.asarray(ref, float)
    return np.where(ref <= 200, 35.0, np.where(ref <= 5000, 25.0, 20.0))


def limits(day, ref) -> tuple[np.ndarray, np.ndarray]:
    """(ARA %, ARB %) per (session day number, reference = previous close)."""
    day, ref = np.asarray(day), np.asarray(ref, float)
    k = np.searchsorted(_LIM_D, day, side="right") - 1
    ara = np.empty(len(ref))
    arb = np.empty(len(ref))
    for i, (_, a, b) in enumerate(_LIMITS):
        m = k == i
        if not m.any():
            continue
        ara[m] = _tiers(ref[m]) if a == "tiers" else a
        arb[m] = ara[m] if b == "ara" else b
    return ara, arb


def lock_flags(day, o, h, l, c):
    """Per bar: open_ara (opened at the upper limit), up_locked (whole bar at the upper limit), lock_dn (close at the
    lower limit and the day's low), full_dn (whole bar at the lower limit), open_arb (opened at the lower limit)."""
    o, h, l, c = (np.asarray(x, float) for x in (o, h, l, c))
    pc = np.r_[np.nan, c[:-1]]
    ara, arb = limits(day, np.nan_to_num(pc, nan=1.0))
    tr = tick(np.nan_to_num(pc, nan=1.0)) / np.where(pc > 0, pc, np.nan)
    eps = 1e-4
    ara_r, arb_r = 1 + ara / 100, 1 - arb / 100
    r_c, r_o = c / pc, o / pc
    open_ara = r_o >= ara_r - tr - 0.001
    up_locked = open_ara & (h <= o * (1 + eps)) & (l >= o * (1 - eps))
    lock_dn = (r_c <= arb_r + tr + 0.001) & (r_c >= arb_r - 0.015) & (l >= c * (1 - eps))
    full_dn = lock_dn & (h <= c * (1 + eps))
    open_arb = (r_o <= arb_r + tr + 0.001) & (r_o >= arb_r - 0.015)
    for a in (open_ara, up_locked, lock_dn, full_dn, open_arb):
        a[0] = False
        a[np.isnan(pc)] = False
    return open_ara, up_locked, lock_dn, full_dn, open_arb


# ── stocks for the simulator ─────────────────────────────────────────────────
@dataclass
class Stock:
    sym: str
    day: np.ndarray        # session day numbers
    o: np.ndarray
    h: np.ndarray
    l: np.ndarray
    c: np.ndarray
    v: np.ndarray
    atr: np.ndarray
    val20: np.ndarray
    elig: np.ndarray       # live universe at this bar's close: Rp 5 bn floor + the batch clean filter
    lock_dn: np.ndarray
    full_dn: np.ndarray
    open_arb: np.ndarray
    open_ara: np.ndarray


def _atr(h, l, c, n=14):
    from edgewise.ta.indicators import atr
    return atr(pd.DataFrame({"high": h, "low": l, "close": c}), n).to_numpy(float)


def build_stock(sym: str, d: pd.DataFrame, min_value: float = 5e9) -> Stock:
    day = ((d.index - DAY0).days).to_numpy()
    o, h, l, c, v = (d[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))
    pc = np.r_[np.nan, c[:-1]]
    s = pd.Series
    val20 = s(c * v).rolling(20, min_periods=20).mean().to_numpy()
    zero5 = s(v).rolling(5, min_periods=5).min().to_numpy() <= 0
    # batch pump rule (backtest.pumps.pump_expr, defaults from config/screener.yaml backtest_filter.idx.pump)
    dbl = s(c / s(l).rolling(20, min_periods=1).min()).ge(2).astype(float).rolling(20, min_periods=1).max().to_numpy() > 0
    big = s((c / pc - 1) >= 0.15).astype(float).rolling(10, min_periods=1).sum().to_numpy() >= 3
    elig = (c >= 5) & (val20 >= min_value) & ~zero5 & ~dbl & ~big
    open_ara, _, lock_dn, full_dn, open_arb = lock_flags(day, o, h, l, c)
    return Stock(sym, day, o, h, l, c, v, _atr(h, l, c), val20, elig, lock_dn, full_dn, open_arb, open_ara)


# ── simulator (W3's, time exits) ─────────────────────────────────────────────
@dataclass
class Fill:
    ok: bool
    why: str = ""
    entry_day: int = 0
    exit_day: int = 0
    entry: float = 0.0
    exit: float = 0.0
    stop: float = 0.0
    r: float = 0.0
    pct: float = 0.0
    reason: str = ""
    bars: int = 0
    exit_pos: int = 0


def _slip(p: float, k: float) -> float:
    return k * float(tick(p)) / p


def _sell_at_open(S: Stock, j: int, k: float, limits_on: bool = True):
    n = len(S.c)
    while j < n:
        if limits_on and S.full_dn[j]:
            j += 1
            continue
        if limits_on and S.open_arb[j]:
            if S.lock_dn[j]:
                j += 1
                continue
            p = S.c[j]
            return p * (1 - _slip(p, k)), j, "open_at_lower_limit_sold_close"
        p = S.o[j]
        return p * (1 - _slip(p, k)), j, ""
    return None


def simulate(S: Stock, sig: int, hold: int, stop_atr: float = 2.5, k: float = 1.0, last_day: int | None = None,
             limits_on: bool = True) -> Fill:
    """One long trade: fill at bar sig+1's open + k ticks (skipped if that open is at the upper limit), stop = fill -
    stop_atr x ATR(14) at sig (intrabar; a gap through it sells at the open), time exit at the open of bar entry+hold;
    sells obey the lower-limit rule. k = cost multiple (fees and ticks)."""
    n = len(S.c)
    last_day = dnum(END) if last_day is None else last_day
    e = sig + 1
    if e >= n:
        return Fill(False, "no_bar")
    if limits_on and S.open_ara[e]:
        return Fill(False, "open_at_upper_limit")
    px = S.o[e] * (1 + _slip(S.o[e], k))
    atr = S.atr[sig]
    if not np.isfinite(atr) or atr <= 0:
        return Fill(False, "no_atr")
    stop = px - stop_atr * atr
    if stop <= 0:
        stop = px * 0.01
    xpos = e + hold
    if xpos >= n or S.day[xpos] > last_day:
        return Fill(False, "exit_after_data")
    fill = None
    j = e
    while j <= xpos:
        if j == xpos:
            f = _sell_at_open(S, j, k, limits_on)
            fill = (*f[:2], "time" + ("_" + f[2] if f[2] else "")) if f else None
            break
        if S.o[j] <= stop and j > e:
            f = _sell_at_open(S, j, k, limits_on)
            fill = (*f[:2], "stop_gap") if f else None
            break
        if S.l[j] <= stop:
            p = min(stop, S.o[j]) if j > e else stop
            if limits_on and S.full_dn[j]:  # no sell on a bar locked at the lower limit: the next open
                f = _sell_at_open(S, j + 1, k, limits_on)
                fill = (*f[:2], "stop_locked_next_open") if f else None
            else:
                fill = (p * (1 - _slip(p, k)), j, "stop")
            break
        j += 1
    if fill is None:
        return Fill(False, "exit_after_data")
    xp, xj, why = fill
    net = xp * (1 - k * SELL_FEE) - px * (1 + k * BUY_FEE)
    return Fill(True, "", int(S.day[e]), int(S.day[xj]), px, xp, stop, net / (px - stop),
                100 * (xp * (1 - k * SELL_FEE) / (px * (1 + k * BUY_FEE)) - 1), why, xj - e + 1, xj)


# ── metrics ──────────────────────────────────────────────────────────────────
def boot_p5(df: pd.DataFrame, col: str = "r", B: int = 2000, seed: int = 7) -> float:
    """5th percentile of the mean, resampling entry days (day-clustered)."""
    if df.empty:
        return float("nan")
    g = df.groupby("day_key")[col].agg(["sum", "count"])
    s, c = g["sum"].to_numpy(), g["count"].to_numpy()
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(g), size=(B, len(g)))
    return float(np.percentile(s[idx].sum(1) / c[idx].sum(1), 5))


def pf(r) -> float:
    r = np.asarray(r, float)
    neg = -r[r < 0].sum()
    return float(r[r > 0].sum() / neg) if neg > 0 else float("inf")


def without_best(df: pd.DataFrame, frac: float = 0.05) -> float:
    if df.empty:
        return float("nan")
    tot = df.groupby("sym")["r"].sum().sort_values(ascending=False)
    drop = set(tot.index[: max(1, int(np.ceil(frac * len(tot))))])
    rest = df[~df["sym"].isin(drop)]
    return round(float(rest["r"].mean()), 4) if len(rest) else float("nan")


def summary(df: pd.DataFrame, years: float | None = None, r2: pd.Series | None = None) -> dict:
    """df needs r, pct, sym, day_key (the independent decision day). r2: the same trades' R at 2x costs."""
    if df.empty:
        return {"trades": 0}
    r = df["r"].to_numpy(float)
    wins, losses = r[r > 0], r[r <= 0]
    be = (-losses.mean() / (wins.mean() - losses.mean())) if len(wins) and len(losses) else float("nan")
    out = {"trades": int(len(df)), "days": int(df["day_key"].nunique()), "symbols": int(df["sym"].nunique()),
           "mean_r": round(float(r.mean()), 4), "win_pct": round(100 * float((r > 0).mean()), 1),
           "be_win_pct": round(100 * float(be), 1) if np.isfinite(be) else None,
           "pf": round(pf(r), 3), "mean_net_pct": round(float(df["pct"].mean()), 3),
           "hit3_pct": round(100 * float((df["pct"] >= 3).mean()), 1), "boot_p5": round(boot_p5(df), 4),
           "wo_best5": without_best(df)}
    if years:
        out["per_year"] = round(len(df) / years, 1)
    if r2 is not None and len(r2):
        out["mean_r_2x"] = round(float(np.mean(r2)), 4)
    return out


def _selfcheck() -> None:
    a, b = limits(np.array([dnum("2008-01-02"), dnum("2008-11-03"), dnum("2012-01-02"), dnum("2026-11-02")]),
                  np.array([1000.0, 1000.0, 100.0, 6000.0]))
    assert list(a) == [30, 20, 35, 20] and list(b) == [30, 10, 35, 7], (a, b)
    assert list(tick([150, 300, 1500, 3000, 6000])) == [1, 2, 5, 10, 25]


if __name__ == "__main__":
    _selfcheck()
    print("common self-check ok")
