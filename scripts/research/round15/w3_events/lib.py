"""Round 15 W3 shared code: 1m perp bars (cached here), funding, ATR, the 1m trade walker, statistics, Monte Carlo, demo.

Walker conventions follow scripts/research/crypto_round13/lib.py `walk` (reconciled there against the engine), with
the PREREG.md additions: limit / stop entries, a managed exit, halts, real funding with a fallback, 2x costs.
  .venv/bin/python -I scripts/research/round15/w3_events/lib.py selftest
"""
from __future__ import annotations

import io
import json
import sys
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
DATA = HERE / "data"
M1 = DATA / "m1"
SHARED = ROOT / "data" / "cache" / "binance_vision"
CDN = "https://data.binance.vision/data/futures/um"
FAPI = "https://fapi.binance.com/fapi/v1"
UA = {"User-Agent": "research-client/0.1"}
FEE, SLIP, MAKER, THROUGH = 0.0005, 0.0030, 0.0002, 0.001
FUND_8H = 0.0001
LAST_DAY = pd.Timestamp("2026-12-11", tz="UTC")       # last complete UTC day in the archive at run time
NS_MIN = 60_000_000_000
CUT = pd.Timestamp("2023-01-01", tz="UTC")


# ── fetching ──────────────────────────────────────────────────────────────
def _get(url: str, tries: int = 4) -> bytes | None:
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (400, 404):
                return None
            time.sleep(1.5 * (k + 1))
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            time.sleep(1.5 * (k + 1))
    raise RuntimeError(f"failed after {tries} tries: {url}")


