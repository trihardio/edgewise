"""Round 15 W1 shared code: BTC/ETH perp 1m bars, 5-minute open interest, causal features on a 5-minute decision
grid, a 1-minute trade walker with three entry types and costs, regime labels and statistics.

Time convention: a 1m bar stamped m covers [m, m+1). A decision at minute D (D a multiple of 5) sees bars stamped < D
and metrics rows stamped <= D-5 (the 5-minute row is treated as published one full period after its stamp: see
sanity.json `timing_*`). Orders start working at minute D + LAT (LAT = 1, one bar of latency).

Walker (adapted from scripts/research/crypto_round13/lib.walk, which was reconciled to the official engine):
- market: fill at the open of bar D+LAT, slippage against you, taker fee.
- limit (maker): resting from bar D+LAT for `valid` minutes; fills only on a bar that trades THROUGH the limit by one
  tick (long: low <= limit - tick); fill price = the limit, or the open when the bar opens through it; maker fee, no
  slippage. Unfilled = a 0R row (filled=False).
- stop entry: fills on the first bar whose high (long) reaches the trigger, at max(open, trigger) plus slippage,
  taker fee.
- After the fill: stop and target checked on every 1m bar; on the fill bar of a limit or stop entry only the stop is
  checked (the intrabar order is unknown; the pessimistic reading). Stop first when one bar touches both. A bar that
  opens past the stop fills at its open. Time exit at the open of the bar `hold` minutes after the fill bar.
  Break-even variant: once a bar's high (long) reaches +1R, the stop moves to entry + round-trip cost from the NEXT bar.
- Taker fee and slippage on every exit (targets too, conservative). Actual funding at every settlement in
  (fill, exit] (rate > 0: a long pays). Costs x k (fees and slippage), funding never scaled.
- R = net return / S, S = planned stop distance as a fraction of the fill.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
R13 = ROOT / "data" / "cache" / "round13_crypto"
SHARED = ROOT / "data" / "cache" / "binance_vision"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
SYMS = ("BTCUSDT", "ETHUSDT")
TICK = {"BTCUSDT": 0.1, "ETHUSDT": 0.01}      # Binance USDT-M tick sizes
FEE_T, FEE_M, SLIP = 0.0005, 0.0002, 0.0002    # config/markets.yaml: perp taker 0.05%, maker 0.02%, majors 2 bps
LAT = 1
DESIGN_END = pd.Timestamp("2023-01-01", tz="UTC")
NS_MIN = 60_000_000_000


def tmin(idx: pd.DatetimeIndex) -> np.ndarray:
    return idx.tz_convert(None).to_numpy("datetime64[m]").astype("int64")


def ts(m: int) -> pd.Timestamp:
    return pd.Timestamp(int(m) * NS_MIN, tz="UTC")


# ── data ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def load_metrics(sym: str) -> pd.DataFrame:
    """5-minute open interest (coins) and ratios. BTC: shared cache to 2026-10-31 + this folder's fetch after."""
    mine = pd.read_parquet(HERE / "data" / f"metrics_{sym}.parquet")[["oi", "top_ls", "ls"]]
    if sym == "BTCUSDT":
        base = pd.read_parquet(SHARED / "hourly" / "metrics_BTCUSDT.parquet")[["oi", "top_ls", "ls"]]
        mine = pd.concat([base, mine[mine.index > base.index.max()]])
    m = mine[~mine.index.duplicated()].sort_index()
    return m[m["oi"] > 0]


def load_funding(sym: str) -> pd.Series:
    f = pd.read_parquet(SHARED / "funding" / f"{sym}.parquet")["rate"]
    f2 = pd.read_parquet(R13 / "funding" / f"{sym}.parquet")["rate"]
    f = pd.concat([f, f2[f2.index > f.index.max()]]).sort_index()
    return f[~f.index.duplicated()]


def regimes() -> pd.DataFrame:
    """Per UTC day: the shared label (round 14) and the fast-bear flag (BTC 30-day return < -15%), as known at the
    END of that day. A decision on day d reads row d-1."""
    r = pd.read_csv(ROOT / "scripts" / "research" / "round14" / "regimes_crypto.csv")
    r.index = pd.to_datetime(r.pop("time"), utc=True)
    prev = r["close"].shift(30)
    r["fast"] = ((r["close"] / prev - 1) < -0.15).astype(float).where(prev.notna())
    return r[["regime", "fast"]]


