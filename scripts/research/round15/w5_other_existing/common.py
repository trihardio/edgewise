"""W5 shared helpers: paths, the regime pin, trade statistics, day-clustered Monte Carlo, the book account."""
from __future__ import annotations

import sys
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(ROOT / "src"))

SEED = 15
BOOT = 5000


# ── regime ───────────────────────────────────────────────────────────────────────
@lru_cache(maxsize=1)
def idx_regimes() -> pd.DataFrame:
    d = pd.read_csv(ROOT / "scripts/research/round14/regimes_idx.csv", index_col=0, parse_dates=True)
    d.index = d.index.tz_convert(None).normalize()
    return d


def pin_idx_regime() -> None:
    """Pin the DSL's regime("idx") to the shared label CSV without the network. The current data/regime.py keeps the
    index CLOSES in _MEMO and labels them in table(); round 14's prime_regime wrote labels and now fails its probe."""
    from edgewise.data import regime as rg
    d = idx_regimes()
    rg._MEMO["idx"] = (d["close"].astype(float), time.monotonic() + 1e9)
    mine = rg.table("idx")
    ref = d["regime"].map({"bull": 1.0, "mixed": 0.0, "bear": -1.0})
    both = mine.index.intersection(ref.index)
    a, b = mine.reindex(both), ref.reindex(both)
    bad = int((a.fillna(9) != b.fillna(9)).sum())
    assert bad == 0, f"pinned DSL label differs from regimes_idx.csv on {bad} sessions"


@lru_cache(maxsize=1)
def spy() -> pd.DataFrame:
    return pd.read_parquet(HERE / "data" / "spy_1d.parquet")


@lru_cache(maxsize=1)
def spy_label() -> pd.Series:
    """bull / mixed / bear / none by SPY session date (naive), from closes up to that session (round 14 definition)."""
    c = spy()["close"].astype(float)
    c.index = pd.DatetimeIndex(c.index).tz_convert(None).normalize()
    s50, s200 = c.rolling(50).mean(), c.rolling(200).mean()
    lab = pd.Series("mixed", index=c.index)
    lab[(c > s200) & (s50 > s200)] = "bull"
    lab[(c < s200) & (s50 < s200)] = "bear"
    lab[s200.isna()] = "none"
    return lab


# ── statistics ───────────────────────────────────────────────────────────────────
def pf(r) -> float:
    r = np.asarray(r, float)
    g, l = r[r > 0].sum(), -r[r < 0].sum()
    return float(g / l) if l > 0 else (float("inf") if g > 0 else float("nan"))


def boot_p5(r: np.ndarray, day: np.ndarray, B: int = BOOT, seed: int = SEED) -> float:
    """5th percentile of the mean R, day-clustered bootstrap (days resampled with replacement)."""
    r = np.asarray(r, float)
    if len(r) < 2:
        return float("nan")
    codes, uniq = pd.factorize(pd.Series(day))
    n = len(uniq)
    s = np.bincount(codes, weights=r, minlength=n)
    c = np.bincount(codes, minlength=n).astype(float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(B, n))
    return float(np.percentile(s[idx].sum(1) / c[idx].sum(1), 5))


def summary(df: pd.DataFrame, years: float | None = None, day_col: str = "sig_day", r2: pd.Series | None = None) -> dict:
    """df: one row a trade with r, pct, sym (stock) and day_col. r2: the same trades at 2x costs (aligned or not)."""
    n = len(df)
    if n == 0:
        return {"trades": 0}
    r = df["r"].to_numpy(float)
    win = float((r > 0).mean())
    wins, loss = r[r > 0], -r[r < 0]
    be = float(loss.mean() / (loss.mean() + wins.mean())) if len(wins) and len(loss) else float("nan")
    out = {"trades": n, "per_year": round(n / years, 1) if years else None, "win": round(win, 3), "be_win": round(be, 3),
           "mean_r": round(float(r.mean()), 3), "pf": round(pf(r), 2), "mean_pct": round(float(df["pct"].mean()), 2),
           "p5": round(boot_p5(r, df[day_col].to_numpy()), 3), "days": int(df[day_col].nunique())}
    if r2 is not None and len(r2):
        out["mean_r_2x"] = round(float(np.mean(r2)), 3)
    if "sym" in df:
        g = df.groupby("sym")["r"].sum().sort_values(ascending=False)
        k = max(1, int(np.ceil(0.05 * len(g))))
        keep = df[~df["sym"].isin(g.index[:k])]
        out["mean_r_wo_top5pct_sym"] = round(float(keep["r"].mean()), 3) if len(keep) else None
    return out


