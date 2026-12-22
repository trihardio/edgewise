"""Round 16 phase 2, crypto: shared loaders, costs, slices, the fixed score (demo account), stats, Monte Carlo.

Data: scripts/research/round16/p2_data (README.md there). Binance bars for every Binance coin; Bybit bars only for
Bybit-only coins. Dead coins are cut at `last_traded_bar` (the archive keeps writing flat bars after a delisting).

Costs (BRIEF/PHASE2): taker 0.05% a side on Binance, 0.055% on Bybit; slippage a side by class: majors (BTC, ETH)
2 bps, memecoins 100 bps (CoinGecko "meme-token" category, see `meme_bases`), every other coin 10 bps; x k for stress.
Funding: real 8h (or 1h/4h) stamps from p2_data/<exchange>/funding; a coin with no funding file falls back to
0.01% per 8h charged to both sides (stated per coin in the per-coin CSV).

Score (PHASE2, fixed): demo-account return a year at 1x costs on the slice, 0.25% risk a trade (paper route size),
100,000 USDT, config/risk.yaml account limits (max open risk 5%, daily loss 3%, drawdown halt 15%), one position a
coin; same-time entries are ordered by a fixed hash of the symbol (crc32) so the order does not depend on file order.
"""
from __future__ import annotations

import json
import zlib
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
P2D = ROOT / "scripts" / "research" / "round16" / "p2_data"
DESIGN_END = pd.Timestamp("2023-01-01", tz="UTC")      # X1
X2_CUT = pd.Timestamp("2024-07-01", tz="UTC")          # X2 (lead's deviation, DEVIATIONS.md)
PANEL_END = pd.Timestamp("2026-12-01", tz="UTC")
RISK = yaml.safe_load((ROOT / "config" / "risk.yaml").read_text(encoding="utf-8"))
FEE = {"binance": 0.0005, "bybit": 0.00055}
SLIP = {"major": 0.0002, "alt": 0.0010, "meme": 0.0100}
FALLBACK_8H = 0.0001


# ── universe ─────────────────────────────────────────────────────────────────────────────────────────────────────
def universe() -> pd.DataFrame:
    """Rows to test: use_series, a coin, not excluded by the data worker. Columns kept as written by p2_data."""
    u = pd.read_csv(P2D / "universe.csv")
    return u


_MEME: set[str] | None = None


def meme_bases() -> set[str]:
    """Base tickers whose highest-market-cap CoinGecko coin (top 2,500 + 1,000 meme-category, fetched 2026-12-22) is in
    the meme-token category. A ticker shared by a larger non-meme coin stays an alt."""
    global _MEME
    if _MEME is None:
        d = HERE / "data" / "coingecko"
        meme = [x for p in sorted(d.glob("meme_p*.json")) for x in json.loads(p.read_text())]
        allc = [x for p in sorted(d.glob("all_p*.json")) for x in json.loads(p.read_text())
                if isinstance(x, dict)]
        meme_ids = {x["id"] for x in meme}
        best: dict[str, tuple[float, str]] = {}
        for x in meme + allc:
            s = str(x.get("symbol", "")).upper()
            mc = float(x.get("market_cap") or 0)
            if s not in best or mc > best[s][0]:
                best[s] = (mc, x["id"])
        _MEME = {s for s, (_, i) in best.items() if i in meme_ids}
    return _MEME


def norm_base(sym: str) -> str:
    b = sym.removesuffix("USDT")
    for p in ("1000000", "10000", "1000", "1M"):
        if b.startswith(p) and len(b) > len(p):
            return b.removeprefix(p)
    return b


def coin_class(sym: str) -> str:
    b = norm_base(sym)
    if b in ("BTC", "ETH"):
        return "major"
    return "meme" if b in meme_bases() else "alt"


def slip_of(sym: str) -> float:
    return SLIP[coin_class(sym)]


# ── bars and funding ─────────────────────────────────────────────────────────────────────────────────────────────
def _ts(x) -> pd.Timestamp:
    t = pd.Timestamp(x)
    return t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")


