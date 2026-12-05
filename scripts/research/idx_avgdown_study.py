"""IDX averaging-down study (2026-12-04): for a long already in drawdown, HOLD vs CUT vs ADD blind vs ADD on confirmation.

Claim under test (five research PDFs): never add because the price is low; add only after (1) the stock reclaims a level
on a daily close, (2) the index holds / breadth is healthy, (3) volume >= 1.2x its 20-day average. The market does not
know the holder's cost basis, so the value of an add is the forward return of the added tranche from its own fill; the
cost basis only matters for the break-even numbers.

Data: scripts/research/idx_round6_harness.py `bars()` (cached Yahoo daily bars 2009-01-01..2026-11-28, auto-adjusted for
splits and dividends, filler rows dropped) over `universe()` (today's Yahoo list minus pump-reviewed stocks). Symbols
without a cached file are skipped, never downloaded. Breadth = data/cache/breadth_idx.csv `above50` (share of stocks
above their 50-session average, read for its own session as breadth.for_bars does for daily bars). Closes only: Yahoo's
IDX open is a copy of the close on most 2010-2014 bars, so a decision on the close of day t fills at the close of the
next session with volume > 0 (a zero-volume day is not tradable). Sessions = the market calendar (dates on which at least
20 stocks have a bar); per-stock averages and the 60-session high use the stock's own bars.

Rules (fixed in PARAMS before any result was seen; one pass, no tuning):
- Event: close_t <= (1-D) x max(close over the stock's prior 60 sessions) and the previous session's close was above that
  same threshold; liquid at t (20-session mean of close x volume >= Rp 5bn) and close_t >= Rp 50. The stock re-arms 60 of
  its own sessions after an accepted event. D in {0.20, 0.30, 0.40}. P0 = that 60-session high; the holder owns 1 unit
  bought at P0 (paid P0 x 1.003).
- Policies (add = cash 0.5 x P0, one shot): HOLD; CUT (sell at the next tradable close after t); ADD_BLIND (add at the
  next tradable close after t); ADD_R1 (trigger = first session 1..40 after t with close > own 20-session mean close,
  add at the next tradable close after the trigger; none = HOLD); ADD_R2 = R1 and trigger-day volume >= 1.2 x its
  20-session mean volume; ADD_R3 = R1 and breadth above50 >= 0.40 on the trigger day (NaN = false); ADD_R4 = R1+R2+R3.
  R2-R4 test the conditions on the R1 trigger day only (as written in the design), not the first day meeting them all.
- Exits: X0 hold all to the horizon. X1: before an add (or with none) a close more than 10% below the event-day close,
  after an add a close more than 10% below the add's fill, sells the whole position at the next tradable close; a stop
  signal before the add's fill cancels the add.
- Horizons N = 60, 120, 250 market sessions after t; an event is used for N only if t+N is inside the panel. A stock
  whose data stops inside the horizon is valued at its last close (forward-filled), never dropped.
- Costs 0.3% on every buy and sell (0.6% round trip). Position value = units x close x 0.997 (+ cash from sales).
- Controls: (a) the same stocks on random liquid days (10 per event, seed 7) more than 60 sessions from any of that
  stock's events (this D), in the same split, bought at the next tradable close, held N sessions. Dropping the 60
  sessions BEFORE an event uses future information (it removes days that precede a crash), so a causal variant that
  drops only the 60 sessions after each event is reported beside it ("control_a_causal"); (b) for each add, the
  mean return of every other liquid stock bought at the same fill close and sold at the same horizon close.
- Bootstrap: 1,000 resamples of event months (seed 11), 90% interval.
- Splits by event date: 2018-01-01..2026-11-27 ("2018+") and 2009-01-01..2017-12-31 ("2009-17").

Run (repo root):  PYTHONPATH=src .venv/bin/python scripts/research/idx_avgdown_study.py
Writes data/results/avgdown_study.json and data/results/avgdown_study.txt (refuses to overwrite either).
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import idx_round6_harness as h

from edgewise.data import breadth
from edgewise.data.market import CACHE

PARAMS = {
    "D": [0.20, 0.30, 0.40], "lookback_high": 60, "rearm": 60, "horizons": [60, 120, 250],
    "add_frac": 0.5, "trigger_window": 40, "ma": 20, "vol_mult": 1.2, "breadth_min": 0.40,
    "liq_min_value": 5e9, "liq_window": 20, "min_price": 50, "cost": 0.003, "stop": 0.10,
    "control_per_event": 10, "control_gap": 60, "control_seed": 7, "boot_n": 1000, "boot_seed": 11,
    "split": "2018-01-01", "calendar_min_stocks": 20,
}
POLICIES = ["HOLD", "CUT", "ADD_BLIND", "ADD_R1", "ADD_R2", "ADD_R3", "ADD_R4"]
C = PARAMS["cost"]
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "results"


def cache_path(sym: str) -> Path:
    key = hashlib.md5(f"{sym}|1d|{h.START}|{h.END}".encode()).hexdigest()[:12]
    return CACHE / f"{sym.replace(':', '-')}_1d_{key}.csv"


# ── panel ────────────────────────────────────────────────────
def load_panel():
    syms, frames, missing, raw_rows = [], {}, [], 0
    for s in h.universe():
        p = cache_path(s)
        if not p.exists():  # never download: a missing cache is reported
            missing.append(s)
            continue
        raw_rows += p.read_text().count("\n") - 1
        df = h.bars(s)
        df.index = df.index.tz_convert("Asia/Jakarta").normalize().tz_localize(None)
        df = df[~df.index.duplicated(keep="last")]
        frames[s] = df
        syms.append(s)
    allb = pd.concat({s: f for s, f in frames.items()}, names=["sym", "date"])
    cnt = allb.groupby(level="date").size()
    cal = cnt.index[cnt >= PARAMS["calendar_min_stocks"]].sort_values()
    return syms, frames, missing, raw_rows, allb, cal


def bar_sanity(allb: pd.DataFrame, raw_rows: int) -> dict:
    d = allb.reset_index()
    d["year"] = d["date"].dt.year
    flat = (d.open == d.high) & (d.high == d.low) & (d.low == d.close)
    g = pd.DataFrame({"bars": d.groupby("year").size(), "flat": flat.groupby(d.year).sum(),
                      "zero_vol": (d.volume <= 0).groupby(d.year).sum(),
                      "open_eq_close_pct": ((d.open == d.close).groupby(d.year).mean() * 100).round(1)})
    g["flat_pct"] = (g.flat / g.bars * 100).round(2)
    g["zero_vol_pct"] = (g.zero_vol / g.bars * 100).round(2)
    return {"by_year": {int(y): {k: (float(v) if isinstance(v, float) else int(v)) for k, v in r.items()}
                        for y, r in g.iterrows()},
            "raw_rows_in_cache": raw_rows, "rows_after_filler_drop": len(d),
            "filler_rows_dropped": raw_rows - len(d)}


def arrays(syms, frames, cal):
    T, S = len(cal), len(syms)
    CL = np.full((T, S), np.nan); VO = np.full((T, S), np.nan)
    MA = np.full((T, S), np.nan); VMA = np.full((T, S), np.nan); TV = np.full((T, S), np.nan)
    HI = np.full((T, S), np.nan); PREV = np.full((T, S), np.nan)
    pos_of = pd.Series(np.arange(T), index=cal)
    off_cal = 0
    for j, s in enumerate(syms):
        df = frames[s]
        keep = df.index.isin(cal)
        off_cal += int((~keep).sum())
        df = df[keep]
        c, v = df["close"], df["volume"].clip(lower=0)
        idx = pos_of[df.index].to_numpy()
        w = PARAMS["ma"]
        CL[idx, j] = c; VO[idx, j] = v
        MA[idx, j] = c.rolling(w, min_periods=w).mean()
        VMA[idx, j] = v.rolling(w, min_periods=w).mean()
        TV[idx, j] = (c * v).rolling(PARAMS["liq_window"], min_periods=PARAMS["liq_window"]).mean()
        L = PARAMS["lookback_high"]
        HI[idx, j] = c.shift(1).rolling(L, min_periods=L).max()  # prior 60 own sessions, today excluded
        PREV[idx, j] = c.shift(1)  # previous own session's close
    HAS = ~np.isnan(CL)
    TRAD = HAS & (np.nan_to_num(VO) > 0)
    CF = pd.DataFrame(CL).ffill().to_numpy()
    ELIG = HAS & (TV >= PARAMS["liq_min_value"]) & (CL >= PARAMS["min_price"])
    NXT = np.full((T, S), T, dtype=np.int64)  # first tradable session strictly after i (T = none)
    for j in range(S):
        ti = np.nonzero(TRAD[:, j])[0]
        k = np.searchsorted(ti, np.arange(T), side="right")
        NXT[:, j] = np.where(k < len(ti), ti[np.minimum(k, len(ti) - 1)], T)
    LAST = np.array([np.nonzero(HAS[:, j])[0].max() for j in range(S)])
    return {"CL": CL, "VO": VO, "MA": MA, "VMA": VMA, "TV": TV, "HI": HI, "PREV": PREV, "HAS": HAS, "TRAD": TRAD,
            "CF": CF, "ELIG": ELIG, "NXT": NXT, "LAST": LAST, "T": T, "S": S, "off_cal": off_cal}


def find_events(A, D):
    """(t, j) pairs. Crossing on the stock's own bars, liquid and >= Rp 50 at t, re-arm after 60 own sessions."""
    out = []
    for j in range(A["S"]):
        rows = np.nonzero(A["HAS"][:, j])[0]
        c, hi, pv = A["CL"][rows, j], A["HI"][rows, j], A["PREV"][rows, j]
        thr = (1 - D) * hi
        ok = (c <= thr) & (pv > thr) & A["ELIG"][rows, j]
        last = -10**9
        for r in np.nonzero(ok)[0]:
            if r - last >= PARAMS["rearm"]:
                out.append((int(rows[r]), j))
                last = r
    return out


