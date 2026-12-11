"""Round 13 W4 shared code: 1-minute perp bars, funding, a 1-minute trade walker with costs, and the statistics.

Trade walker (`walk`): enter at the OPEN of the entry minute with slippage against you; stop and target checked on
every 1m bar from the entry bar on (the entry bar's range comes after its open), stop first when one bar touches both,
a bar that opens past the stop fills at its open; time exit at the open of the exit minute. Slippage on every fill.
Taker fee on entry and exit notional. Actual funding at every settlement in (entry, exit] (rate > 0: long pays).
R = net return / S, where S is the planned stop distance as a fraction of the entry fill.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
CACHE = ROOT / "data" / "cache" / "round13_crypto"
SHARED = ROOT / "data" / "cache" / "binance_vision"
OUT = ROOT / "data" / "results" / "research" / "crypto_round13"
SYMS = ("BTCUSDT", "ETHUSDT")
FEE, SLIP = 0.0005, 0.0002          # config/markets.yaml crypto: perp taker 0.05%, majors slippage 2 bps
WIN = {"design": ("2020-01-01", "2024-01-01"), "validation": ("2024-01-01", "2025-04-01"),
       "holdout": ("2025-04-01", "2026-11-28"), "forward": ("2026-11-28", "2026-12-11")}
NS_MIN = 60_000_000_000


def win(name: str) -> tuple[pd.Timestamp, pd.Timestamp]:
    a, b = WIN[name]
    return pd.Timestamp(a, tz="UTC"), pd.Timestamp(b, tz="UTC")


class Bars:
    """One symbol's 1m bars as arrays; minute stamps as int64 minutes since epoch."""

    def __init__(self, sym: str):
        df = pd.read_parquet(CACHE / "perp_1m" / f"{sym}.parquet")
        df = df[df["quote_volume"] > 0]
        self.sym, self.df = sym, df
        self.t = df.index.tz_convert(None).to_numpy("datetime64[m]").astype("int64")
        self.o, self.h, self.l, self.c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
        self.qv = df["quote_volume"].to_numpy(float)
        h1 = df[["high", "low", "close"]].resample("1h", label="left", closed="left").agg(
            {"high": "max", "low": "min", "close": "last"}).dropna()
        pc = h1["close"].shift(1)
        tr = pd.concat([h1["high"] - h1["low"], (h1["high"] - pc).abs(), (h1["low"] - pc).abs()], axis=1).max(axis=1)
        atr = (tr.rolling(24).mean() / h1["close"])
        atr.index = atr.index + pd.Timedelta("1h")          # known at the hour bar's CLOSE
        self.atr_t = atr.index.tz_convert(None).to_numpy("datetime64[m]").astype("int64")
        self.atr_v = atr.to_numpy(float)
        f = pd.read_parquet(SHARED / "funding" / f"{sym}.parquet")["rate"]
        f2 = pd.read_parquet(CACHE / "funding" / f"{sym}.parquet")["rate"]
        f = pd.concat([f, f2[f2.index > f.index.max()]]).sort_index()
        self.fund = f[~f.index.duplicated()]
        self.f_t = self.fund.index.tz_convert(None).to_numpy("datetime64[ms]").astype("int64")  # ms, keeps .003 s
        self.f_v = self.fund.to_numpy(float)

    def idx(self, minute: int, max_late: int = 5) -> int:
        """Index of the first bar at or after `minute`; -1 when the data has no bar within `max_late` minutes."""
        i = int(np.searchsorted(self.t, minute))
        return i if i < len(self.t) and self.t[i] - minute <= max_late else -1

    def close_before(self, minute: int) -> float:
        """Close of the last bar that STARTS before `minute` (its close is the price at `minute`); nan if stale."""
        i = int(np.searchsorted(self.t, minute)) - 1
        return self.c[i] if i >= 0 and minute - self.t[i] <= 5 else np.nan

    def atr_at(self, minute: int) -> float:
        i = int(np.searchsorted(self.atr_t, minute, side="right")) - 1
        return self.atr_v[i] if i >= 0 and minute - self.atr_t[i] <= 120 else np.nan

    def last_funding(self, minute: int) -> float:
        """The last funding rate settled strictly before `minute`."""
        ms = minute * 60_000
        i = int(np.searchsorted(self.f_t, ms, side="left")) - 1
        return self.f_v[i] if i >= 0 and ms - self.f_t[i] <= 9 * 3_600_000 else np.nan

    def funding_sum(self, m0: int, m1: int) -> float:
        a, b = m0 * 60_000, m1 * 60_000
        k = (self.f_t > a) & (self.f_t <= b + 59_999 * 0)  # settlements in (entry open, exit open]
        return float(self.f_v[k].sum())


