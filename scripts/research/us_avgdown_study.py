"""US averaging-down study (2026-12-04): the IDX design (scripts/research/idx_avgdown_study.py) on US stocks.

Question: for a long already in drawdown, HOLD vs CUT vs ADD blind vs ADD on confirmation (reclaim, + volume, + breadth).
Same design as the IDX study; only the data, costs, liquidity filter and breadth source change. Rules fixed in PARAMS
before any result was seen; one pass, no tuning.

Data: universe = config/universe/ndx100.csv (the batch universe `ndx100` in src/edgewise/backtest/batch.py: today's
Nasdaq-100, about 101 rows). Every name is listed today, so no dead or delisted stock is in it (survivorship, and
index-inclusion bias: names that grew into the index). Bars through edgewise.data.market.load_ohlcv (Yahoo, auto-adjusted
for splits and dividends): the disk-cached window 2018-01-01..2026-11-28 (end exclusive) plus one window per stock
2009-01-01..2018-01-10 (downloaded once, then cached by load_ohlcv). The older window is scaled onto the cached one by
the median close ratio on the overlap days (2018-01-02..2018-01-09), which absorbs any dividend re-adjustment between
the two downloads; a ratio more than 20% from 1 is read as a split and the old volume is divided by it.
Price filter: Yahoo's prices are split-adjusted, so the $5 test uses the adjusted close times the product of the
stock's later splits (yfinance Ticker.splits, one request per stock); dividends are not undone, so the estimate is a
little under the real price (the filter is slightly stricter early on). Dollar volume = adjusted close x split-adjusted
volume (about the real dollar volume times the dividend factor).
Closes only, as in the IDX study: US opens are real, but a decision on the close of day t fills at the close of the
next session with volume > 0, so the result is comparable to IDX. Sessions = dates on which at least 20 stocks have a
bar; per-stock averages and the 60-session high use the stock's own bars.

Rules:
- Event: close_t <= (1-D) x max(close over the stock's prior 60 sessions) and the previous close was above that
  threshold; liquid at t (20-session mean close x volume >= $20m) and price >= $5 (see above). Re-arm after 60 own
  sessions. D in {0.20, 0.30, 0.40}. P0 = that 60-session high; the holder owns 1 unit bought at P0 (paid P0 x (1+c)).
- Policies (add = cash 0.5 x P0, one shot): HOLD; CUT (sell at the next tradable close); ADD_BLIND (add at the next
  tradable close); ADD_R1 (trigger = first session 1..40 after t with close > own 20-session mean close; add at the next
  tradable close after it; none = HOLD); ADD_R2 = R1 and trigger-day volume >= 1.2 x its 20-session mean; ADD_R3 = R1
  and breadth >= 0.40 on the trigger day (NaN = false); ADD_R4 = all three. R2-R4 read on the R1 trigger day only.
- Breadth: computed here, causally: on each session, the share of universe stocks with a bar that session and at least
  50 own bars whose close is above their own 50-session mean close (that session's close included, nothing later).
  Fewer than 20 such stocks = NaN.
- Exits: X0 hold to the horizon. X1: before an add (or with none) a close more than 10% below the event-day close,
  after an add a close more than 10% below the add's fill, sells everything at the next tradable close; a stop signal
  before the add's fill cancels the add.
- Horizons N = 60, 120, 250 sessions; an event is used for N only if t+N is inside the panel. Data stopping inside the
  horizon is valued at the last close (forward-filled).
- Costs: config/markets.yaml US fees are 0 (placeholder); a stated slippage of 0.05% a side is the whole cost.
- Controls: (a) the same stocks on random liquid days (10 per event, seed 7) more than 60 sessions from that stock's
  events, same split, held N sessions; the as-written variant drops the 60 sessions before events too (uses the
  future), the causal one drops only the 60 after; (b) for each add, the mean return of every other liquid stock bought
  at the same fill close and sold at the same horizon close.
- Bootstrap: 1,000 resamples of event months (seed 11), 90% interval. Splits by event date: 2018+ and 2009-17.
- Lookahead: every add's fill asserted after its trigger; 300 sampled R1/R3/R4 triggers per D recomputed from bars cut
  at the trigger date (R3/R4 breadth rebuilt from every stock's closes up to that date); 300 sampled events re-derived
  from the stock's bars up to the event date.

The engine below (arrays .. report) is shared with scripts/research/crypto_avgdown_study.py.
Run (repo root):  PYTHONPATH=src .venv/bin/python scripts/research/us_avgdown_study.py
Writes data/results/us_avgdown_study.json and .txt (refuses to overwrite either).
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
import warnings
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

PARAMS = {
    "D": [0.20, 0.30, 0.40], "lookback_high": 60, "rearm": 60, "horizons": [60, 120, 250],
    "add_frac": 0.5, "trigger_window": 40, "ma": 20, "vol_mult": 1.2, "breadth_ma": 50, "breadth_min": 0.40,
    "breadth_min_valid": 20, "liq_min_value": 20e6, "liq_window": 20, "min_price": 5.0, "cost": 0.0005, "stop": 0.10,
    "control_per_event": 10, "control_gap": 60, "control_seed": 7, "boot_n": 1000, "boot_seed": 11,
    "split": "2018-01-01", "split_labels": ["2018+", "2009-17"], "calendar_min_stocks": 20, "bounds": ["last"],
    "universe": "ndx100", "start": "2009-01-01", "cached_start": "2018-01-01", "end": "2026-11-28",
    "seam_end": "2018-01-10",
}
POLICIES = ["HOLD", "CUT", "ADD_BLIND", "ADD_R1", "ADD_R2", "ADD_R3", "ADD_R4"]
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "results"


# ── engine (shared with crypto_avgdown_study.py) ─────────────
def arrays(syms, frames, cal, P, mem=None, no_event=()):
    """frames[s]: close, volume, liq (per-bar traded value), px (price for the minimum-price test).
    mem: T x S bool, the stock may be used that session (point-in-time membership); None = always."""
    T, S = len(cal), len(syms)
    CL, VO, MA, VMA, TV, HI, PREV, PX, MB = (np.full((T, S), np.nan) for _ in range(9))
    pos_of = pd.Series(np.arange(T), index=cal)
    off_cal = 0
    for j, s in enumerate(syms):
        df = frames[s]
        keep = df.index.isin(cal)
        off_cal += int((~keep).sum())
        df = df[keep]
        c, v = df["close"], df["volume"].clip(lower=0)
        idx = pos_of[df.index].to_numpy()
        w, L, b = P["ma"], P["lookback_high"], P["breadth_ma"]
        CL[idx, j] = c; VO[idx, j] = v; PX[idx, j] = df["px"]
        MA[idx, j] = c.rolling(w, min_periods=w).mean()
        VMA[idx, j] = v.rolling(w, min_periods=w).mean()
        TV[idx, j] = df["liq"].rolling(P["liq_window"], min_periods=P["liq_window"]).mean()
        HI[idx, j] = c.shift(1).rolling(L, min_periods=L).max()  # prior 60 own sessions, today excluded
        PREV[idx, j] = c.shift(1)
        MB[idx, j] = c.rolling(b, min_periods=b).mean()  # breadth average, closes up to and including today
    HAS = ~np.isnan(CL)
    TRAD = HAS & (np.nan_to_num(VO) > 0)
    CF = pd.DataFrame(CL).ffill().to_numpy()
    LAST = np.array([np.nonzero(HAS[:, j])[0].max() for j in range(S)])
    CFZ = CF.copy()  # zero bound: a stock whose data stops before the panel's end is worth 0 after its last bar
    for j in range(S):
        if LAST[j] < T - 1:
            CFZ[LAST[j] + 1:, j] = 0.0
    MEM = np.ones((T, S), bool) if mem is None else mem
    ELIG = HAS & (np.nan_to_num(TV) >= P["liq_min_value"]) & (np.nan_to_num(PX) >= P["min_price"]) & MEM
    EVOK = ELIG & ~np.isin(np.array(syms), list(no_event))[None, :]
    NXT = np.full((T, S), T, dtype=np.int64)  # first tradable session strictly after i (T = none)
    for j in range(S):
        ti = np.nonzero(TRAD[:, j])[0]
        k = np.searchsorted(ti, np.arange(T), side="right")
        NXT[:, j] = np.where(k < len(ti), ti[np.minimum(k, len(ti) - 1)], T)
    return {"CL": CL, "VO": VO, "MA": MA, "VMA": VMA, "TV": TV, "HI": HI, "PREV": PREV, "MB": MB, "HAS": HAS,
            "TRAD": TRAD, "CF": CF, "CFZ": CFZ, "MEM": MEM, "ELIG": ELIG, "EVOK": EVOK, "NXT": NXT, "LAST": LAST,
            "T": T, "S": S, "off_cal": off_cal}


def breadth(A, P):
    """Share of usable names (member that session, a bar, >= 50 own bars) closing above their 50-bar mean close."""
    ok = A["HAS"] & ~np.isnan(A["MB"]) & A["MEM"]
    above = ok & (np.nan_to_num(A["CL"]) > np.nan_to_num(A["MB"]))
    n = ok.sum(1)
    return np.where(n >= P["breadth_min_valid"], above.sum(1) / np.maximum(n, 1), np.nan), n


def find_events(A, D, P):
    out = []
    for j in range(A["S"]):
        rows = np.nonzero(A["HAS"][:, j])[0]
        c, hi, pv = A["CL"][rows, j], A["HI"][rows, j], A["PREV"][rows, j]
        thr = (1 - D) * hi
        ok = (c <= thr) & (pv > thr) & A["EVOK"][rows, j]
        last = -10**9
        for r in np.nonzero(ok)[0]:
            if r - last >= P["rearm"]:
                out.append((int(rows[r]), j))
                last = r
    return out


def simulate(cf, has, nx, P0, a, x1, cut, P):
    """Value and money-in paths over offsets 0..K. a = add fill offset or None. Returns val, money, a, exit_k."""
    C, K = P["cost"], len(cf) - 1
    money = np.full(K + 1, P0 * (1 + C))
    if cut:
        val = cf * (1 - C)
        x = nx[0]
        if x <= K:
            val[x:] = cf[x] * (1 - C)
        return val, money, None, (x if x <= K else None)
    exit_k = None
    if x1:
        end_pre = a if a is not None else K + 1
        hit = np.nonzero(has[1:end_pre] & (cf[1:end_pre] < (1 - P["stop"]) * cf[0]))[0]
        if hit.size:
            exit_k, a = nx[hit[0] + 1], None  # stop before the fill cancels the add
        elif a is not None:
            hit = np.nonzero(has[a + 1:] & (cf[a + 1:] < (1 - P["stop"]) * cf[a]))[0]
            if hit.size:
                exit_k = nx[a + 1 + hit[0]]
        if exit_k is not None and exit_k > K:
            exit_k = None
    units = np.ones(K + 1)
    if a is not None:
        units[a:] += P["add_frac"] * P0 / (cf[a] * (1 + C))
        money[a:] += P["add_frac"] * P0
    val = units * cf * (1 - C)
    if exit_k is not None:
        val[exit_k:] = units[exit_k] * cf[exit_k] * (1 - C)
    return val, money, a, exit_k


def run_D(A, cal, br, D, P, cfkey, check):
    T, H, C = A["T"], P["horizons"], P["cost"]
    rows, adds, events = [], [], []
    for t, j in find_events(A, D, P):
        K = min(max(H), T - 1 - t)
        if K < min(H):
            continue
        events.append((t, j))
        sl = slice(t, t + K + 1)
        cf, has = A[cfkey][sl, j], A["HAS"][sl, j]
        nx = A["NXT"][sl, j] - t
        P0 = A["HI"][t, j]
        w = min(P["trigger_window"], K)
        cond = has[1:w + 1] & (A["CL"][t + 1:t + w + 1, j] > A["MA"][t + 1:t + w + 1, j])
        g = int(np.argmax(cond)) + 1 if cond.any() else None
        trig = {}
        if g is not None:
            gi = t + g
            volok = A["VO"][gi, j] >= P["vol_mult"] * A["VMA"][gi, j]
            brok = br[gi] >= P["breadth_min"]  # NaN compares False
            trig = {"ADD_R1": True, "ADD_R2": bool(volok), "ADD_R3": bool(brok), "ADD_R4": bool(volok and brok)}
        meta = (t, j, A["LAST"][j], br[t], (br[t + g] if g is not None else np.nan), g is not None)
        for pol in POLICIES:
            if pol == "ADD_BLIND":
                a0, gdec = nx[0], 0
            elif pol.startswith("ADD_R") and trig.get(pol):
                a0, gdec = nx[g], g
            else:
                a0, gdec = None, None
            if a0 is not None and a0 > K:
                a0 = None
            if a0 is not None:
                assert a0 > gdec, "add fill must be strictly after its trigger"
                if pol in ("ADD_R1", "ADD_R3", "ADD_R4"):
                    adds.append((pol, t, j, t + gdec, t + a0))
            for xv in ("X0", "X1"):
                val, money, a, ex = simulate(cf.copy(), has, nx, P0, a0, xv == "X1", pol == "CUT", P)
                for N in H:
                    if K < N:
                        continue
                    be = np.nonzero(val[1:N + 1] >= money[1:N + 1] - 1e-9)[0]
                    tr = wst = np.nan
                    fill = hz = -1
                    if a is not None and a <= N and pol != "CUT":
                        end = ex if (ex is not None and ex <= N) else N
                        tr = cf[end] * (1 - C) / (cf[a] * (1 + C)) - 1
                        wst = min(0.0, float(np.min(cf[a:end + 1] / cf[a] - 1)))
                        fill, hz = t + a, t + N
                    rows.append((D, pol, xv, N, *meta, tr, wst, fill, hz, len(be) > 0,
                                 (be[0] + 1) if len(be) else np.nan, (val[N] - money[N]) / P0 * 100))
    cols = ["D", "policy", "exit", "N", "t", "j", "last", "br_evt", "br_trig", "has_trig", "tranche", "worst", "fill",
            "hz", "be", "be_days", "pnl"]
    df = pd.DataFrame(rows, columns=cols)
    df["date"] = cal[df["t"].to_numpy()]
    df["month"] = df["date"].dt.to_period("M").astype(str)
    a_lab, b_lab = P["split_labels"]
    df["split"] = np.where(df["date"] >= pd.Timestamp(P["split"]), a_lab, b_lab)
    df["stops_in_hz"] = df["last"] < df["t"] + df["N"]
    chk = lookahead_check(A, adds, events, br, D, P) if check else None
    return df, chk


def lookahead_check(A, adds, events, br, D, P, k=300):
    """Recompute sampled triggers and events from bars truncated at their date (no later bar exists)."""
    rng = np.random.default_rng(3)
    w, b, L = P["ma"], P["breadth_ma"], P["lookback_high"]
    pick = rng.choice(len(adds), size=min(k, len(adds)), replace=False) if adds else []
    n_br = br_exact = 0
    for i in pick:
        pol, t, j, gi, fi = adds[i]
        assert fi > gi > t
        rows = np.nonzero(A["HAS"][:gi + 1, j])[0]
        c, v = A["CL"][rows, j], A["VO"][rows, j]
        assert rows[-1] == gi
        assert c[-1] > c[-w:].mean() and abs(c[-w:].mean() - A["MA"][gi, j]) < 1e-6 * c[-1]
        if pol == "ADD_R4":
            assert v[-1] >= P["vol_mult"] * v[-w:].mean()
        if pol in ("ADD_R3", "ADD_R4"):  # breadth rebuilt from every usable name's closes up to gi only
            up = n = 0
            for jj in np.nonzero(A["MEM"][gi] & A["HAS"][gi])[0]:
                rr = np.nonzero(A["HAS"][:gi + 1, jj])[0]
                if len(rr) >= b:
                    n += 1
                    up += A["CL"][gi, jj] > A["CL"][rr[-b:], jj].mean()
            assert n >= P["breadth_min_valid"] and abs(up - br[gi] * n) <= 1 + 1e-9 and up / n >= P["breadth_min"] - 1 / n
            n_br += 1
            br_exact += abs(up - br[gi] * n) < 1e-9
        for r in rows[(rows > t) & (rows < gi)]:  # R1 trigger = first qualifying session after t
            rr = np.nonzero(A["HAS"][:r + 1, j])[0]
            assert not A["CL"][r, j] > A["CL"][rr[-w:], j].mean()
    pe = rng.choice(len(events), size=min(k, len(events)), replace=False) if events else []
    for i in pe:
        t, j = events[i]
        rows = np.nonzero(A["HAS"][:t + 1, j])[0]
        c = A["CL"][rows, j]
        assert rows[-1] == t and len(c) >= L + 1
        hi = c[-L - 1:-1].max()
        assert abs(hi - A["HI"][t, j]) < 1e-9 * hi and c[-1] <= (1 - D) * hi < c[-2]
    return {"adds_checked": len(pick), "breadth_rebuilt": n_br, "breadth_exact": int(br_exact), "events_checked": len(pe)}


def q(x, p):
    return float(np.percentile(x, p)) if len(x) else None


def r4(x):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), 4)


def stats(g):
    tr = g["tranche"].dropna().to_numpy() * 100
    out = {"events": len(g), "adds": len(tr), "add_share": r4(len(tr) / len(g)) if len(g) else None,
           "tr_mean": r4(tr.mean()) if len(tr) else None, "tr_median": r4(np.median(tr)) if len(tr) else None,
           "tr_pos": r4((tr > 0).mean() * 100) if len(tr) else None, "tr_p5": r4(q(tr, 5)),
           "tr_worst_mean": r4(g["worst"].dropna().mean() * 100) if len(tr) else None,
           "be_prob": r4(g["be"].mean() * 100), "be_days_median": r4(g.loc[g.be, "be_days"].median()),
           "pnl_mean": r4(g["pnl"].mean()), "pnl_median": r4(g["pnl"].median()), "pnl_p5": r4(q(g["pnl"], 5))}
    if "ctrl_b" in g and len(tr):
        out["ctrl_b_mean"] = r4(g["ctrl_b"].dropna().mean() * 100)
        out["excess_b_mean"] = r4((g["tranche"] - g["ctrl_b"]).dropna().mean() * 100)
    return out


def control_b(A, df, P, cfkey):
    """Same fill close, same horizon close, every other liquid tradable (member) name."""
    C, cache, res = P["cost"], {}, np.full(len(df), np.nan)
    for i in np.nonzero(df["fill"].to_numpy() >= 0)[0]:
        f, hz, j = int(df["fill"].iat[i]), int(df["hz"].iat[i]), int(df["j"].iat[i])
        if (f, hz) not in cache:
            ok = A["ELIG"][f] & A["TRAD"][f]
            r = A[cfkey][hz] * (1 - C) / (A["CL"][f] * (1 + C)) - 1
            cache[(f, hz)] = (ok, r, float(np.nansum(r[ok])), int(ok.sum()))
        ok, r, s, n = cache[(f, hz)]
        if ok[j]:
            s, n = s - r[j], n - 1
        res[i] = s / n if n else np.nan
    return res


def control_a(A, cal, ev, N, split, P, cfkey, before=True):
    """10 random liquid days per event, same name, >60 sessions from its events, same split (see docstring)."""
    rng = np.random.default_rng(P["control_seed"])
    T, gap, C = A["T"], P["control_gap"], P["cost"]
    lo = pd.Timestamp(P["split"])
    a_lab, b_lab = P["split_labels"]
    in_split = (cal >= lo) if split == a_lab else (cal < lo) if split == b_lab else np.ones(T, bool)
    rets = []
    for j, n_ev in ev.groupby("j").size().items():
        near = np.zeros(T, bool)
        for t in ev.attrs["all_t"][j]:
            near[max(0, t - gap * before):t + gap + 1] = True
        days = np.nonzero(A["ELIG"][:, j] & ~near & in_split & (np.arange(T) + N <= T - 1))[0]
        if not len(days):
            continue
        d = rng.choice(days, size=n_ev * P["control_per_event"], replace=True)
        x = A["NXT"][d, j]
        ok = x <= d + N
        d, x = d[ok], x[ok]
        rets.append(A[cfkey][d + N, j] * (1 - C) / (A["CL"][x, j] * (1 + C)) - 1)
    r = np.concatenate(rets) * 100 if rets else np.array([])
    if not len(r):
        return {"n": 0, "mean": None, "median": None, "pos": None, "p5": None}
    return {"n": len(r), "mean": r4(r.mean()), "median": r4(np.median(r)), "pos": r4((r > 0).mean() * 100),
            "p5": r4(q(r, 5))}


def boot(df, P, pols=("ADD_BLIND", "ADD_R1", "ADD_R4")):
    """Month-clustered bootstrap of mean tranche returns and differences vs BLIND."""
    rng = np.random.default_rng(P["boot_seed"])
    months = sorted(df["month"].unique())
    if not months:
        return {"event_months": 0}
    mi = {m: i for i, m in enumerate(months)}
    M = len(months)
    sums, cnts = {}, {}
    for p in pols:
        g = df[(df.policy == p) & df.tranche.notna()]
        k = g["month"].map(mi).to_numpy()
        sums[p] = np.bincount(k, weights=g["tranche"].to_numpy() * 100, minlength=M)
        cnts[p] = np.bincount(k, minlength=M)
    draw = rng.integers(0, M, size=(P["boot_n"], M))
    means = {p: sums[p][draw].sum(1) / np.maximum(cnts[p][draw].sum(1), 1) for p in pols}
    out = {"event_months": M}
    for p in pols:
        out[p] = [r4(np.percentile(means[p], 5)), r4(np.percentile(means[p], 95))]
    for p in pols[1:]:
        d = means[p] - means["ADD_BLIND"]
        point = sums[p].sum() / max(cnts[p].sum(), 1) - sums["ADD_BLIND"].sum() / max(cnts["ADD_BLIND"].sum(), 1)
        out[f"{p}-BLIND"] = {"point": r4(point), "ci90": [r4(np.percentile(d, 5)), r4(np.percentile(d, 95))]}
    return out


def analyse(A, cal, br, P, res):
    """Fills res with results, controls, bootstrap, breadth split, survivorship, per-year, lookahead, per bound."""
    splits = ["all", *P["split_labels"]]
    for k in ("results", "control_a", "control_a_causal", "bootstrap", "breadth_split", "survivorship", "per_year"):
        res.setdefault(k, {})
    res.setdefault("lookahead", {})
    for bound in P["bounds"]:
        cfkey = "CF" if bound == "last" else "CFZ"
        frames_all = []
        for D in P["D"]:
            df, chk = run_D(A, cal, br, D, P, cfkey, check=(bound == P["bounds"][0]))
            if chk is not None:
                res["lookahead"][str(D)] = chk
            x0 = (df.exit == "X0") & (df.fill >= 0)
            df["ctrl_b"] = np.nan
            df.loc[x0, "ctrl_b"] = control_b(A, df[x0], P, cfkey)
            frames_all.append(df)
            evt = df[(df.policy == "HOLD") & (df.exit == "X0")].drop_duplicates(["t", "j"])
            if bound == P["bounds"][0]:
                res["panel"][f"events_D{D}"] = {
                    "all": len(evt), "by_split": {k: len(g) for k, g in evt.groupby("split")},
                    "breadth_nan_at_event": int(evt.br_evt.isna().sum()),
                    "r1_triggers_breadth_nan_by_split": {
                        k: f"{int((g.has_trig & g.br_trig.isna()).sum())} of {int(g.has_trig.sum())}"
                        for k, g in evt.groupby("split")}}
            all_t = {j: sorted(set(g)) for j, g in evt.groupby("j")["t"]}
            for split in splits:
                s = df if split == "all" else df[df.split == split]
                for (pol, xv, N), g in s.groupby(["policy", "exit", "N"]):
                    res["results"].setdefault(bound, {}).setdefault(str(D), {}).setdefault(split, {}) \
                        .setdefault(str(N), {}).setdefault(xv, {})[pol] = stats(g)
                for N in P["horizons"]:
                    ev = s[(s.policy == "HOLD") & (s.exit == "X0") & (s.N == N)]
                    ev.attrs["all_t"] = all_t
                    for key, bf in (("control_a", True), ("control_a_causal", False)):
                        res[key].setdefault(bound, {}).setdefault(str(D), {}).setdefault(split, {})[str(N)] = \
                            control_a(A, cal, ev, N, split, P, cfkey, before=bf)
                    for xv in ("X0", "X1"):
                        b = boot(s[(s.N == N) & (s.exit == xv)], P)
                        b["distinct_names"] = int(s[(s.N == N) & (s.policy == "HOLD") & (s.exit == xv)].j.nunique())
                        res["bootstrap"].setdefault(bound, {}).setdefault(str(D), {}).setdefault(split, {}) \
                            .setdefault(str(N), {})[xv] = b
            s = df[df.exit == "X0"]
            s = s.assign(bb=pd.cut(s.br_evt, [-1, 0.20, 0.40, 2], right=False, labels=["<0.20", "0.20-0.40", ">=0.40"]))
            for (N, bb, pol), g in s.groupby(["N", "bb", "policy"], observed=True):
                if pol in ("HOLD", "ADD_BLIND", "ADD_R1", "ADD_R4"):
                    res["breadth_split"].setdefault(bound, {}).setdefault(str(D), {}).setdefault(str(N), {}) \
                        .setdefault(str(bb), {})[pol] = stats(g)
            for N in P["horizons"]:
                g = df[(df.N == N) & (df.exit == "X0")]
                res["survivorship"].setdefault(bound, {}).setdefault(str(D), {})[str(N)] = {
                    "events_data_stops_in_horizon": int(g[g.policy == "HOLD"].stops_in_hz.sum()),
                    "HOLD_pnl_mean_stops": r4(g[(g.policy == "HOLD") & g.stops_in_hz].pnl.mean()),
                    "BLIND_tranche_mean_stops": r4(g[(g.policy == "ADD_BLIND") & g.stops_in_hz].tranche.mean() * 100),
                    "events_with_20_session_no_trade_gap": int(sum(
                        np.max(np.diff(np.r_[-1, np.nonzero(A["TRAD"][t + 1:t + N + 1, j])[0], N])) > 20
                        for t, j in g[g.policy == "HOLD"][["t", "j"]].itertuples(index=False)))}
        big = pd.concat(frames_all)
        y = big[(big.D == P["D"][1]) & (big.N == 120) & (big.exit == "X0") & big.policy.isin(["ADD_BLIND", "ADD_R1"])]
        for (yr, pol), g in y.groupby([y.date.dt.year, "policy"]):
            res["per_year"].setdefault(bound, {}).setdefault(str(yr), {})[pol] = {
                "events": len(g), "adds": int(g.tranche.notna().sum()), "tr_mean": r4(g.tranche.mean() * 100),
                "excess_b": r4((g.tranche - g.ctrl_b).mean() * 100)}
    return res


def headline(res, P):
    """Middle D, N = 120, X0 unless named: the numbers the report leads with."""
    D, L = str(P["D"][1]), []
    for bound in P["bounds"]:
        for split in P["split_labels"]:
            r = res["results"][bound][D].get(split, {}).get("120", {})
            if not r:
                L.append(f"[{bound}] D={D} N=120 {split}: no events")
                continue
            x0, x1 = r["X0"], r["X1"]
            ca = res["control_a_causal"][bound][D][split]["120"]
            bo0, bo1 = res["bootstrap"][bound][D][split]["120"]["X0"], res["bootstrap"][bound][D][split]["120"]["X1"]
            L.append(f"[{bound}] D={D} N=120 {split}: events {x0['HOLD']['events']}, event months {bo0.get('event_months')}, "
                     f"names {bo0.get('distinct_names')}")
            L.append("  tranche mean / median / pos% / excess vs same-day market (X0): " + " | ".join(
                f"{p[4:]} {x0[p]['tr_mean']}/{x0[p]['tr_median']}/{x0[p]['tr_pos']}/{x0[p].get('excess_b_mean')} (n={x0[p]['adds']})"
                for p in POLICIES[2:] if p in x0))
            L.append(f"  causal control (a) same names random liquid days: mean {ca['mean']} median {ca['median']} pos {ca['pos']}")
            L.append("  whole position pnl mean % of first stake, break-even% (X0): " + " | ".join(
                f"{p} {x0[p]['pnl_mean']}, {x0[p]['be_prob']}" for p in ("HOLD", "CUT", "ADD_BLIND", "ADD_R1", "ADD_R4")))
            L.append("  with 10% stop (X1) pnl mean: " + " | ".join(
                f"{p} {x1[p]['pnl_mean']}" for p in ("HOLD", "ADD_BLIND", "ADD_R1", "ADD_R2")))
            L.append(f"  boot90 R1-BLIND X0 {json.dumps(bo0.get('ADD_R1-BLIND'))}  X1 {json.dumps(bo1.get('ADD_R1-BLIND'))}")
        bs = res["breadth_split"][bound][D].get("120", {})
        for bb, ps in bs.items():
            L.append(f"  [{bound}] breadth at event {bb} (all years, X0): " + " | ".join(
                f"{p} n={v['events']} {v['tr_mean']}/{v.get('excess_b_mean')} pnl={v['pnl_mean']}" for p, v in ps.items()))
    return L


def report(res, P, title):
    L = [f"{title}  runtime {res['runtime_s']}s", json.dumps(res["panel"], default=str), "", "HEADLINE"] + headline(res, P)
    L += ["", "BAR SANITY (by year)", "year   bars   flat%  zero_vol%  open==close%"]
    for y, r in res["bar_sanity"]["by_year"].items():
        L.append(f"{y} {int(r['bars']):7d} {r['flat_pct']:6.2f} {r['zero_vol_pct']:9.2f} {r['open_eq_close_pct']:8.1f}")
    L.append("flat% on event-eligible days by year: " + json.dumps(res["bar_sanity"]["flat_pct_eligible_days_by_year"]))
    keys = ["events", "adds", "add_share", "tr_mean", "tr_median", "tr_pos", "tr_p5", "tr_worst_mean", "ctrl_b_mean",
            "excess_b_mean", "be_prob", "be_days_median", "pnl_mean", "pnl_median", "pnl_p5"]
    for bound, ds in res["results"].items():
        for D, sp in ds.items():
            for split, ns in sp.items():
                for N, xs in ns.items():
                    ca, cc = res["control_a"][bound][D][split][N], res["control_a_causal"][bound][D][split][N]
                    L += ["", (f"[{bound}] D={D} split={split} N={N}   control(a) as written: n={ca['n']} mean={ca['mean']} "
                               f"median={ca['median']} pos%={ca['pos']} p5={ca['p5']}"),
                          (f"   control(a) causal (only the 60 sessions AFTER events excluded): n={cc['n']} "
                           f"mean={cc['mean']} median={cc['median']} pos%={cc['pos']} p5={cc['p5']}"),
                          "exit policy     " + " ".join(f"{k[:9]:>9}" for k in keys)]
                    for xv, ps in xs.items():
                        for p in POLICIES:
                            r = ps.get(p, {})
                            L.append(f"{xv}   {p:10}" + " ".join(f"{'' if r.get(k) is None else round(r[k], 2):>9}" for k in keys))
                        L.append(f"      boot90 {xv}: " + json.dumps(res["bootstrap"][bound][D][split][N][xv]))
    for bound, py in res["per_year"].items():
        L += ["", f"[{bound}] PER YEAR D={P['D'][1]} N=120 X0 (events, adds, tranche mean %, excess vs control b)"]
        for y, r in py.items():
            L.append(f"{y} " + "  ".join(f"{p}: {v['events']} {v['adds']} {v['tr_mean']} {v['excess_b']}" for p, v in r.items()))
    L += ["", "BREADTH AT EVENT (X0): tranche mean / median / pos% / excess_b ; HOLD pnl mean / be%"]
    for bound, ds in res["breadth_split"].items():
        for D, ns in ds.items():
            for N, bs in ns.items():
                for bb, ps in bs.items():
                    L.append(f"[{bound}] D={D} N={N} {bb:9} " + " | ".join(
                        f"{p} n={v['events']} a={v['adds']} {v['tr_mean']}/{v['tr_median']}/{v['tr_pos']}/{v.get('excess_b_mean')}"
                        f" pnl={v['pnl_mean']} be={v['be_prob']}" for p, v in ps.items()))
    L += ["", "SURVIVORSHIP " + json.dumps(res["survivorship"]), "", "LOOKAHEAD " + json.dumps(res["lookahead"])]
    return "\n".join(L) + "\n"


def bar_sanity(allb, A, cal, syms, frames):
    d = allb.reset_index()
    d["year"] = d["date"].dt.year
    flat = (d.open == d.high) & (d.high == d.low) & (d.low == d.close)
    g = pd.DataFrame({"bars": d.groupby("year").size(), "flat": flat.groupby(d.year).sum(),
                      "zero_vol": (d.volume <= 0).groupby(d.year).sum(),
                      "open_eq_close_pct": ((d.open == d.close).groupby(d.year).mean() * 100).round(1)})
    g["flat_pct"] = (g.flat / g.bars * 100).round(2)
    g["zero_vol_pct"] = (g.zero_vol / g.bars * 100).round(2)
    pos = pd.Series(np.arange(A["T"]), index=cal)
    fl = np.zeros_like(A["HAS"])
    for j, s in enumerate(syms):
        f = frames[s][frames[s].index.isin(cal)]
        fl[pos[f.index].to_numpy(), j] = ((f.open == f.high) & (f.high == f.low) & (f.low == f.close)).to_numpy()
    return {"by_year": {int(y): {k: (float(v) if isinstance(v, float) else int(v)) for k, v in r.items()}
                        for y, r in g.iterrows()},
            "flat_pct_eligible_days_by_year": {int(y): r4(fl[cal.year == y][A["ELIG"][cal.year == y]].mean() * 100)
                                               for y in sorted(set(cal.year)) if A["ELIG"][cal.year == y].any()}}


# ── US data ──────────────────────────────────────────────────
def cache_path(sym, start, end):
    from edgewise.data.market import CACHE
    key = hashlib.md5(f"{sym}|1d|{start}|{end}".encode()).hexdigest()[:12]
    return CACHE / f"{sym.replace(':', '-')}_1d_{key}.csv"


def _day(df):
    assert (df.index.hour == 0).all(), "daily bars expected at 00:00 UTC"
    df.index = df.index.tz_convert("UTC").tz_localize(None).normalize()
    return df[~df.index.duplicated(keep="last")]


def splits_of(ticker):
    import yfinance as yf
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        s = yf.Ticker(ticker.replace(".", "-")).splits
    if s is None or s.empty:
        return []
    return [(str(pd.Timestamp(i).tz_convert("America/New_York").date()), float(r)) for i, r in s.items() if r > 0]


def load_us(P):
    from edgewise.data import heatmap
    from edgewise.data.market import DataError, SourceDown, load_ohlcv
    syms = [f"NASDAQ:{r['symbol'].strip().upper()}" for r in heatmap.load_universe(P["universe"])[0] if r.get("symbol")]
    frames, info = {}, {"universe_rows": len(syms), "fetched_old_window": 0, "fetched_cached_window": 0,
                        "no_old_window": [], "seam_ratio_max_dev": 0.0, "seam_split_fixes": [], "no_overlap": []}
    t0 = time.time()
    for s in syms:
        info["fetched_cached_window"] += not cache_path(s, P["cached_start"], P["end"]).exists()
        info["fetched_old_window"] += not cache_path(s, P["start"], P["seam_end"]).exists()
        new = _day(load_ohlcv(s, "1d", P["cached_start"], P["end"]))
        try:
            old = _day(load_ohlcv(s, "1d", P["start"], P["seam_end"]))
        except SourceDown:
            raise
        except DataError:  # listed after the window: nothing older to add
            old = None
            info["no_old_window"].append(s)
        if old is not None and len(old):
            ov = old.index.intersection(new.index)
            if len(ov):
                ratio = float(np.median(new.loc[ov, "close"] / old.loc[ov, "close"]))
                info["seam_ratio_max_dev"] = max(info["seam_ratio_max_dev"], abs(ratio - 1))
                old = old.copy()
                old[["open", "high", "low", "close"]] *= ratio
                if abs(ratio - 1) > 0.2:  # a split between the two downloads
                    old["volume"] /= ratio
                    info["seam_split_fixes"].append([s, round(ratio, 4)])
            elif old.index[-1] >= new.index[0]:
                info["no_overlap"].append(s)
            new = pd.concat([old[old.index < new.index[0]], new])
        frames[s] = new
    info["download_seconds"] = round(time.time() - t0, 1)
    t1 = time.time()
    with ThreadPoolExecutor(4) as ex:  # batch.py keeps Yahoo at 4 requests at once
        spl = dict(zip(syms, ex.map(lambda s: splits_of(s.split(":")[1]), syms)))
    info["splits_seconds"] = round(time.time() - t1, 1)
    info["splits_requests"] = len(syms)
    for s, df in frames.items():
        fac = pd.Series(1.0, index=df.index)
        for d, r in spl[s]:
            fac[df.index < pd.Timestamp(d)] *= r  # adjusted price x later splits = price as traded (dividends not undone)
        df["px"] = df["close"] * fac
        df["liq"] = df["close"] * df["volume"].clip(lower=0)
    info["splits"] = {s: v for s, v in spl.items() if v}
    return syms, frames, info


def main():
    for f in ("us_avgdown_study.json", "us_avgdown_study.txt"):
        if (OUT / f).exists():
            sys.exit(f"{OUT / f} exists: refusing to overwrite (move it away first)")
    t0 = time.time()
    P = PARAMS
    syms, frames, info = load_us(P)
    allb = pd.concat({s: f for s, f in frames.items()}, names=["sym", "date"])
    cnt = allb.groupby(level="date").size()
    cal = cnt.index[cnt >= P["calendar_min_stocks"]].sort_values()
    A = arrays(syms, frames, cal, P)
    br, nbr = breadth(A, P)
    res = {"params": P, "panel": {**info, "symbols": len(syms), "sessions": A["T"], "first": str(cal[0].date()),
                                  "last": str(cal[-1].date()), "bars_off_calendar": A["off_cal"],
                                  "first_bar_by_symbol_after_2009": {s: str(frames[s].index[0].date()) for s in syms
                                                                     if frames[s].index[0] > cal[0] + pd.Timedelta(days=10)},
                                  "symbols_last_bar_before_panel_end": {s: str(frames[s].index[-1].date()) for s in syms
                                                                        if frames[s].index[-1] < cal[-1]},
                                  "breadth_nan_sessions": int(np.isnan(br).sum()),
                                  "breadth_names_median": int(np.median(nbr))},
           "bar_sanity": bar_sanity(allb, A, cal, syms, frames)}
    analyse(A, cal, br, P, res)
    res["runtime_s"] = round(time.time() - t0, 1)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "us_avgdown_study.json").write_text(json.dumps(res, indent=1, default=str))
    (OUT / "us_avgdown_study.txt").write_text(report(res, P, "US (Nasdaq-100 today) averaging-down study"))
    print(f"done in {res['runtime_s']}s -> {OUT / 'us_avgdown_study.txt'}")


if __name__ == "__main__":
    main()