# ── one path ─────────────────────────────────────────────────
def simulate(cf, has, nx, P0, a, x1, cut):
    """Value and money-in paths over offsets 0..K. a = add fill offset or None. Returns val, money, a, exit_k."""
    K = len(cf) - 1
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
        hit = np.nonzero(has[1:end_pre] & (cf[1:end_pre] < (1 - PARAMS["stop"]) * cf[0]))[0]
        if hit.size:
            exit_k, a = nx[hit[0] + 1], None  # stop before the fill cancels the add
        elif a is not None:
            hit = np.nonzero(has[a + 1:] & (cf[a + 1:] < (1 - PARAMS["stop"]) * cf[a]))[0]
            if hit.size:
                exit_k = nx[a + 1 + hit[0]]
        if exit_k is not None and exit_k > K:
            exit_k = None
    units = np.ones(K + 1)
    if a is not None:
        units[a:] += PARAMS["add_frac"] * P0 / (cf[a] * (1 + C))
        money[a:] += PARAMS["add_frac"] * P0
    val = units * cf * (1 - C)
    if exit_k is not None:
        val[exit_k:] = units[exit_k] * cf[exit_k] * (1 - C)
    return val, money, a, exit_k


def run_D(A, cal, br50, D, check):
    T, H = A["T"], PARAMS["horizons"]
    rows = []  # one per event x policy x exit x horizon
    adds_for_check = []
    for t, j in find_events(A, D):
        K = min(max(H), T - 1 - t)
        if K < min(H):
            continue
        sl = slice(t, t + K + 1)
        cf, has = A["CF"][sl, j], A["HAS"][sl, j]
        nx = A["NXT"][sl, j] - t
        P0 = A["HI"][t, j]
        # R trigger: first session 1..40 with a bar and close > own 20-session mean
        w = min(PARAMS["trigger_window"], K)
        cond = has[1:w + 1] & (A["CL"][t + 1:t + w + 1, j] > A["MA"][t + 1:t + w + 1, j])
        g = int(np.argmax(cond)) + 1 if cond.any() else None
        trig = {}
        if g is not None:
            gi = t + g
            volok = A["VO"][gi, j] >= PARAMS["vol_mult"] * A["VMA"][gi, j]
            brok = br50[gi] >= PARAMS["breadth_min"]  # NaN compares False
            trig = {"ADD_R1": True, "ADD_R2": bool(volok), "ADD_R3": bool(brok), "ADD_R4": bool(volok and brok)}
        meta = (t, j, A["LAST"][j], br50[t], (br50[t + g] if g is not None else np.nan), g is not None)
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
                if pol in ("ADD_R1", "ADD_R4"):
                    adds_for_check.append((pol, t, j, t + gdec, t + a0))
            for xv in ("X0", "X1"):
                val, money, a, ex = simulate(cf.copy(), has, nx, P0, a0, xv == "X1", pol == "CUT")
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
                                 (be[0] + 1) if len(be) else np.nan,
                                 (val[N] - money[N]) / P0 * 100))
    cols = ["D", "policy", "exit", "N", "t", "j", "last", "br_evt", "br_trig", "has_trig", "tranche", "worst", "fill", "hz", "be",
            "be_days", "pnl"]
    df = pd.DataFrame(rows, columns=cols)
    df["date"] = cal[df["t"].to_numpy()]
    df["month"] = df["date"].dt.to_period("M").astype(str)
    df["split"] = np.where(df["date"] >= pd.Timestamp(PARAMS["split"]), "2018+", "2009-17")
    df["stops_in_hz"] = df["last"] < df["t"] + df["N"]
    if check:
        lookahead_check(A, adds_for_check, cal, br50)
    return df