def to_min(ts) -> int:
    ts = pd.Timestamp(ts)
    ts = ts.tz_convert("UTC").tz_localize(None) if ts.tzinfo else ts
    return int(ts.to_datetime64().astype("datetime64[m]").astype("int64"))


def walk(b: Bars, m_entry: int, m_exit: int, side: int, S: float, tgt: float | None = None,
         k_cost: float = 1.0) -> dict | None:
    """One trade. `tgt` = target price (None: 2S from the fill). Returns None when a bar is missing at entry or exit."""
    i0, i1 = b.idx(m_entry), b.idx(m_exit, max_late=30)
    if i0 < 0 or i1 < 0 or i1 <= i0 or not (S > 0):
        return None
    fee, slip = FEE * k_cost, SLIP * k_cost
    e = b.o[i0] * (1 + side * slip)
    stop = e * (1 - side * S)
    target = e * (1 + side * 2 * S) if tgt is None else tgt
    if side * (target - e) <= 0:
        return None
    hi, lo, op = b.h[i0:i1], b.l[i0:i1], b.o[i0:i1]
    if side == 1:
        s_hit, t_hit = lo <= stop, hi >= target
    else:
        s_hit, t_hit = hi >= stop, lo <= target
    js = int(np.argmax(s_hit)) if s_hit.any() else 10**9
    jt = int(np.argmax(t_hit)) if t_hit.any() else 10**9
    if js <= jt and js < 10**9:
        j = js
        gap = (op[j] <= stop) if side == 1 else (op[j] >= stop)
        px, why = (op[j] if (gap and j > 0) else stop), "stop"
        m_out = int(b.t[i0 + j])
    elif jt < 10**9:
        j = jt
        gap = (op[j] >= target) if side == 1 else (op[j] <= target)
        px, why = (op[j] if (gap and j > 0) else target), "target"
        m_out = int(b.t[i0 + j])
    else:
        px, why, m_out = b.o[i1], "time", int(b.t[i1])
    x = px * (1 - side * slip)
    gross = side * (x / e - 1)
    fees = fee * (1 + x / e)
    fund = side * b.funding_sum(int(b.t[i0]), m_out)     # paid by a long when rate > 0
    net = gross - fees - fund
    return {"entry_time": pd.Timestamp(int(b.t[i0]) * NS_MIN, tz="UTC"), "exit_time": pd.Timestamp(m_out * NS_MIN, tz="UTC"),
            "sym": b.sym, "side": side, "entry": e, "exit": x, "S": S, "rr": side * (target - e) / (e * S),
            "why": why, "gross": gross, "fees": fees, "fund": fund, "net": net, "R": net / S}


def run_trades(b: Bars, plan: pd.DataFrame, k_cost: float = 1.0, overlap: bool = False) -> pd.DataFrame:
    """plan rows: m_entry, m_exit, side, S, tgt (nan = 2S), plus any tags. Skips a trade while one is open (per symbol)."""
    rows, busy = [], -1
    for r in plan.sort_values("m_entry").itertuples():
        if not overlap and r.m_entry < busy:
            continue
        t = walk(b, int(r.m_entry), int(r.m_exit), int(r.side), float(r.S),
                 None if not np.isfinite(getattr(r, "tgt", np.nan)) else float(r.tgt), k_cost)
        if t is None:
            continue
        busy = to_min(t["exit_time"]) + 1
        t.update({k: getattr(r, k) for k in plan.columns if k not in ("m_entry", "m_exit", "side", "S", "tgt")})
        rows.append(t)
    return pd.DataFrame(rows)