def bars(exchange: str, sym: str, tf: str, last_traded=None, first_traded=None) -> pd.DataFrame | None:
    """Closed bars cut at the first and last traded bar (p2_data README: flat filler before / after trading)."""
    p = P2D / exchange / tf / f"{sym}.parquet"
    if not p.exists():
        return None
    d = pd.read_parquet(p)
    d.index = pd.DatetimeIndex(d.index).as_unit("ns")
    d = d[~d.index.duplicated()].sort_index()
    if first_traded is not None and pd.notna(first_traded):
        d = d[d.index >= _ts(first_traded).floor("h")]
    if last_traded is not None and pd.notna(last_traded):
        d = d[d.index < _ts(last_traded).floor("h") + pd.Timedelta(hours=1)]
    return d


def funding(exchange: str, sym: str) -> pd.Series | None:
    p = P2D / exchange / "funding" / f"{sym}.parquet"
    if not p.exists():
        return None
    f = pd.read_parquet(p)
    s = f["rate"] if "rate" in f else f.iloc[:, 0]
    s.index = pd.DatetimeIndex(s.index).as_unit("ns")
    s = s.astype(float).sort_index()
    return s[~s.index.duplicated()]


def fallback_funding(start: pd.Timestamp, end: pd.Timestamp) -> pd.Series:
    t = pd.date_range(pd.Timestamp(start).floor("8h"), end, freq="8h", tz="UTC")
    return pd.Series(FALLBACK_8H, index=t.as_unit("ns"))


def regimes() -> pd.DataFrame:
    """Round 14 shared label and fast-bear flag per UTC day, as known at the END of that day (as W2 f1lib.regimes)."""
    r = pd.read_csv(ROOT / "scripts" / "research" / "round14" / "regimes_crypto.csv")
    r.index = pd.to_datetime(r.pop("time"), utc=True)
    prev = r["close"].shift(30)
    r["fast"] = ((r["close"] / prev - 1) < -0.15).astype(float).where(prev.notna())
    return r[["regime", "fast"]]


_RANK: pd.DataFrame | None = None


def rank_tier(exchange: pd.Series, sym: pd.Series, t: pd.Series) -> pd.Series:
    """Point-in-time liquidity tier (p2_data pit_rank.parquet: rank of the median daily quote volume over the 30 days
    before the month starts). A coin without 15 traded days in that window has no rank: tier "new"."""
    global _RANK
    if not (P2D / "pit_rank.parquet").exists():   # harness tests before the data worker finishes
        return np.full(len(sym), "na", dtype=object)
    if _RANK is None:
        _RANK = pd.read_parquet(P2D / "pit_rank.parquet")
        _RANK["month"] = pd.to_datetime(_RANK["month"], utc=True)
    mon = pd.to_datetime(pd.Series(t).reset_index(drop=True), utc=True).dt.tz_localize(None).dt.to_period("M")
    key = pd.DataFrame({"exchange": np.asarray(exchange), "symbol": np.asarray(sym),
                        "month": mon.dt.start_time.dt.tz_localize("UTC").dt.as_unit("ns")})
    _RANK["month"] = _RANK["month"].dt.as_unit("ns")
    m = key.merge(_RANK[["exchange", "symbol", "month", "tier"]], how="left", on=["exchange", "symbol", "month"])
    return m["tier"].fillna("new").to_numpy()


# ── slices ───────────────────────────────────────────────────────────────────────────────────────────────────────
def slice_x1(t: pd.Series) -> np.ndarray:
    t = pd.to_datetime(t, utc=True)
    return np.where(t >= DESIGN_END, "validation", np.where(t.dt.month % 2 == 1, "choose", "check"))


def slice_x2(t: pd.Series) -> np.ndarray:
    t = pd.to_datetime(t, utc=True)
    return np.where(t >= X2_CUT, "validation", np.where(t.dt.quarter % 2 == 1, "choose", "check"))


# Years a slice covers (calendar months / 12). X1 design = 2020-01..2022-12 (36 months: choose 18 odd, check 18 even);
# validation 2023-01..2026-11 (47 months). X2 design = 2020-01..2024-06 (choose Q1/Q3 = 27 months, check Q2/Q4 =
# 27 months); final read 2024-07..2026-11 (29 months).
YEARS = {"x1": {"choose": 1.5, "check": 1.5, "design": 3.0, "validation": 47 / 12},
         "x2": {"choose": 2.25, "check": 2.25, "design": 4.5, "validation": 29 / 12}}