class Sym:
    """One symbol: real 1m bars as arrays (walker) and the causal feature frame on the 5-minute grid (signals)."""

    def __init__(self, sym: str, feats: bool = False, lo: pd.Timestamp | None = None, hi: pd.Timestamp | None = None):
        cols = None if feats else ["open", "high", "low", "quote_volume"]   # the walker needs no more (memory)
        df = pd.read_parquet(R13 / "perp_1m" / f"{sym}.parquet", columns=cols)
        df = df[df["quote_volume"] > 0]
        if lo is not None:
            df = df[df.index >= lo]
        if hi is not None:
            df = df[df.index < hi]
        self.sym, self.tick = sym, TICK[sym]
        self.t = tmin(df.index)
        self.o, self.h, self.l = (df[k].to_numpy(float) for k in ("open", "high", "low"))
        f = load_funding(sym)
        self.f_t = f.index.tz_convert(None).to_numpy("datetime64[ms]").astype("int64")
        self.f_v = f.to_numpy(float)
        self.F = features(df, load_metrics(sym)) if feats else None

    def idx(self, minute: int, max_late: int = 5) -> int:
        i = int(np.searchsorted(self.t, minute))
        return i if i < len(self.t) and self.t[i] - minute <= max_late else -1

    def funding_sum(self, m0: int, m1: int) -> float:
        a, b = m0 * 60_000, m1 * 60_000
        k = (self.f_t > a) & (self.f_t <= b)
        return float(self.f_v[k].sum())


