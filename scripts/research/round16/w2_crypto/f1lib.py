"""Round 16 W2, F1: noise-band trend-day capture (Zarattini, Aziz, Barbon 2024) on BTC/ETH/SOL perp 1m bars.

Time convention (round 15 W1): a 1m bar stamped j covers [j, j+1). A decision at minute m reads bars stamped < m
(the close of bar m-1). Orders fill at the open of bar m+1 (one bar latency). Everything runs on a full minute grid
(missing minutes = flat bars at the previous close, volume 0), so global bar index g = day * 1440 + minute.

Session: anchor offset A (0 = UTC day, 810 = 13:30 UTC) and length L (1440 or 390). Bars A .. A+L-1 belong to the
session; the time exit fills at the open of bar A+L (for the UTC session: the next day's 00:00 bar).
Per session bar j (closed): mv = |c_j / open_A - 1|; sigma_j = mean of mv at the same j over the previous `look`
sessions; UB = max(open_A, prev) * (1 + sigma), LB = min(open_A, prev) * (1 - sigma), prev = the close of the bar
before the previous session's end (UTC: that is the anchor open itself, no gap); VWAP from the anchor
(typical price x quote volume). Hard stop at entry: the anchor open (R unit). Costs as round 15 W1 (taker 0.05%,
slippage 2 bps a side, real funding at every 8h stamp in (fill, exit], x k on fees and slippage).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
R13 = ROOT / "data" / "cache" / "round13_crypto"
SHARED = ROOT / "data" / "cache" / "binance_vision"
FEE_T, SLIP = 0.0005, 0.0002
DESIGN_END = pd.Timestamp("2023-01-01", tz="UTC")
NS_MIN = 60_000_000_000
COINS = ("BTCUSDT", "ETHUSDT", "SOLUSDT")


def load_funding(sym: str) -> pd.Series:
    f = pd.read_parquet(SHARED / "funding" / f"{sym}.parquet")["rate"]
    p2 = R13 / "funding" / f"{sym}.parquet"
    if p2.exists():
        f2 = pd.read_parquet(p2)["rate"]
        f = pd.concat([f, f2[f2.index > f.index.max()]])
    f = f.sort_index()
    return f[~f.index.duplicated()]


def regimes() -> pd.DataFrame:
    """Round 14 shared label and fast-bear flag per UTC day, as known at the END of that day (round 15 W1 lib)."""
    r = pd.read_csv(ROOT / "scripts" / "research" / "round14" / "regimes_crypto.csv")
    r.index = pd.to_datetime(r.pop("time"), utc=True)
    prev = r["close"].shift(30)
    r["fast"] = ((r["close"] / prev - 1) < -0.15).astype(float).where(prev.notna())
    return r[["regime", "fast"]]


class Coin:
    """One coin on a full 1m grid. Default: this round's files. Phase 2: pass `df` (1m bars, UTC index, columns open
    high low close quote_volume), `funding` (rate Series, UTC index, may be empty), `reg` (regimes() frame or None)."""

    def __init__(self, sym: str, df: pd.DataFrame | None = None, funding: pd.Series | None = None,
                 reg: pd.DataFrame | None = None, slip: float = SLIP):
        self.slip = slip
        if df is None:
            p = HERE / "data" / "perp_1m" / f"{sym}.parquet"
            if not p.exists():
                p = R13 / "perp_1m" / f"{sym}.parquet"
            df = pd.read_parquet(p, columns=["open", "high", "low", "close", "quote_volume"])
            funding, reg = load_funding(sym), regimes()
        df = df[["open", "high", "low", "close", "quote_volume"]].astype(float)
        df = df[~df.index.duplicated()].sort_index()
        first = df.index[0].normalize() + (pd.Timedelta(days=1) if df.index[0] != df.index[0].normalize() else pd.Timedelta(0))
        last = df.index[-1].normalize()  # last full day ends before this
        grid = pd.date_range(first, last, freq="1min", inclusive="left", tz="UTC")
        df = df.reindex(grid)
        c = df["close"].ffill()
        for k in ("open", "high", "low"):
            df[k] = df[k].fillna(c)
        df["close"] = c
        df["quote_volume"] = df["quote_volume"].fillna(0.0)
        self.sym = sym
        self.t0 = grid[0]
        self.ndays = len(grid) // 1440
        n = self.ndays * 1440
        self.o, self.h, self.l, self.c, self.qv = (df[k].to_numpy(float)[:n] for k in ("open", "high", "low", "close",
                                                                                         "quote_volume"))
        tp = (self.h + self.l + self.c) / 3.0
        self.tpv = tp * self.qv
        self.days = pd.date_range(self.t0, periods=self.ndays, freq="D")
        f = funding if funding is not None else pd.Series(dtype=float, index=pd.DatetimeIndex([], tz="UTC"))
        g = ((f.index - self.t0) / pd.Timedelta(minutes=1)).to_numpy(float)
        self.f_g, self.f_v = g, f.to_numpy(float)
        if reg is None:
            self.reg = np.full(self.ndays, "none", dtype=object)
            self.fast = np.full(self.ndays, np.nan)
        else:
            prev = reg.reindex(self.days - pd.Timedelta(days=1))  # the day before's label
            self.reg = prev["regime"].fillna("none").to_numpy(object)
            self.fast = prev["fast"].to_numpy(float)

    def funding_sum(self, g0: int, g1: int) -> float:
        k = (self.f_g > g0) & (self.f_g <= g1)
        return float(self.f_v[k].sum())


@dataclass
class Session:
    """Band arrays for one anchor (A, L) and lookback, shape (ndays, L), indexed by session bar j (closed)."""
    A: int
    L: int
    look: int
    anchor: np.ndarray   # open at the anchor bar, per day
    prev: np.ndarray     # reference close for the gap term
    c: np.ndarray        # closes (ndays, L)
    ub: np.ndarray
    lb: np.ndarray
    vwap: np.ndarray
    sig: np.ndarray


def session(cn: Coin, A: int, L: int, look: int) -> Session:
    D = cn.ndays
    C = cn.c.reshape(D, 1440)
    O = cn.o.reshape(D, 1440)
    if A + L <= 1440:
        c = C[:, A:A + L]
        tpv = cn.tpv.reshape(D, 1440)[:, A:A + L]
        qv = cn.qv.reshape(D, 1440)[:, A:A + L]
    else:
        raise ValueError("session must end within the day grid")
    anchor = O[:, A]
    if A == 0 and L == 1440:
        prev = anchor.copy()                       # 24/7: the previous close is the anchor open itself
    else:
        prev = np.r_[np.nan, C[:-1, A + L - 1]]   # close of the previous session's last bar
    mv = np.abs(c / anchor[:, None] - 1.0)
    cs = np.cumsum(np.vstack([np.zeros((1, L)), mv]), axis=0)
    sig = np.full_like(mv, np.nan)
    sig[look:] = (cs[look:-1] - cs[:-look - 1]) / look   # rows d-look .. d-1
    hi_ref = np.fmax(anchor, prev)
    lo_ref = np.fmin(anchor, prev)
    ub = hi_ref[:, None] * (1 + sig)
    lb = lo_ref[:, None] * (1 - sig)
    cq = np.cumsum(qv, axis=1)
    vwap = np.where(cq > 0, np.cumsum(tpv, axis=1) / np.where(cq > 0, cq, 1), np.nan)
    vwap = pd.DataFrame(vwap).T.ffill().T.to_numpy()     # before the first traded bar: undefined
    vwap = np.where(np.isnan(vwap), anchor[:, None], vwap)
    return Session(A, L, look, anchor, prev, c, ub, lb, vwap, sig)


@dataclass
class Ver:
    name: str
    interval: int = 30          # minutes between decision marks (1 = every minute)
    trail: str = "vwap"         # "vwap" = max(band, VWAP); "band" = band only; "none" = fixed exits
    every_min_trail: bool = False
    entry: str = "mkt"          # "mkt" or "stop"
    A: int = 0
    L: int = 1440
    look: int = 14
    target_r: float = 0.0       # > 0: fixed target in R (with trail "none")
    cost_gate: float = 0.0      # sigma at the mark >= cost_gate x round trip
    sides: tuple = (1, -1)
    regimes: tuple | None = None    # allowed (label) values, None = all
    fast_ok: tuple | None = None    # allowed fast-bear values (0.0 / 1.0), None = all
    be: bool = False            # break-even after +1R (from the next bar)
    no_entry_last: int = 60


def _first(mask: np.ndarray) -> int:
    return int(np.argmax(mask)) if mask.any() else -1


def run_coin(cn: Coin, v: Ver, k: float = 1.0, forced: list[tuple[int, int, int]] | None = None,
             days: np.ndarray | None = None) -> list[dict]:
    """All trades of one coin for version v. `forced`: list of (day, session bar j of the decision close, side):
    controls enter only there (no signal, no reversal) and exit by the version's rules."""
    s = session(cn, v.A, v.L, v.look)
    slip, fee = cn.slip * k, FEE_T * k
    rt = 2 * (FEE_T + cn.slip)
    out: list[dict] = []
    L = v.L
    marks = np.arange(v.interval, L + 1, v.interval) - 1      # session bar j whose close is read at each mark
    marks = marks[marks <= L - 2]                               # the fill bar j+2 must lie inside the session
    last_entry_j = L - v.no_entry_last - 2
    fdict: dict[int, list[tuple[int, int]]] = {}
    if forced is not None:
        for d, j, sd in forced:
            fdict.setdefault(d, []).append((j, sd))
    rng_days = range(cn.ndays) if days is None else days
    for d in rng_days:
        if d + 1 >= cn.ndays and v.A + v.L >= 1440:
            continue
        if np.isnan(s.sig[d, 0]) or np.isnan(s.prev[d]):
            continue
        if forced is None:
            if v.regimes is not None and cn.reg[d] not in v.regimes:
                continue
            if v.fast_ok is not None and cn.fast[d] not in v.fast_ok:
                continue
        elif d not in fdict:
            continue
        base = d * 1440 + v.A
        c, ub, lb, vw, sig = s.c[d], s.ub[d], s.lb[d], s.vwap[d], s.sig[d]
        anc = s.anchor[d]
        if v.trail == "vwap":
            trL, trS = np.maximum(ub, vw), np.minimum(lb, vw)
        else:
            trL, trS = ub, lb
        entL, entS = c > trL, c < trS
        if v.cost_gate > 0:
            ok = sig >= v.cost_gate * rt
            entL, entS = entL & ok, entS & ok
        exL, exS = c < trL, c > trS                 # trailing exit condition per closed bar
        end_g = base + L                            # time-exit fill bar (global)
        is_mark = np.zeros(L, bool)
        is_mark[marks] = True
        queue = sorted(fdict[d]) if forced is not None else None
        j = 0                                        # next session bar index we may decide on
        pend_side, pend_j = 0, -1                   # reversal carried to the next entry
        while True:
            # ── find the next entry decision bar je and side
            if pend_side:
                je, side = pend_j, pend_side
                pend_side = 0
            elif queue is not None:
                queue = [q for q in queue if q[0] >= j]
                if not queue:
                    break
                je, side = queue.pop(0)
                if je > last_entry_j:
                    break
            else:
                cand = marks[(marks >= j) & (marks <= last_entry_j)]
                if not len(cand):
                    break
                if v.entry == "stop":
                    je, side, stop_fill = _stop_entry(cn, v, s, d, cand, entL, entS, trL, ub, lb, slip)
                    if je < 0:
                        break
                else:
                    stop_fill = None
                    hitL = entL[cand] if 1 in v.sides else np.zeros(len(cand), bool)
                    hitS = entS[cand] if -1 in v.sides else np.zeros(len(cand), bool)
                    i = _first(hitL | hitS)
                    if i < 0:
                        break
                    je = int(cand[i])
                    side = 1 if hitL[i] else -1
            # ── fill
            if queue is None and v.entry == "stop" and stop_fill is not None:
                gf, e = stop_fill
                fee_in = fee
            else:
                gf = base + je + 2
                e = cn.o[gf] * (1 + side * slip)
                fee_in = fee
            S = side * (e / anc - 1)                     # distance to the anchor stop as a fraction
            if not (S > 0):
                j = je + 1
                if queue is None and v.entry == "stop":
                    j = max(j, gf - base)
                continue
            stop = anc
            target = e * (1 + side * v.target_r * S) if v.target_r > 0 else None
            # ── exit candidates
            jf = gf - base                               # session bar of the fill
            x_trail, why_trail, rev = end_g, "time", 0
            if v.trail != "none":
                ex = exL if side == 1 else exS
                if v.every_min_trail:
                    rng = np.arange(jf, L - 1)
                else:
                    rng = marks[marks >= jf]
                rng = rng[rng <= L - 2]
                i = _first(ex[rng]) if len(rng) else -1
                if i >= 0:
                    jx = int(rng[i])
                    x_trail, why_trail = base + jx + 2, "trail"
                    opp = entS[jx] if side == 1 else entL[jx]
                    if queue is None and opp and jx <= last_entry_j and (-side) in v.sides and is_mark[jx]:
                        rev = jx
            hi, lo, op = cn.h[gf:x_trail], cn.l[gf:x_trail], cn.o[gf:x_trail]
            s_hit = (lo <= stop) if side == 1 else (hi >= stop)
            stop_arr = None
            if v.be:
                one = (hi >= e * (1 + S)) if side == 1 else (lo <= e * (1 - S))
                ia = _first(one)
                if ia >= 0 and ia + 1 < len(hi):
                    st2 = e * (1 + side * rt * k)
                    s2 = (lo[ia + 1:] <= st2) if side == 1 else (hi[ia + 1:] >= st2)
                    s_hit = s_hit.copy()
                    s_hit[ia + 1:] |= s2
                    stop_arr = np.full(len(hi), stop)
                    stop_arr[ia + 1:] = st2
            if v.entry == "stop" and queue is None and len(s_hit):
                pass  # stop checked on the fill bar too (pessimistic for a stop entry)
            js = _first(s_hit)
            jt = -1
            if target is not None:
                t_hit = (hi >= target) if side == 1 else (lo <= target)
                if v.entry == "stop" and queue is None and len(t_hit):
                    t_hit = t_hit.copy()
                    t_hit[0] = False
                jt = _first(t_hit)
            if js >= 0 and (jt < 0 or js <= jt):
                st = stop if stop_arr is None else stop_arr[js]
                gap = (op[js] <= st) if side == 1 else (op[js] >= st)
                x0, why, gx = (op[js] if (gap and js > 0) else st), ("stop" if st == stop else "be"), gf + js
                rev = 0
            elif jt >= 0:
                gap = (op[jt] >= target) if side == 1 else (op[jt] <= target)
                x0, why, gx = (op[jt] if (gap and jt > 0) else target), "target", gf + jt
                rev = 0
            else:
                gx = x_trail
                x0, why = cn.o[gx], why_trail
            x = x0 * (1 - side * slip)
            gross = side * (x / e - 1)
            fees = fee_in + fee * (x / e)
            fund = side * cn.funding_sum(gf, gx)
            net = gross - fees - fund
            out.append({"sym": cn.sym, "day": d, "j": je, "side": side, "g_fill": gf, "g_exit": gx, "entry": e,
                        "exit": x, "S": S, "why": why, "gross": gross, "fees": fees, "fund": fund, "net": net,
                        "R": net / S, "regime": cn.reg[d], "fast": cn.fast[d], "sig": float(sig[je])})
            j = (gx - base) - 1                          # next decision bar after the exit fill
            if rev:
                pend_side, pend_j = -side, rev
            if gx >= end_g:
                break
    return out