# ── demo account (round3.demo logic, deterministic same-time order) ─────────────────────────────────────────────────
def demo(tr: pd.DataFrame, risk_pct: float, equity0: float = 100_000.0, halt: bool = True) -> dict:
    """tr: columns entry_t, exit_t, inst, r (R of the trade, size weight already in). Account replay in entry order
    with config/risk.yaml limits: max open risk, daily loss stop, drawdown halt, one position per instrument."""
    a = RISK["account"]
    if tr.empty:
        return dict(risk_pct=risk_pct, end_equity=equity0, total_pct=0.0, max_dd_pct=0.0, taken=0, skipped=0,
                    halted=False)
    f = tr.assign(_h=[zlib.crc32(str(s).encode()) for s in tr["inst"]]).sort_values(["entry_t", "_h"], kind="stable")
    ein = f["entry_t"].to_numpy("datetime64[ns]")
    eout = f["exit_t"].to_numpy("datetime64[ns]")
    inst = f["inst"].to_numpy()
    rr = f["r"].to_numpy(float)
    eq, peak, maxdd = equity0, equity0, 0.0
    open_pos: list[tuple] = []          # (exit_t, inst, pnl)
    open_inst: dict = {}
    day_pnl: dict = {}
    taken = skipped = 0
    halted = False
    max_open = a["max_open_risk_pct"]
    for k in range(len(f)):
        t_in = ein[k]
        if open_pos:
            done = [p for p in open_pos if p[0] <= t_in]
            if done:
                done.sort(key=lambda p: p[0])
                for p in done:
                    eq += p[2]
                    dkey = p[0].astype("datetime64[D]")
                    day_pnl[dkey] = day_pnl.get(dkey, 0.0) + p[2]
                    peak = max(peak, eq)
                    maxdd = max(maxdd, (1 - eq / peak) * 100)
                    if halt and maxdd >= a["drawdown_halt_pct"]:
                        halted = True
                    open_inst[p[1]] -= 1
                open_pos = [p for p in open_pos if p[0] > t_in]
        if halted:
            skipped += 1
            continue
        if (len(open_pos) + 1) * risk_pct > max_open or open_inst.get(inst[k], 0) > 0 \
                or day_pnl.get(t_in.astype("datetime64[D]"), 0.0) <= -a["max_daily_loss_pct"] / 100 * eq:
            skipped += 1
            continue
        pnl = eq * risk_pct / 100 * rr[k]
        open_pos.append((eout[k], inst[k], pnl))
        open_inst[inst[k]] = open_inst.get(inst[k], 0) + 1
        taken += 1
    for p in sorted(open_pos, key=lambda p: p[0]):
        eq += p[2]
        peak = max(peak, eq)
        maxdd = max(maxdd, (1 - eq / peak) * 100)
    return dict(risk_pct=risk_pct, end_equity=float(eq), total_pct=round((eq / equity0 - 1) * 100, 4),
                max_dd_pct=round(maxdd, 4), taken=taken, skipped=skipped, halted=halted)


def score(t: pd.DataFrame, strat: str, sl: str, risk: float = 0.25, k_col: str = "R", halt: bool = True) -> dict:
    """The fixed score on one slice: demo return a year (0.25% risk, 1x costs), max drawdown, trades a year, plus
    the trade stats beside it. `t` holds that slice's trades only (columns time, exit_time, sym, R, w optional)."""
    yrs = YEARS[strat][sl]
    if t is None or t.empty:
        return dict(slice=sl, n=0, n_yr=0.0, ret_yr=0.0, dd=0.0)
    w = t["w"].to_numpy(float) if "w" in t else np.ones(len(t))
    acct = pd.DataFrame({"entry_t": pd.to_datetime(t["time"], utc=True), "exit_t": pd.to_datetime(t["exit_time"], utc=True),
                         "inst": t["sym"].to_numpy(), "r": t[k_col].to_numpy(float) * w})
    d = demo(acct, risk, halt=halt)
    ret = ((d["end_equity"] / 100_000.0) ** (1 / yrs) - 1) * 100 if d["end_equity"] > 0 else -100.0
    s = stats(t, k_col)
    return dict(slice=sl, n=int(len(t)), n_yr=round(len(t) / yrs, 1), ret_yr=round(ret, 4), dd=d["max_dd_pct"],
                taken=d["taken"], halted=d["halted"], total_pct=d["total_pct"], **s)