def features(df: pd.DataFrame, m: pd.DataFrame | None, end: pd.Timestamp | None = None) -> pd.DataFrame:
    """Causal features, one row per decision minute D (multiple of 5), from bars stamped < D and metrics stamped
    <= D-5. `end` truncates the inputs (causality test)."""
    if end is not None:
        df = df[df.index < end]
        m = None if m is None else m[m.index <= end - pd.Timedelta("5min")]
    full = pd.date_range(df.index.min(), df.index.max(), freq="1min")
    g = df.reindex(full)
    c = g["close"].ffill()
    g = pd.DataFrame({"o": g["open"].fillna(c), "h": g["high"].fillna(c), "l": g["low"].fillna(c), "c": c,
                      "qv": g["quote_volume"].fillna(0.0), "tb": g["tb_quote"].fillna(0.0)}, index=full)
    out = pd.DataFrame(index=full)
    out["c"] = g["c"]
    for W in (15, 30, 60):
        out[f"ret{W}"] = g["c"] / g["c"].shift(W) - 1
        out[f"lo{W}"] = g["l"].rolling(W).min()
        out[f"hi{W}"] = g["h"].rolling(W).max()
    for W in (30, 60):
        out[f"sh{W}"] = g["tb"].rolling(W).sum() / g["qv"].rolling(W).sum()
    lr = np.log(g["c"]).diff()
    out["rv60"] = lr.rolling(60).std() * np.sqrt(60)
    # prior 6h range, excluding the last 5-minute block (bars D-365 .. D-6)
    out["rng_hi"] = g["h"].shift(5).rolling(360).max()
    out["rng_lo"] = g["l"].shift(5).rolling(360).min()
    out["c_prev5"] = g["c"].shift(5)
    # sample: the row of bar D-1 describes decision D
    F = out[(out.index.minute % 5) == 4].copy()
    F.index = F.index + pd.Timedelta("1min")
    # hourly ATR(24) in %, known at the hour bar's close
    h1 = g.resample("1h", label="left", closed="left").agg({"h": "max", "l": "min", "c": "last"})
    pc = h1["c"].shift(1)
    tr = pd.concat([h1["h"] - h1["l"], (h1["h"] - pc).abs(), (h1["l"] - pc).abs()], axis=1).max(axis=1)
    atr = tr.rolling(24).mean() / h1["c"]
    atr.index = atr.index + pd.Timedelta("1h")
    if end is not None:
        atr = atr[atr.index <= end]
    F["atr"] = atr.reindex(F.index, method="ffill", limit=12)
    # taker-share z-scores against the trailing 30 days of the same 5-minute grid (current value excluded)
    for W in (30, 60):
        s = F[f"sh{W}"]
        mu, sd = s.shift(1).rolling(8640, min_periods=2000).mean(), s.shift(1).rolling(8640, min_periods=2000).std()
        F[f"zsh{W}"] = (s - mu) / sd
    if m is not None and len(m):
        grid = pd.date_range(m.index.min().floor("5min"), max(m.index.max(), F.index.max()), freq="5min")  # reach the last decision
        oi = m["oi"].reindex(grid)
        # archive faults (sanity.json): a 5-minute OI change over 10% while price moved under 2% in the same 5
        # minutes. Causal mask: a decision is OI-invalid when such a row lies in the 3 hours of rows it can see.
        px = g["c"].shift(1).reindex(grid)                      # close of bar T-1 = the price at stamp T
        fault = ((oi / oi.shift(1) - 1).abs() > 0.10) & ((px / px.shift(1) - 1).abs() < 0.02)
        bad3h = fault.astype(float).rolling(37, min_periods=1).max()
        for W in (30, 60):
            d = oi / oi.shift(W // 5) - 1
            # robust scale: 1.4826 x the median |change| over the prior 30 days (faults do not inflate it)
            sd = 1.4826 * d.abs().shift(1).rolling(8640, min_periods=2000).median()
            z = d / sd
            # decision D reads the row stamped D-5
            F[f"doi{W}"] = d.shift(1).reindex(F.index)
            F[f"zoi{W}"] = z.shift(1).reindex(F.index)
        F["oi_ok"] = (bad3h.shift(1).reindex(F.index) == 0)
    else:
        for W in (30, 60):
            F[f"doi{W}"] = np.nan
            F[f"zoi{W}"] = np.nan
        F["oi_ok"] = False
    # regime of the previous UTC day
    R = regimes()
    day = F.index.floor("D") - pd.Timedelta("1D")
    F["regime"] = R["regime"].reindex(day).to_numpy()
    F["fast"] = R["fast"].reindex(day).to_numpy()
    F["D"] = tmin(F.index)
    return F


# ── walker ───────────────────────────────────────────────────────────────────────────────────────────────────────
def walk(b: Sym, D: int, side: int, etype: str, px: float, valid: int, S: float, tR: float, hold: int,
         be: bool = False, k: float = 1.0) -> dict | None:
    """One signal. Returns None when bars are missing; a dict with filled False for an unfilled order."""
    i0 = b.idx(D + LAT)
    if i0 < 0 or not (S > 0):
        return None
    slip, fee_t, fee_m = SLIP * k, FEE_T * k, FEE_M * k
    if etype == "mkt":
        jf, e, fee_in = i0, b.o[i0] * (1 + side * slip), fee_t
    else:
        i_end = int(np.searchsorted(b.t, D + LAT + valid))
        oo, hh, ll = b.o[i0:i_end], b.h[i0:i_end], b.l[i0:i_end]
        if etype == "lim":
            hit = (ll <= px - b.tick) if side == 1 else (hh >= px + b.tick)
        else:  # stop entry
            hit = (hh >= px) if side == 1 else (ll <= px)
        if not hit.any():
            return {"D": D, "filled": False, "R": 0.0, "net": 0.0, "S": S, "side": side, "why": "unfilled"}
        j = int(np.argmax(hit))
        jf = i0 + j
        if etype == "lim":
            e = min(oo[j], px) if side == 1 else max(oo[j], px)
            fee_in = fee_m
        else:
            e = (max(oo[j], px) if side == 1 else min(oo[j], px)) * (1 + side * slip)
            fee_in = fee_t
    m_fill = int(b.t[jf])
    i1 = b.idx(m_fill + hold, max_late=30)
    if i1 < 0 or i1 <= jf:
        return None
    stop = e * (1 - side * S)
    target = e * (1 + side * tR * S)
    hi, lo, op = b.h[jf:i1], b.l[jf:i1], b.o[jf:i1]
    if side == 1:
        s_hit, t_hit = lo <= stop, hi >= target
    else:
        s_hit, t_hit = hi >= stop, lo <= target
    if etype != "mkt":
        t_hit = t_hit.copy()
        t_hit[0] = False
    if be:
        rt = fee_in + fee_t + slip                      # break-even level covers the round-trip cost (entry slip is in e)
        one_r = (hi >= e * (1 + S)) if side == 1 else (lo <= e * (1 - S))
        if one_r.any():
            ja = int(np.argmax(one_r)) + 1                # active from the next bar
            st2 = e * (1 + side * rt)
            if ja < len(hi):
                s2 = (lo[ja:] <= st2) if side == 1 else (hi[ja:] >= st2)
                s_hit = s_hit.copy()
                s_hit[ja:] |= s2
                stop_arr = np.full(len(hi), stop)
                stop_arr[ja:] = st2
            else:
                stop_arr = np.full(len(hi), stop)
        else:
            stop_arr = np.full(len(hi), stop)
    else:
        stop_arr = None
    js = int(np.argmax(s_hit)) if s_hit.any() else 10**9
    jt = int(np.argmax(t_hit)) if t_hit.any() else 10**9
    if js <= jt and js < 10**9:
        j = js
        st = stop if stop_arr is None else stop_arr[j]
        gap = (op[j] <= st) if side == 1 else (op[j] >= st)
        x0, why = (op[j] if (gap and j > 0) else st), ("stop" if st == stop else "be")
        m_out = int(b.t[jf + j])
    elif jt < 10**9:
        j = jt
        gap = (op[j] >= target) if side == 1 else (op[j] <= target)
        x0, why = (op[j] if (gap and j > 0) else target), "target"
        m_out = int(b.t[jf + j])
    else:
        x0, why, m_out = b.o[i1], "time", int(b.t[i1])
    x = x0 * (1 - side * slip)
    gross = side * (x / e - 1)
    fees = fee_in + fee_t * (x / e)
    fund = side * b.funding_sum(m_fill, m_out)
    net = gross - fees - fund
    return {"D": D, "filled": True, "fill_min": m_fill, "exit_min": m_out, "side": side, "entry": e, "exit": x,
            "S": S, "why": why, "gross": gross, "fees": fees, "fund": fund, "net": net, "R": net / S}


def run(b: Sym, plan: pd.DataFrame, k: float = 1.0) -> pd.DataFrame:
    """plan rows: D, side, etype, px, valid, S, tR, hold, be. One position or pending order at a time (this coin,
    this version): a signal while busy is skipped."""
    rows, busy = [], -1
    for r in plan.sort_values("D").itertuples(index=False):
        if r.D < busy:
            continue
        w = walk(b, int(r.D), int(r.side), r.etype, float(r.px), int(r.valid), float(r.S), float(r.tR),
                 int(r.hold), bool(r.be), k)
        if w is None:
            continue
        busy = (w["exit_min"] + 1) if w["filled"] else (int(r.D) + LAT + int(r.valid))
        w["sym"] = b.sym
        for c in plan.columns:
            if c not in w:
                w[c] = getattr(r, c)
        rows.append(w)
    t = pd.DataFrame(rows)
    if not t.empty:
        t["time"] = pd.to_datetime(t["D"].to_numpy() * NS_MIN, utc=True)
    return t


# ── statistics ───────────────────────────────────────────────────────────────────────────────────────────────────
def day_groups(t: pd.DataFrame, col: str = "R") -> tuple[np.ndarray, np.ndarray]:
    g = t.groupby(t["time"].dt.floor("D"))[col].agg(["sum", "count"])
    return g["sum"].to_numpy(float), g["count"].to_numpy(float)


def boot(t: pd.DataFrame, n: int = 5000, seed: int = 15) -> np.ndarray:
    """Day-clustered bootstrap of the mean R (all signals, unfilled = 0)."""
    s, c = day_groups(t)
    rng = np.random.default_rng(seed)
    k = rng.integers(0, len(s), size=(n, len(s)))
    return s[k].sum(1) / c[k].sum(1)


def stats(t: pd.DataFrame) -> dict:
    if t is None or t.empty:
        return {"n": 0}
    f = t[t["filled"]]
    R = t["R"].to_numpy(float)
    Rf = f["R"].to_numpy(float)
    w, ls = Rf[Rf > 0], Rf[Rf <= 0]
    days = t["time"].dt.floor("D")
    top10 = t.groupby(days)["R"].sum().nlargest(10).index
    yrs = max((t["time"].max() - t["time"].min()).days / 365.25, 0.5)
    by_sym = {s[:3]: float(t.loc[t["sym"] == s, "R"].mean()) for s in SYMS if (t["sym"] == s).any()}
    return {"signals": int(len(t)), "n": int(len(f)), "fill": float(len(f) / len(t)), "days": int(days.nunique()),
            "win": float((Rf > 0).mean()) if len(Rf) else float("nan"),
            "be_win": float(abs(ls.mean()) / (w.mean() + abs(ls.mean()))) if len(w) and len(ls) else float("nan"),
            "meanR": float(R.mean()), "meanR_filled": float(Rf.mean()) if len(Rf) else float("nan"),
            "pf": float(w.sum() / abs(ls.sum())) if ls.sum() < 0 else float("inf"),
            "net_pct": float(f["net"].mean() * 100) if len(f) else float("nan"),
            "S_pct": float(f["S"].mean() * 100) if len(f) else float("nan"),
            "boot5": float(np.percentile(boot(t, 2000), 5)) if days.nunique() >= 3 else float("nan"),
            "noTop10d": float(t.loc[~days.isin(top10), "R"].mean()) if days.nunique() > 10 else float("nan"),
            "by_sym": by_sym, "per_year": float(len(f) / yrs),
            "why": f["why"].value_counts().to_dict() if len(f) else {}}


def split(t: pd.DataFrame, which: str) -> pd.DataFrame:
    if t is None or t.empty:
        return t
    return t[t["time"] < DESIGN_END] if which == "design" else t[t["time"] >= DESIGN_END]


def ts_index(D) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(pd.to_datetime(np.asarray(D, dtype="int64") * NS_MIN, utc=True))