def _stop_entry(cn: Coin, v: Ver, s: Session, d: int, cand, entL, entS, trL, ub, lb, slip):
    """V07: at each mark, if already beyond the trailing level -> market entry as V01; else a resting stop at UB/LB
    (OCO) for the bars until the next mark. Returns (decision bar, side, (fill bar, price) or None)."""
    base = d * 1440 + v.A
    for jm in cand:
        jm = int(jm)
        if entL[jm] and 1 in v.sides:
            return jm, 1, None
        if entS[jm] and -1 in v.sides:
            return jm, -1, None
        a, b = base + jm + 2, min(base + jm + 2 + v.interval, base + v.L)
        hi, lo, op = cn.h[a:b], cn.l[a:b], cn.o[a:b]
        up = (hi >= ub[jm]) if 1 in v.sides else np.zeros(len(hi), bool)
        dn = (lo <= lb[jm]) if -1 in v.sides else np.zeros(len(hi), bool)
        iu, idn = _first(up), _first(dn)
        if iu < 0 and idn < 0:
            continue
        if idn < 0 or (0 <= iu <= idn):          # both on one bar: take the up side (arbitrary, rare)
            return jm, 1, (a + iu, max(op[iu], ub[jm]) * (1 + slip))
        return jm, -1, (a + idn, min(op[idn], lb[jm]) * (1 - slip))
    return -1, 0, None