# ── lookahead self-check ─────────────────────────────────────
def lookahead_check(A, adds, cal, br50, k=300):
    """Recompute each sampled trigger from the stock's bars truncated at the trigger date (no later bar exists)."""
    rng = np.random.default_rng(3)
    pick = rng.choice(len(adds), size=min(k, len(adds)), replace=False)
    w = PARAMS["ma"]
    for i in pick:
        pol, t, j, gi, fi = adds[i]
        assert fi > gi > t
        rows = np.nonzero(A["HAS"][:gi + 1, j])[0]  # bars up to and including the trigger session only
        c, v = A["CL"][rows, j], A["VO"][rows, j]
        assert rows[-1] == gi
        assert c[-1] > c[-w:].mean() and abs(c[-w:].mean() - A["MA"][gi, j]) < 1e-6 * c[-1]
        if pol == "ADD_R4":
            assert v[-1] >= PARAMS["vol_mult"] * v[-w:].mean() and br50[gi] >= PARAMS["breadth_min"]
        # the R1 trigger is the first qualifying session after t: no earlier session in (t, gi) qualified
        for r in rows[(rows > t) & (rows < gi)]:
            rr = np.nonzero(A["HAS"][:r + 1, j])[0]
            assert not A["CL"][r, j] > A["CL"][rr[-w:], j].mean()
    return len(pick)