def monte_carlo(df: pd.DataFrame, day_col: str = "sig_day", B: int = BOOT, seed: int = SEED, risk: float = 0.01) -> dict:
    """Day-clustered bootstrap of the trade list: mean R, total R, max drawdown (compounded, `risk` of equity per R) at
    p5 / p50 / p95, and the chance of -5R before +5R in the resampled order (days kept in time order)."""
    if len(df) < 2:
        return {"n": len(df)}
    d = df.sort_values(day_col)
    days = d[day_col].to_numpy()
    codes, uniq = pd.factorize(pd.Series(days))
    groups = [d["r"].to_numpy(float)[codes == i] for i in range(len(uniq))]
    rng = np.random.default_rng(seed)
    means, totals, dds, hit = [], [], [], []
    for _ in range(B):
        pick = rng.integers(0, len(groups), size=len(groups))
        seq = np.concatenate([groups[i] for i in pick])
        eq = np.cumprod(1 + risk * seq)
        peak = np.maximum.accumulate(np.r_[1.0, eq])[1:]
        dds.append(float(((eq / peak) - 1).min()))
        means.append(float(seq.mean()))
        totals.append(float(seq.sum()))
        cs = np.cumsum(seq)
        up, dn = np.flatnonzero(cs >= 5), np.flatnonzero(cs <= -5)
        hit.append(1.0 if (len(dn) and (not len(up) or dn[0] < up[0])) else 0.0 if len(up) else np.nan)
    q = lambda a: [round(float(x), 3) for x in np.nanpercentile(a, [5, 50, 95])]  # noqa: E731
    h = np.array(hit, float)
    return {"n": len(df), "mean_r": q(means), "total_r": q(totals), "max_dd": q(dds),
            "p_minus5_before_plus5": round(float(np.nanmean(h)), 3) if np.isfinite(h).any() else None,
            "share_neither": round(float(np.isnan(h).mean()), 3)}


# ── the book account ─────────────────────────────────────────────────────────────
def one_position_a_stock(t: pd.DataFrame, order: list[str] | None = None) -> pd.DataFrame:
    """bot.why_not: a stock already held is not bought again. Trades in entry-time order (ties by `order` of the
    `strategy` column), a trade is skipped when its stock has an open trade whose exit is later than this entry."""
    t = t.copy()
    rank = {s: i for i, s in enumerate(order or [])}
    t["_o"] = t["strategy"].map(rank).fillna(99)
    t = t.sort_values(["entry_time", "_o"], kind="stable")
    last_exit: dict[str, pd.Timestamp] = {}
    keep = []
    for sym, et, xt in zip(t["sym"], t["entry_time"], t["exit_time"], strict=True):
        ok = sym not in last_exit or et >= last_exit[sym]
        keep.append(ok)
        if ok:
            last_exit[sym] = xt
    return t[np.array(keep, bool)].drop(columns="_o")


def account(t: pd.DataFrame, equity0: float, lot: int, market: str) -> dict:
    """The official batch.demo_account (config/risk.yaml, 50 seeded same-time orders, median run)."""
    from edgewise.backtest import batch
    rows = [{"entry_time": a, "exit_time": b, "entry": float(e), "stop": float(s), "pct": float(p)}
            for a, b, e, s, p in zip(t["entry_time"], t["exit_time"], t["entry"], t["stop"], t["pct"], strict=True)]
    res = batch.demo_account(rows, equity0, lot, market)
    if not res:
        return {}
    keep = ("return_pct", "max_drawdown_pct", "taken", "skipped", "return_p5", "return_p95", "drawdown_p5", "drawdown_p95")
    return {k: res.get(k) for k in keep if k in res}