def frame(rows: list[dict], cn_t0: pd.Timestamp) -> pd.DataFrame:
    t = pd.DataFrame(rows)
    if t.empty:
        return t
    t["time"] = cn_t0 + pd.to_timedelta(t["g_fill"], unit="min")
    t["filled"] = True
    return t


# ── statistics (as round 15 W1 lib.stats, plus per-year and per-regime) ──────────────────────────────────────────
def boot_mean(t: pd.DataFrame, n: int = 5000, seed: int = 16) -> np.ndarray:
    g = t.groupby(t["time"].dt.floor("D"))["R"].agg(["sum", "count"])
    s, c = g["sum"].to_numpy(float), g["count"].to_numpy(float)
    rng = np.random.default_rng(seed)
    k = rng.integers(0, len(s), size=(n, len(s)))
    return s[k].sum(1) / c[k].sum(1)


def stats(t: pd.DataFrame) -> dict:
    if t is None or t.empty:
        return {"n": 0}
    R = t["R"].to_numpy(float)
    w, ls = R[R > 0], R[R <= 0]
    days = t["time"].dt.floor("D")
    top10 = t.groupby(days)["R"].sum().nlargest(10).index
    yrs = max((t["time"].max() - t["time"].min()).days / 365.25, 0.5)
    best_coin = t.groupby("sym")["R"].sum().idxmax()
    return {"n": int(len(t)), "days": int(days.nunique()), "win": float((R > 0).mean()),
            "be_win": float(abs(ls.mean()) / (w.mean() + abs(ls.mean()))) if len(w) and len(ls) else float("nan"),
            "meanR": float(R.mean()), "pf": float(w.sum() / abs(ls.sum())) if ls.sum() < 0 else float("inf"),
            "net_pct": float(t["net"].mean() * 100), "gross_pct": float(t["gross"].mean() * 100),
            "S_pct": float(t["S"].mean() * 100), "medS_pct": float(t["S"].median() * 100),
            "boot5": float(np.percentile(boot_mean(t, 2000), 5)) if days.nunique() >= 3 else float("nan"),
            "noTop10d": float(t.loc[~days.isin(top10), "R"].mean()) if days.nunique() > 10 else float("nan"),
            "noBestCoin": float(t.loc[t["sym"] != best_coin, "R"].mean()) if t["sym"].nunique() > 1 else float("nan"),
            "per_year": float(len(t) / yrs), "why": t["why"].value_counts().to_dict()}