# ── statistics ────────────────────────────────────────────────────────────────────────────────────────────────
def day_t(t: pd.DataFrame, col: str = "R") -> float:
    """Cluster-robust t of the mean, clusters = UTC entry days."""
    x = t[col].to_numpy(float)
    if len(x) < 3:
        return float("nan")
    d = t["entry_time"].dt.floor("D").to_numpy()
    dev = pd.Series(x - x.mean()).groupby(d).sum().to_numpy()
    D = len(dev)
    if D < 3:
        return float("nan")
    se = np.sqrt((dev ** 2).sum() * D / (D - 1)) / len(x)
    return float(x.mean() / se) if se > 0 else float("nan")


def boot5(t: pd.DataFrame, col: str = "R", n: int = 10_000, seed: int = 13) -> float:
    g = t.groupby(t["entry_time"].dt.floor("D"))[col].agg(["sum", "count"])
    s, c = g["sum"].to_numpy(float), g["count"].to_numpy(float)
    rng = np.random.default_rng(seed)
    k = rng.integers(0, len(s), size=(n, len(s)))
    return float(np.percentile(s[k].sum(1) / c[k].sum(1), 5))


def demo_dd(t: pd.DataFrame, risk: float = 0.01) -> float:
    """1% of equity risked a trade, booked at exits in exit order; max drawdown in %."""
    if t.empty:
        return 0.0
    r = t.sort_values("exit_time")["R"].to_numpy(float)
    eq = np.cumprod(1 + risk * r)
    eq = np.concatenate([[1.0], eq])
    return float((eq / np.maximum.accumulate(eq) - 1).min() * 100)


def stats(t: pd.DataFrame, months: float | None = None) -> dict:
    if t.empty:
        return {"n": 0}
    R = t["R"].to_numpy(float)
    w, ls = R[R > 0], R[R <= 0]
    days = t["entry_time"].dt.floor("D")
    top_days = t.groupby(days)["R"].sum().nlargest(10).index
    out = {"n": int(len(t)), "days": int(days.nunique()), "win": float((R > 0).mean()),
           "be_win": float(abs(ls.mean()) / (w.mean() + abs(ls.mean()))) if len(w) and len(ls) else float("nan"),
           "meanR": float(R.mean()), "net_pct": float(t["net"].mean() * 100), "S_pct": float(t["S"].mean() * 100),
           "rr": float(t["rr"].mean()), "pf": float(w.sum() / abs(ls.sum())) if ls.sum() < 0 else float("inf"),
           "t": day_t(t), "boot5": boot5(t), "dd": demo_dd(t),
           "noTop10d": float(t.loc[~days.isin(top_days), "R"].mean()) if days.nunique() > 10 else float("nan")}
    if "R2" in t:
        out["meanR2"] = float(t["R2"].mean())
    for s in SYMS:
        out[f"R_{s[:3]}"] = float(t.loc[t["sym"] == s, "R"].mean()) if (t["sym"] == s).any() else float("nan")
    if months:
        out["per_month"] = len(t) / months
    out["why"] = t["why"].value_counts().to_dict()
    return out


def by_year(t: pd.DataFrame) -> dict:
    g = t.groupby(t["entry_time"].dt.year)["R"]
    return {int(y): {"n": int(n), "meanR": round(float(m), 4)} for y, n, m in zip(g.size().index, g.size(), g.mean())}


def months_in(name: str) -> float:
    a, b = win(name)
    return (b - a).days / 30.4375