def _parse(raw: bytes) -> pd.DataFrame:
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        txt = z.read(z.namelist()[0]).decode()
    rows = [ln.split(",")[:11] for ln in txt.splitlines() if ln and ln[0].isdigit()]
    df = pd.DataFrame(rows, columns=["t", "open", "high", "low", "close", "volume", "ct", "quote_volume", "trades",
                                     "tb_base", "tb_quote"]).apply(pd.to_numeric)
    t = df["t"].astype("int64").to_numpy()
    t = np.where(t > 10**14, t // 1000, t)                  # 2025+ archives are in microseconds
    df.index = pd.to_datetime(t, unit="ms", utc=True)
    return df[["open", "high", "low", "close", "quote_volume", "tb_quote"]]


def _rest(sym: str, day: pd.Timestamp) -> pd.DataFrame | None:
    out, start, end = [], int(day.value // 10**6), int((day + pd.Timedelta(days=1)).value // 10**6) - 1
    while start <= end:
        raw = _get(f"{FAPI}/klines?symbol={sym}&interval=1m&startTime={start}&endTime={end}&limit=1500")
        if raw is None:
            return None
        js = json.loads(raw)
        if not isinstance(js, list):                         # an error object sent with HTTP 200
            return None
        if not js:
            break
        out += js
        start = int(js[-1][0]) + 60_000
    if not out:
        return None
    df = pd.DataFrame([r[:11] for r in out], columns=["t", "open", "high", "low", "close", "volume", "ct",
                                                       "quote_volume", "trades", "tb_base", "tb_quote"]).apply(pd.to_numeric)
    df.index = pd.to_datetime(df["t"].astype("int64"), unit="ms", utc=True)
    return df[["open", "high", "low", "close", "quote_volume", "tb_quote"]]


def day_1m(sym: str, day: pd.Timestamp) -> pd.DataFrame | None:
    """One UTC day of 1m bars: daily zip, else the month's zip, else public REST. None = no bars (cached as such)."""
    day = day.floor("D")
    if day > LAST_DAY:
        return None
    d = M1 / sym
    f, nf = d / f"{day:%Y-%m-%d}.parquet", d / f"{day:%Y-%m-%d}.none"
    if f.exists():
        return pd.read_parquet(f)
    if nf.exists():
        return None
    d.mkdir(parents=True, exist_ok=True)
    raw = _get(f"{CDN}/daily/klines/{sym}/1m/{sym}-1m-{day:%Y-%m-%d}.zip")
    df = _parse(raw) if raw else None
    if df is None:
        mf = d / f"month-{day:%Y-%m}.done"
        if not mf.exists():
            rawm = _get(f"{CDN}/monthly/klines/{sym}/1m/{sym}-1m-{day:%Y-%m}.zip")
            if rawm:
                m = _parse(rawm)
                for dd, part in m.groupby(m.index.floor("D")):
                    p = d / f"{dd:%Y-%m-%d}.parquet"
                    if not p.exists():
                        part.to_parquet(p)
            mf.write_text("1")
            if f.exists():
                return pd.read_parquet(f)
        df = _rest(sym, day)
    if df is None or df.empty:
        nf.write_text("")
        return None
    df = df[(df.index >= day) & (df.index < day + pd.Timedelta(days=1))]
    df = df[~df.index.duplicated()].sort_index()
    df.to_parquet(f)
    return df


def fetch_many(pairs: list[tuple[str, pd.Timestamp]], workers: int = 8) -> None:
    todo = sorted({(s, d.floor("D")) for s, d in pairs if d.floor("D") <= LAST_DAY})
    todo = [(s, d) for s, d in todo if not (M1 / s / f"{d:%Y-%m-%d}.parquet").exists()
            and not (M1 / s / f"{d:%Y-%m-%d}.none").exists()]
    # one symbol's days in one worker, so a month fallback is not fetched twice at once
    by = {}
    for s, d in todo:
        by.setdefault(s, []).append(d)
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(lambda kv: [day_1m(kv[0], d) for d in kv[1]], by.items()))


# ── bars and funding ──────────────────────────────────────────────────────
class Bars:
    def __init__(self, sym: str, a: pd.Timestamp, b: pd.Timestamp):
        days = pd.date_range(a.floor("D"), b.floor("D"), freq="D")
        parts = [p for d in days if (p := day_1m(sym, d)) is not None]
        df = pd.concat(parts).sort_index() if parts else pd.DataFrame(columns=["open", "high", "low", "close", "quote_volume"])
        df = df[~df.index.duplicated()]
        self.sym, self.df = sym, df
        self.t = (df.index.as_unit("ns").asi8 // NS_MIN).astype(np.int64) if len(df) else np.zeros(0, np.int64)
        self.o, self.h, self.l, self.c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
        self.qv = df["quote_volume"].to_numpy(float)
        self.fund = funding(sym)

    def idx_at_or_after(self, m: int) -> int:
        return int(np.searchsorted(self.t, m, side="left"))

    def first_traded(self, m: int, wait: int = 60) -> int | None:
        """First bar at or after minute m with trades (quote volume > 0), within `wait` minutes: a market order fills
        against the first trade, not against the archive's flat no-trade bar."""
        i = self.idx_at_or_after(m)
        while i < len(self.t) and self.t[i] < m + wait:
            if self.qv[i] > 0:
                return i
            i += 1
        return None

    def hourly(self) -> pd.DataFrame:
        """Closed 1h bars (label = bar start), from 1m bars with quote volume > 0."""
        d = self.df[self.df.quote_volume > 0]
        return d.resample("1h", label="left", closed="left").agg(
            {"open": "first", "high": "max", "low": "min", "close": "last", "quote_volume": "sum"}).dropna()

    def funding_sum(self, m_in: int, m_out: int, side: int, e: float, k: float) -> tuple[float, bool]:
        """Funding as a fraction of entry notional for settlements in (m_in, m_out]; True when real records covered it."""
        f = self.fund
        if f is not None and len(f) and f.index.max().value // NS_MIN >= m_out:
            ft = f.index.as_unit("ns").asi8 // NS_MIN
            a, b = np.searchsorted(ft, m_in, side="right"), np.searchsorted(ft, m_out, side="right")
            if b > a:
                j = np.clip(np.searchsorted(self.t, ft[a:b], side="right") - 1, 0, len(self.t) - 1)
                x = -side * f.to_numpy(float)[a:b] * self.o[j] / e   # rate > 0: long pays, short receives
                return float(np.where(x < 0, x * k, x).sum()), True
            return 0.0, True
        hours = (m_out - m_in) / 60
        return (-FUND_8H * k * hours / 8 if hours >= 8 else 0.0), False


_FUND: dict[str, pd.Series | None] = {}


def funding(sym: str) -> pd.Series | None:
    if sym in _FUND:
        return _FUND[sym]
    parts = [pd.read_parquet(p)["rate"] for p in (SHARED / "funding" / f"{sym}.parquet",
                                                  SHARED / "funding_archive" / f"{sym}.parquet",
                                                  DATA / "funding" / f"{sym}.parquet") if p.exists()]
    s = pd.concat(parts) if parts else None
    if s is not None:
        s = s[~s.index.duplicated()].sort_index()
    _FUND[sym] = s
    return s


def fetch_funding(sym: str, a: pd.Timestamp, b: pd.Timestamp) -> None:
    """Public REST funding history for a window the shared cache lacks; cached here."""
    out, start, end = [], int(a.value // 10**6), int(b.value // 10**6)
    while start < end:
        raw = _get(f"{FAPI}/fundingRate?symbol={sym}&startTime={start}&endTime={end}&limit=1000")
        js = json.loads(raw) if raw else None
        if not isinstance(js, list) or not js:
            break
        out += js
        start = int(js[-1]["fundingTime"]) + 1
        if len(js) < 1000:
            break
    if not out:
        return
    s = pd.Series([float(x["fundingRate"]) for x in out],
                  index=pd.to_datetime([int(x["fundingTime"]) for x in out], unit="ms", utc=True).floor("min"), name="rate")
    p = DATA / "funding" / f"{sym}.parquet"
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        s = pd.concat([pd.read_parquet(p)["rate"], s])
    s = s[~s.index.duplicated()].sort_index()
    s.to_frame().to_parquet(p)
    _FUND.pop(sym, None)


def atr24(b: Bars, t: pd.Timestamp) -> float | None:
    """Mean true range of the 24 closed 1h bars with open <= t - 1h (round 10 lib.Coin.atr24)."""
    h = b.hourly()
    h = h[h.index <= t - pd.Timedelta(hours=1)]
    if len(h) < 25:
        return None
    hh, ll, pc = h.high.to_numpy()[-24:], h.low.to_numpy()[-24:], h.close.to_numpy()[-25:-1]
    return float((np.maximum(hh, pc) - np.minimum(ll, pc)).mean())


def to_min(ts: pd.Timestamp) -> int:
    return int(ts.value // NS_MIN)


# ── the walker ────────────────────────────────────────────────────────────
def _first(mask: np.ndarray) -> int:
    return int(np.argmax(mask)) if mask.any() else 10**9


def walk(b: Bars, i0: int, m_exit: int, side: int, S: float, tR: float | None = 2.0, k: float = 1.0,
         fill: float | None = None, maker: bool = False, managed: bool = False) -> dict | None:
    """One trade from bar i0. fill = limit / stop entry price (filled inside bar i0); None = market at the open.
    On a limit / stop fill bar only the stop side counts (its other extreme may have come first)."""
    n = len(b.t)
    if i0 >= n or not (S > 0):
        return None
    slip, fee = SLIP * k, FEE * k
    if fill is None:
        e = b.o[i0] * (1 + side * slip)
        fee_in = fee
    else:
        e = fill if maker else fill * (1 + side * slip)
        fee_in = MAKER * k if maker else fee
    i_end = int(np.searchsorted(b.t, m_exit, side="left"))
    if i_end <= i0:
        return None
    # halt: a > 24 h hole inside the hold ends it at the last close before the hole
    gaps = np.nonzero(np.diff(b.t[i0:i_end + 1 if i_end < n else n]) > 24 * 60)[0]
    halted = len(gaps) > 0
    if halted:
        i_end = i0 + int(gaps[0]) + 1
    if i_end >= n and not halted and b.t[-1] + 1 < m_exit:
        if pd.Timestamp(int(b.t[-1]) * NS_MIN, tz="UTC") >= LAST_DAY:
            return None                                     # the archive ends inside the hold: window not complete
        halted = True                                       # the perp stopped trading (delisted) inside the hold
    stop = e * (1 - side * S)
    tgt = e * (1 + side * tR * S) if tR else None
    lvl1 = e * (1 + side * S)

    def scan(j0: int, j1: int, stp: float, tg: float | None, first_bar_no_target: bool):
        hi, lo, op = b.h[j0:j1], b.l[j0:j1], b.o[j0:j1]
        s_hit = (lo <= stp) if side == 1 else (hi >= stp)
        t_hit = np.zeros(len(hi), bool) if tg is None else ((hi >= tg) if side == 1 else (lo <= tg))
        if first_bar_no_target and len(t_hit):
            t_hit[0] = False
        js, jt = _first(s_hit), _first(t_hit)
        if js <= jt and js < 10**9:
            gap = (op[js] <= stp) if side == 1 else (op[js] >= stp)
            fresh = js > 0 or fill is None
            return j0 + js, (op[js] if (gap and fresh) else stp), "stop"
        if jt < 10**9:
            gap = (op[jt] >= tg) if side == 1 else (op[jt] <= tg)
            return j0 + jt, (op[jt] if (gap and jt > 0) else tg), "target"
        return None

    legs = []
    if not managed:
        r = scan(i0, i_end, stop, tgt, fill is not None)
        legs.append((1.0,) + (r if r else (i_end, None, "time")))
    else:
        r = scan(i0, i_end, stop, lvl1, fill is not None)
        if r is None or r[2] == "stop":
            legs.append((1.0,) + (r if r else (i_end, None, "time")))
        else:
            j1 = r[0]
            legs.append((0.5, j1, r[1], "1R"))
            r2 = scan(j1 + 1, i_end, e, tgt, False) if j1 + 1 < i_end else None
            legs.append((0.5,) + (r2 if r2 else (i_end, None, "time")))
    net, gross_t, fees_t, why, m_out_last = 0.0, 0.0, 0.0, "", int(b.t[i0])
    for w, j, px, wy in legs:
        if px is None:                                      # time exit / halt / data end
            if halted or j >= n:
                jj = min(j, n) - 1
                px, m_out = b.c[jj], int(b.t[jj]) + 1
                wy = "halted" if halted else "data_end"
            else:
                px, m_out = b.o[j], int(b.t[j])
        else:
            m_out = int(b.t[j])
        x = px * (1 - side * slip)                          # every exit is a taker fill (stops, targets, time)
        g = side * (x / e - 1)
        fe = fee_in + fee * x / e
        net += w * (g - fe)
        gross_t += w * g
        fees_t += w * fe
        why = wy if not why else f"{why}+{wy}"
        m_out_last = max(m_out_last, m_out)
    fund, real = b.funding_sum(int(b.t[i0]), m_out_last, side, e, k)
    net += fund
    return {"entry_time": pd.Timestamp(int(b.t[i0]) * NS_MIN, tz="UTC"),
            "exit_time": pd.Timestamp(m_out_last * NS_MIN, tz="UTC"), "sym": b.sym, "side": side, "entry": e,
            "S": S, "why": why, "gross": gross_t, "fees": fees_t, "fund": fund, "fund_real": real, "net": net,
            "R": net / S, "held_min": m_out_last - int(b.t[i0])}


def limit_fill(b: Bars, m_a: int, m_b: int, px: float, side: int) -> int | None:
    """First bar in [m_a, m_b) that trades THROUGH a limit by 0.1% (sell limit: high >= px*(1+0.001))."""
    i, j = b.idx_at_or_after(m_a), b.idx_at_or_after(m_b)
    hit = (b.h[i:j] >= px * (1 + THROUGH)) if side == -1 else (b.l[i:j] <= px * (1 - THROUGH))
    return i + int(np.argmax(hit)) if hit.any() else None


def stop_fill(b: Bars, m_a: int, m_b: int, px: float, side: int) -> tuple[int, float] | None:
    """First bar in [m_a, m_b) that touches a stop-entry level; fill at the level, or the open if it gapped past."""
    i, j = b.idx_at_or_after(m_a), b.idx_at_or_after(m_b)
    hit = (b.l[i:j] <= px) if side == -1 else (b.h[i:j] >= px)
    if not hit.any():
        return None
    q = i + int(np.argmax(hit))
    gap = (b.o[q] <= px) if side == -1 else (b.o[q] >= px)
    return q, (b.o[q] if gap else px)


# ── statistics ────────────────────────────────────────────────────────────
def boot(t: pd.DataFrame, col: str = "R", n: int = 5000, seed: int = 15) -> np.ndarray:
    """Day-clustered bootstrap of the mean (5,000 draws)."""
    g = t.groupby(t["entry_time"].dt.floor("D"))[col]
    sums, cnts = g.sum().to_numpy(), g.size().to_numpy()
    if len(sums) == 0:
        return np.array([np.nan])
    rng = np.random.default_rng(seed)
    ix = rng.integers(0, len(sums), size=(n, len(sums)))
    return sums[ix].sum(1) / cnts[ix].sum(1)


def stats(t: pd.DataFrame, col: str = "R") -> dict:
    if t is None or len(t) == 0:
        return {"n": 0}
    r = t[col].to_numpy(float)
    w, l = r[r > 0], r[r <= 0]
    be = (-l.mean() / (w.mean() - l.mean()) * 100) if len(w) and len(l) else np.nan
    b = boot(t, col)
    yrs = max((t.entry_time.max() - t.entry_time.min()).days / 365.25, 1 / 12)
    return {"n": len(r), "days": int(t.entry_time.dt.floor("D").nunique()), "coins": int(t.sym.nunique()),
            "win": round(100 * len(w) / len(r), 1), "be_win": round(float(be), 1), "mean": round(float(r.mean()), 3),
            "pf": round(float(w.sum() / -l.sum()), 2) if l.sum() < 0 else np.inf,
            "boot5": round(float(np.nanpercentile(b, 5)), 3), "net_pct": round(float(100 * t.net.mean()), 2),
            "per_year": round(len(r) / yrs, 1)}


def without_best(t: pd.DataFrame, by: str, k: int, col: str = "R") -> float:
    key = t.entry_time.dt.floor("D") if by == "day" else t[by]
    best = t.groupby(key)[col].sum().nlargest(k).index
    return round(float(t[~key.isin(best)][col].mean()), 3)


def monte_carlo(t: pd.DataFrame, n: int = 5000, seed: int = 15) -> dict:
    g = [x.R.to_numpy() for _, x in t.sort_values("entry_time").groupby(t.entry_time.dt.floor("D"))]
    rng = np.random.default_rng(seed)
    mean, tot, dd25, dd1, ruin = [], [], [], [], 0
    for _ in range(n):
        seq = np.concatenate([rng.permutation(g[i]) for i in rng.integers(0, len(g), len(g))])
        cum = np.cumsum(seq)
        mean.append(seq.mean()); tot.append(cum[-1])
        for risk, acc in ((0.0025, dd25), (0.01, dd1)):
            eq = np.cumprod(1 + risk * seq)
            acc.append(float((eq / np.maximum.accumulate(eq) - 1).min() * 100))
        lo, hi = np.nonzero(cum <= -5)[0], np.nonzero(cum >= 5)[0]
        if len(lo) and (not len(hi) or lo[0] < hi[0]):
            ruin += 1
    q = lambda a: [round(float(np.percentile(a, p)), 3) for p in (5, 50, 95)]
    return {"mean_R": q(mean), "total_R": q(tot), "maxdd_pct_0.25": q(dd25), "maxdd_pct_1": q(dd1),
            "p_minus5_before_plus5": round(ruin / n, 3)}


def demo(t: pd.DataFrame, risk_pct: float, col: str = "R", seed: int | None = None) -> dict:
    """100,000 USDT; risk.yaml: open risk <= 5%, daily loss 3% stops new trades, notional <= 20% of equity, one
    position a coin. Same-minute order shuffled when seed is given."""
    t = t.sort_values("entry_time").copy()
    if seed is not None:
        t["_r"] = np.random.default_rng(seed).random(len(t))
        t = t.sort_values(["entry_time", "_r"])
    eq, peak, mdd, open_, taken, skipped = 100_000.0, 100_000.0, 0.0, [], 0, 0
    day, day_start = None, eq
    for _, r in t.iterrows():
        closed = [o for o in open_ if o[0] <= r.entry_time]
        for o in closed:
            eq += o[1]
        open_ = [o for o in open_ if o[0] > r.entry_time]
        peak = max(peak, eq); mdd = min(mdd, eq / peak - 1)
        d = r.entry_time.floor("D")
        if d != day:
            day, day_start = d, eq
        risk = min(risk_pct / 100, 0.20 * r.S)              # notional = risk / S capped at 20% of equity
        if (any(o[2] == r.sym for o in open_) or sum(o[3] for o in open_) + risk > 0.05
                or eq / day_start - 1 <= -0.03):
            skipped += 1
            continue
        open_.append((r.exit_time, eq * risk * r[col], r.sym, risk))
        taken += 1
    for o in open_:
        eq += o[1]
    peak = max(peak, eq); mdd = min(mdd, eq / peak - 1)
    yrs = max((t.entry_time.max() - t.entry_time.min()).days / 365.25, 1 / 12) if len(t) else 1
    return {"final_pct": round((eq / 1e5 - 1) * 100, 1), "max_dd_pct": round(mdd * 100, 1), "taken": taken,
            "skipped": skipped, "trades_a_year": round(taken / yrs, 1)}


def regimes() -> pd.DataFrame:
    r = pd.read_csv(ROOT / "scripts/research/round14/regimes_crypto.csv", parse_dates=["time"]).set_index("time")
    r["fast_bear"] = (r.close / r.close.shift(30) - 1 < -0.15)
    return r


def label_at(reg: pd.DataFrame, t: pd.Timestamp) -> tuple[str, bool]:
    """Label of the last daily bar CLOSED before t (bar dated d closes at d + 1 day)."""
    r = reg[reg.index + pd.Timedelta(days=1) <= t]
    return (str(r.regime.iloc[-1]), bool(r.fast_bear.iloc[-1])) if len(r) else ("none", False)


def selftest() -> None:
    """Walker checks on a synthetic series, and the causality check: a truncated frame gives the same ATR24."""
    idx = pd.date_range("2024-01-01", periods=600, freq="1min", tz="UTC")
    df = pd.DataFrame({"open": 100.0, "high": 100.5, "low": 99.5, "close": 100.0, "quote_volume": 1.0, "tb_quote": 0.5},
                      index=idx)
    df.iloc[300, df.columns.get_loc("high")] = 103.5          # short stop at 3% is touched at bar 300
    b = Bars.__new__(Bars)
    b.sym, b.df, b.fund = "TEST", df, None
    b.t = (idx.as_unit("ns").asi8 // NS_MIN).astype(np.int64)
    b.o, b.h, b.l, b.c, b.qv = (df[k].to_numpy(float) for k in ("open", "high", "low", "close", "quote_volume"))
    r = walk(b, 10, int(b.t[0]) + 500, -1, 0.03, 2.0, k=0)
    assert r["why"] == "stop" and abs(r["gross"] + 0.03) < 1e-9, r
    r2 = walk(b, 10, int(b.t[0]) + 200, -1, 0.03, 2.0, k=0)
    assert r2["why"] == "time" and abs(r2["gross"]) < 1e-12, r2
    df2 = df.copy(); df2.iloc[100, df2.columns.get_loc("low")] = 96.9
    b.l = df2.low.to_numpy(float)
    r3 = walk(b, 10, int(b.t[0]) + 500, -1, 0.015, 2.0, k=0)   # target 2R = 3% down = 97.0
    assert r3["why"] == "target" and abs(r3["gross"] - 0.03) < 1e-9, r3
    r4 = walk(b, 10, int(b.t[0]) + 500, -1, 0.015, 2.0, k=0, managed=True)
    assert r4["why"] == "1R+stop" and abs(r4["gross"] - 0.0075) < 1e-9, r4  # BE from the bar after 1R
    for sd in (1, -1):  # flat price, time exit: costs only, both sides lose 2 x slippage + 2 x fee
        r5 = walk(b, 200, int(b.t[0]) + 250, sd, 0.05, None, k=1)
        assert r5["why"] == "time" and r5["gross"] < 0 and abs(r5["net"] + 0.0060 / 1.003 * 1.0 + 0.001) < 2e-4, (sd, r5)
    # causality: ATR24 at t from a frame truncated at t equals the full frame's
    hb = pd.date_range("2024-01-01", periods=60 * 72, freq="1min", tz="UTC")
    rng = np.random.default_rng(1)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.001, len(hb))))
    full = pd.DataFrame({"open": c, "high": c * 1.001, "low": c * 0.999, "close": c, "quote_volume": 1.0}, index=hb)
    t = pd.Timestamp("2024-01-02 13:37:21", tz="UTC")
    a1, a2 = Bars.__new__(Bars), Bars.__new__(Bars)
    a1.df, a2.df = full, full[full.index < t.floor("min")]
    assert abs(atr24(a1, t) - atr24(a2, t)) < 1e-12
    print("selftest ok")


if __name__ == "__main__" and sys.argv[1:] == ["selftest"]:
    selftest()