# ── stats ────────────────────────────────────────────────────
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


def control_b(A, df):
    """Same fill close, same horizon close, every other liquid tradable stock."""
    cache, res = {}, np.full(len(df), np.nan)
    m = df["fill"].to_numpy() >= 0
    for i in np.nonzero(m)[0]:
        f, hz, j = int(df["fill"].iat[i]), int(df["hz"].iat[i]), int(df["j"].iat[i])
        if (f, hz) not in cache:
            ok = A["ELIG"][f] & A["TRAD"][f]
            r = A["CF"][hz] * (1 - C) / (A["CL"][f] * (1 + C)) - 1
            cache[(f, hz)] = (ok, r, float(np.nansum(r[ok])), int(ok.sum()))
        ok, r, s, n = cache[(f, hz)]
        if ok[j]:
            s, n = s - r[j], n - 1
        res[i] = s / n if n else np.nan
    return res


def control_a(A, cal, ev, D, N, split, before=True):
    """10 random liquid days per event, same stock, >60 sessions from any of its events, same split.
    before=True is the design as written; it drops the 60 sessions BEFORE each event, i.e. it keeps only days not
    followed by a crash (future information), which flatters the control. before=False drops only the 60 sessions
    after each event (known at the time): the causal variant, reported beside it."""
    rng = np.random.default_rng(PARAMS["control_seed"])
    T, gap = A["T"], PARAMS["control_gap"]
    lo = pd.Timestamp(PARAMS["split"])
    in_split = (cal >= lo) if split == "2018+" else (cal < lo) if split == "2009-17" else np.ones(T, bool)
    rets = []
    for j, n_ev in ev.groupby("j").size().items():
        allev = ev.attrs["all_t"][j]
        near = np.zeros(T, bool)
        for t in allev:
            near[max(0, t - gap * before):t + gap + 1] = True
        days = np.nonzero(A["ELIG"][:, j] & ~near & in_split & (np.arange(T) + N <= T - 1))[0]
        if not len(days):
            continue
        d = rng.choice(days, size=n_ev * PARAMS["control_per_event"], replace=True)
        x = A["NXT"][d, j]
        ok = x <= d + N
        d, x = d[ok], x[ok]
        rets.append(A["CF"][d + N, j] * (1 - C) / (A["CL"][x, j] * (1 + C)) - 1)
    r = np.concatenate(rets) * 100 if rets else np.array([])
    return {"n": len(r), "mean": r4(r.mean()), "median": r4(np.median(r)), "pos": r4((r > 0).mean() * 100),
            "p5": r4(q(r, 5))}