# ── statistics ───────────────────────────────────────────────────────────────────────────────────────────────────
def stats(t: pd.DataFrame, col: str = "R") -> dict:
    if t is None or t.empty:
        return {"meanR": float("nan")}
    R = t[col].to_numpy(float)
    w, ls = R[R > 0], R[R <= 0]
    return {"meanR": round(float(R.mean()), 4), "win": round(float((R > 0).mean()), 4),
            "be_win": round(float(abs(ls.mean()) / (w.mean() + abs(ls.mean()))), 4) if len(w) and len(ls) else float("nan"),
            "pf": round(float(w.sum() / abs(ls.sum())), 3) if ls.sum() < 0 else float("inf"),
            "days": int(pd.to_datetime(t["time"], utc=True).dt.floor("D").nunique()),
            "coins": int(t["sym"].nunique())}


def boot_day(t: pd.DataFrame, n: int = 5000, seed: int = 16, col: str = "R") -> dict:
    """Day-clustered bootstrap of the trade list: 5th/50th/95th pct of mean R and total R, and of max drawdown (in R,
    trades in time order within the resampled days) at 0.25% and 1% (simple R x risk), chance of -5R before +5R."""
    t = t.sort_values("time")
    day = pd.to_datetime(t["time"], utc=True).dt.floor("D").to_numpy()
    u, inv = np.unique(day, return_inverse=True)
    R = t[col].to_numpy(float)
    groups = [R[inv == i] for i in range(len(u))]
    s = np.array([g.sum() for g in groups])
    c = np.array([len(g) for g in groups], float)
    rng = np.random.default_rng(seed)
    K = rng.integers(0, len(u), size=(n, len(u)))
    tot = s[K].sum(1)
    mean = tot / c[K].sum(1)
    # drawdown per draw on the day sums (within-day order does not change a day's net; intraday dd is a floor)
    cum = np.cumsum(s[K], axis=1)
    dd_r = (np.maximum.accumulate(np.maximum(cum, 0), axis=1) - cum).max(1)
    # -5R before +5R on the trade sequence of the draw
    first_hit = []
    for i in range(min(n, 2000)):
        seq = np.concatenate([groups[j] for j in K[i]])
        cs = np.cumsum(seq)
        lo = np.argmax(cs <= -5) if (cs <= -5).any() else 10**9
        hi = np.argmax(cs >= 5) if (cs >= 5).any() else 10**9
        first_hit.append(lo < hi)
    q = lambda x: [round(float(v), 4) for v in np.percentile(x, [5, 50, 95])]  # noqa: E731
    return {"mean_r": q(mean), "total_r": q(tot), "dd_pct_025": q(dd_r * 0.25), "dd_pct_1": q(dd_r * 1.0),
            "p_minus5_first": round(float(np.mean(first_hit)), 4), "days": int(len(u))}


def drop_best(t: pd.DataFrame, col: str = "R") -> dict:
    best3 = t.groupby("sym")[col].sum().nlargest(3).index
    day = pd.to_datetime(t["time"], utc=True).dt.floor("D")
    best10 = t.groupby(day)[col].sum().nlargest(10).index
    return {"no_best3_coins": round(float(t.loc[~t["sym"].isin(best3), col].mean()), 4),
            "no_best10_days": round(float(t.loc[~day.isin(best10), col].mean()), 4)}


def md(df: pd.DataFrame) -> str:
    """A markdown table without the optional tabulate package."""
    cols = list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for r in df.itertuples(index=False):
        lines.append("| " + " | ".join("" if (isinstance(x, float) and np.isnan(x)) else str(x) for x in r) + " |")
    return "\n".join(lines)