def boot(df, pols=("ADD_BLIND", "ADD_R1", "ADD_R4")):
    """Month-clustered bootstrap of mean tranche returns and differences vs BLIND."""
    rng = np.random.default_rng(PARAMS["boot_seed"])
    months = sorted(df["month"].unique())
    mi = {m: i for i, m in enumerate(months)}
    M = len(months)
    sums, cnts = {}, {}
    for p in pols:
        g = df[(df.policy == p) & df.tranche.notna()]
        k = g["month"].map(mi).to_numpy()
        sums[p] = np.bincount(k, weights=g["tranche"].to_numpy() * 100, minlength=M)
        cnts[p] = np.bincount(k, minlength=M)
    draw = rng.integers(0, M, size=(PARAMS["boot_n"], M))
    means = {p: sums[p][draw].sum(1) / np.maximum(cnts[p][draw].sum(1), 1) for p in pols}
    out = {"event_months": M}
    for p in pols:
        out[p] = [r4(np.percentile(means[p], 5)), r4(np.percentile(means[p], 95))]
    for p in pols[1:]:
        d = means[p] - means["ADD_BLIND"]
        point = sums[p].sum() / max(cnts[p].sum(), 1) - sums["ADD_BLIND"].sum() / max(cnts["ADD_BLIND"].sum(), 1)
        out[f"{p}-BLIND"] = {"point": r4(point), "ci90": [r4(np.percentile(d, 5)), r4(np.percentile(d, 95))]}
    return out


# ── main ─────────────────────────────────────────────────────
def main():
    for f in ("avgdown_study.json", "avgdown_study.txt"):
        if (OUT / f).exists():
            sys.exit(f"{OUT / f} exists: refusing to overwrite (move it away first)")
    t0 = time.time()
    syms, frames, missing, raw_rows, allb, cal = load_panel()
    sanity = bar_sanity(allb, raw_rows)
    A = arrays(syms, frames, cal)
    bt = breadth.table("idx")
    br50 = bt["above50"].reindex(cal).to_numpy()
    stale = int((A["LAST"] < A["T"] - 250).sum())
    # flat bars among liquid (event-eligible) stock-days, the bars this study can act on
    pos = pd.Series(np.arange(A["T"]), index=cal)
    flat = np.zeros_like(A["HAS"])
    for j, sym in enumerate(syms):
        f = frames[sym][frames[sym].index.isin(cal)]
        flat[pos[f.index].to_numpy(), j] = ((f.open == f.high) & (f.high == f.low) & (f.low == f.close)).to_numpy()
    sanity["flat_pct_liquid_days_by_year"] = {int(y): round(float(flat[cal.year == y][A["ELIG"][cal.year == y]].mean()) * 100, 2)
                                              for y in sorted(set(cal.year))}
    res = {"params": PARAMS, "panel": {"symbols": len(syms), "missing_cache": missing, "sessions": A["T"],
           "first": str(cal[0].date()), "last": str(cal[-1].date()), "bars_off_calendar": A["off_cal"],
           "symbols_no_bar_last_250_sessions": stale, "breadth_nan_sessions": int(np.isnan(br50).sum())},
           "bar_sanity": sanity, "results": {}, "control_a": {}, "control_a_causal": {}, "bootstrap": {}, "per_year": {},
           "breadth_split": {}, "survivorship": {}, "lookahead": {}}
    frames_all = []
    for D in PARAMS["D"]:
        df = run_D(A, cal, br50, D, check=True)
        res["lookahead"][str(D)] = "fill > trigger asserted on every add; 300 sampled R1/R4 triggers recomputed from bars truncated at the trigger date"
        x0 = (df.exit == "X0") & (df.fill >= 0)
        df["ctrl_b"] = np.nan
        df.loc[x0, "ctrl_b"] = control_b(A, df[x0])
        frames_all.append(df)
        evt = df[(df.policy == "HOLD") & (df.exit == "X0")]
        res["panel"][f"events_D{D}"] = {"all": int(evt.drop_duplicates(["t", "j"]).shape[0]),
                                        "breadth_nan_at_event": int(evt.drop_duplicates(["t", "j"]).br_evt.isna().sum()),
                                        # table gaps read as false: these R1 triggers cannot pass R3/R4
                                        "r1_triggers_breadth_nan_by_split": {
                                            k: f"{int((g.has_trig & g.br_trig.isna()).sum())} of {int(g.has_trig.sum())}"
                                            for k, g in evt.drop_duplicates(["t", "j"]).groupby("split")}}
        all_t = {j: sorted(set(g)) for j, g in evt.groupby("j")["t"]}
        for split in ("all", "2018+", "2009-17"):
            s = df if split == "all" else df[df.split == split]
            for (pol, xv, N), g in s.groupby(["policy", "exit", "N"]):
                res["results"].setdefault(str(D), {}).setdefault(split, {}).setdefault(str(N), {}) \
                    .setdefault(xv, {})[pol] = stats(g)
            for N in PARAMS["horizons"]:
                ev = s[(s.policy == "HOLD") & (s.exit == "X0") & (s.N == N)]
                ev.attrs["all_t"] = all_t
                res["control_a"].setdefault(str(D), {}).setdefault(split, {})[str(N)] = control_a(A, cal, ev, D, N, split)
                res["control_a_causal"].setdefault(str(D), {}).setdefault(split, {})[str(N)] = \
                    control_a(A, cal, ev, D, N, split, before=False)
                for xv in ("X0", "X1"):
                    b = boot(s[(s.N == N) & (s.exit == xv)])
                    e = s[(s.N == N) & (s.policy == "HOLD") & (s.exit == xv)]
                    b["distinct_stocks"] = int(e.j.nunique())
                    res["bootstrap"].setdefault(str(D), {}).setdefault(split, {}).setdefault(str(N), {})[xv] = b
        # breadth at the event: crash / middle / healthy
        s = df[(df.exit == "X0")]
        s = s.assign(bb=pd.cut(s.br_evt, [-1, 0.20, 0.40, 2], right=False, labels=["<0.20", "0.20-0.40", ">=0.40"]))
        for (N, bb, pol), g in s.groupby(["N", "bb", "policy"], observed=True):
            if pol in ("HOLD", "ADD_BLIND", "ADD_R1", "ADD_R4"):
                res["breadth_split"].setdefault(str(D), {}).setdefault(str(N), {}).setdefault(str(bb), {})[pol] = stats(g)
        # survivorship: events whose stock's data stops inside the horizon (valued at last close)
        for N in PARAMS["horizons"]:
            g = df[(df.N == N) & (df.exit == "X0")]
            res["survivorship"].setdefault(str(D), {})[str(N)] = {
                "events_data_stops_in_horizon": int(g[g.policy == "HOLD"].stops_in_hz.sum()),
                "HOLD_pnl_mean_stops": r4(g[(g.policy == "HOLD") & g.stops_in_hz].pnl.mean()),
                "BLIND_tranche_mean_stops": r4(g[(g.policy == "ADD_BLIND") & g.stops_in_hz].tranche.mean() * 100),
                # suspension proxy: a run of >= 20 sessions without a tradable bar inside the horizon (forward-filled)
                "events_with_20_session_no_trade_gap": int(sum(
                    np.max(np.diff(np.r_[-1, np.nonzero(A["TRAD"][t + 1:t + N + 1, j])[0], N])) > 20
                    for t, j in g[g.policy == "HOLD"][["t", "j"]].itertuples(index=False)))}
    big = pd.concat(frames_all)
    y = big[(big.D == 0.30) & (big.N == 120) & (big.exit == "X0") & big.policy.isin(["ADD_BLIND", "ADD_R1"])]
    for (yr, pol), g in y.groupby([y.date.dt.year, "policy"]):
        res["per_year"].setdefault(str(yr), {})[pol] = {"events": len(g), "adds": int(g.tranche.notna().sum()),
                                                         "tr_mean": r4(g.tranche.mean() * 100),
                                                         "excess_b": r4((g.tranche - g.ctrl_b).mean() * 100)}
    res["runtime_s"] = round(time.time() - t0, 1)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "avgdown_study.json").write_text(json.dumps(res, indent=1, default=str))
    (OUT / "avgdown_study.txt").write_text(report(res))
    print(f"done in {res['runtime_s']}s -> {OUT / 'avgdown_study.txt'}")


def report(res):
    L = [f"IDX averaging-down study  runtime {res['runtime_s']}s", json.dumps(res["panel"]), "", "BAR SANITY (by year)",
         f"filler rows dropped by the loader: {res['bar_sanity']['filler_rows_dropped']} of {res['bar_sanity']['raw_rows_in_cache']}",
         "year   bars   flat%  zero_vol%  open==close%"]
    for y, r in res["bar_sanity"]["by_year"].items():
        L.append(f"{y} {int(r['bars']):7d} {r['flat_pct']:6.2f} {r['zero_vol_pct']:9.2f} {r['open_eq_close_pct']:8.1f}")
    L.append("flat% on liquid (event-eligible) stock-days by year: " + json.dumps(res["bar_sanity"]["flat_pct_liquid_days_by_year"]))
    keys = ["events", "adds", "add_share", "tr_mean", "tr_median", "tr_pos", "tr_p5", "tr_worst_mean", "ctrl_b_mean",
            "excess_b_mean", "be_prob", "be_days_median", "pnl_mean", "pnl_median", "pnl_p5"]
    for D, sp in res["results"].items():
        for split, ns in sp.items():
            for N, xs in ns.items():
                ca, cc = res["control_a"][D][split][N], res["control_a_causal"][D][split][N]
                L += ["", (f"D={D} split={split} N={N}   control(a) same stocks random liquid days: n={ca['n']} "
                           f"mean={ca['mean']} median={ca['median']} pos%={ca['pos']} p5={ca['p5']}"),
                      (f"   control(a) causal (only the 60 sessions AFTER events excluded): n={cc['n']} "
                       f"mean={cc['mean']} median={cc['median']} pos%={cc['pos']} p5={cc['p5']}"),
                      "exit policy     " + " ".join(f"{k[:9]:>9}" for k in keys)]
                for xv, ps in xs.items():
                    for p in POLICIES:
                        r = ps.get(p, {})
                        L.append(f"{xv}   {p:10}" + " ".join(f"{'' if r.get(k) is None else round(r[k], 2):>9}" for k in keys))
                    b = res["bootstrap"][D][split][N][xv]
                    L.append(f"      boot90 {xv}: " + json.dumps(b))
    L += ["", "PER YEAR D=0.30 N=120 X0 (events, adds, tranche mean %, excess vs control b)"]
    for y, r in res["per_year"].items():
        L.append(f"{y} " + "  ".join(f"{p}: {v['events']} {v['adds']} {v['tr_mean']} {v['excess_b']}" for p, v in r.items()))
    L += ["", "BREADTH AT EVENT (X0): tranche mean / median / pos% / excess_b ; HOLD pnl mean / be%"]
    for D, ns in res["breadth_split"].items():
        for N, bs in ns.items():
            for bb, ps in bs.items():
                L.append(f"D={D} N={N} {bb:9} " + " | ".join(
                    f"{p} n={v['events']} a={v['adds']} {v['tr_mean']}/{v['tr_median']}/{v['tr_pos']}/{v.get('excess_b_mean')}"
                    f" pnl={v['pnl_mean']} be={v['be_prob']}" for p, v in ps.items()))
    L += ["", "SURVIVORSHIP " + json.dumps(res["survivorship"]), "", "LOOKAHEAD " + json.dumps(res["lookahead"])]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
