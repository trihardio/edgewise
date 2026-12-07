"""Crypto round 11, baskets family: shared code for Part A (replication look on round 10's weekly funding tilt) and
Part B (the dilution book: BTC and old coins against broad and young alt baskets).

Rules: data/results/research/crypto_round11/baskets/predeclared.md (written before any return was computed).

Reuses round 10's harness (scripts/research/crypto_round10/xs_portfolio/xs.py: Data, universe, targets, equal_risk,
metrics, leg, sharpe_w) so the numbers compare. Added here:
  - the full daily panel 2020-01-01..2026-10-31, built with round 9's daily rule (1h bars per UTC day, zero-volume
    hours dropped, round 9's 2022 gap-fill merged) plus a daily `high` (max of the 1h highs), kept in
    data/cache/round11_baskets/ (round 10's holdout.py would have written it into round 10's own folder);
  - simulate(): xs.simulate plus the protocol's liquidation of short legs: a short that trades at +100% of its last
    rebalance fill (1x isolated) is closed at exactly that price (loss = its margin) with exit costs; on that day it
    is charged funding only if the funding is a payment; it stays flat until the next rebalance. liq=False is
    xs.simulate exactly (asserted in test_baskets.py);
  - listing ages, the Part B weights, the vol overlay on the liquidation-aware book, weekly marks for monthly books.
Design guard: load(CUT) reads round 9's design panel (< 2024-07-01, asserted by xs.Data); the extra `high` array is
cut to the same days. Only the holdout scripts pass FULL_END.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
_spec = importlib.util.spec_from_file_location("xs10", ROOT / "scripts/research/crypto_round10/xs_portfolio/xs.py")
xs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(xs)
r9 = xs.r9

CACHE11 = ROOT / "data" / "cache" / "round11_baskets"
CACHE11.mkdir(parents=True, exist_ok=True)
OUT = ROOT / "data" / "results" / "research" / "crypto_round11" / "baskets"
OUT.mkdir(parents=True, exist_ok=True)
xs.OUT = CACHE11            # xs.Data(end=FULL_END) reads CACHE11/panel_full.parquet; signal-funding npz cached here
CUT, FULL_END, FIRST_REB = xs.CUT, xs.FULL_END, xs.FIRST_REB
PANEL = CACHE11 / "panel_full.parquet"
LIQ = 2.0                   # short liquidated at +100% of its last rebalance fill
SPOT = r9.CACHE / "spot_1d"


# ── panel ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def _daily(sym: str, end: pd.Timestamp) -> pd.DataFrame | None:
    """round 9's lib._daily (same gap-fill merge, same cut, same zero-volume drop) plus the daily high."""
    d = pd.read_parquet(r9.CACHE / "perp_1h" / f"{sym}.parquet")
    gf = r9.OUT / "gapfill" / f"{sym}.parquet"
    if gf.exists():
        d = pd.concat([d, pd.read_parquet(gf)])
        d = d[~d.index.duplicated(keep="first")].sort_index()
    d = d[(d.index < end) & (d["quote_volume"] > 0)]
    assert d.empty or d.index.max() < end
    if d.empty:
        return None
    day = d.index.floor("D")
    g = d.groupby(day)
    return pd.DataFrame({"open": g["open"].first(), "close": g["close"].last(), "high": g["high"].max(),
                         "qv": g["quote_volume"].sum(), "hours": g["open"].size(),
                         "h0": pd.Series(d.index.hour, index=d.index).groupby(day).first() == 0})


def build_full() -> None:
    """round 10 holdout.build_full with the high column, written to CACHE11."""
    if PANEL.exists():
        return
    syms = json.loads((r9.CACHE / "perp_coin_symbols.json").read_text())
    end = FULL_END
    with ThreadPoolExecutor(4) as ex:
        dd = dict(zip(syms, ex.map(lambda s: _daily(s, end), syms)))
        ff = dict(zip(syms, ex.map(lambda s: r9._funding_daily(s, end), syms)))
    dd = {s: d for s, d in dd.items() if d is not None}
    keys = ("open", "close", "high", "qv", "hours", "h0")
    p = {k: pd.DataFrame({s: d[k] for s, d in dd.items()}).sort_index() for k in keys}
    idx = pd.date_range(p["close"].index[0], end - pd.Timedelta("1D"), freq="D")
    p = {k: v.reindex(idx) for k, v in p.items()}
    p["fund"] = pd.DataFrame({s: ff[s] for s in dd if ff.get(s) is not None}).reindex(index=idx, columns=list(dd))
    pd.concat(p, axis=1).to_parquet(PANEL)


def load(end: pd.Timestamp = CUT):
    """xs.Data(end) plus D.H (daily highs, same days and coins), D.btc (column of BTCUSDT)."""
    D = xs.Data(end=end)
    hp = pd.read_parquet(PANEL)["high"]
    hp = hp[hp.index < end]
    assert hp.index.max() < end, "holdout guard"
    D.H = hp.reindex(index=D.days, columns=D.syms).to_numpy(float)
    ok = np.isfinite(D.O)
    assert np.isfinite(D.H[ok]).all()
    assert (D.H[ok] >= np.fmax(D.O[ok], D.C[ok]) * (1 - 1e-9)).all()
    D.btc = D.syms.index("BTCUSDT")
    return D


# ── simulator with liquidation ─────────────────────────────────────────────────────────────────────────────────────
def simulate(D, reb: np.ndarray, W: np.ndarray, k: float = 1.0, track: bool = False, liq: bool = True) -> dict:
    """xs.simulate (copied line for line) plus liquidation of short legs at LIQ x their last rebalance fill."""
    O, C, F = D.O, D.C, D.F
    N, M = D.N, D.M
    cost = D.cost * k
    q = np.zeros(M)
    p0 = np.zeros(M)                                            # fill price at the last rebalance
    E = 1.0
    eq = np.full(N, np.nan)
    eopen = np.zeros(len(reb))
    turn = np.zeros(len(reb))
    gross = np.zeros(len(reb))
    rmap = {int(t): i for i, t in enumerate(reb)}
    events = []                                                 # (day, col, notional at fill / equity at fill, loss / equity)
    efill = np.zeros(M)                                         # equity at the fill, per coin
    if track:
        cp, cf, cc = np.zeros(M), np.zeros(M), np.zeros(M)
        wk = np.zeros((len(reb), M))
        wn = np.zeros((len(reb), M))
    i_cur = -1
    for d in range(int(reb[0]), N):
        held = q != 0
        if d > reb[0] and held.any():
            miss = held & ~np.isfinite(O[d])
            if miss.any():
                c_vec = np.abs(q[miss] * C[d - 1, miss]) * cost[miss]
                E -= c_vec.sum()
                if track:
                    cc[miss] += c_vec / (E + c_vec.sum())
                    wk[i_cur, miss] -= c_vec
                q[miss] = 0.0
                held = q != 0
        i = rmap.get(d)
        if i is not None:
            if d > reb[0] and held.any():
                pv = np.zeros(M)
                pv[held] = q[held] * (O[d, held] - C[d - 1, held])
                E0 = E
                E += pv.sum()
                if track:
                    cp += pv / E0
                    wk[i_cur] += pv
            eopen[i] = E
            n = W[i] * E
            assert np.isfinite(O[d, n != 0]).all()
            cur = np.zeros(M)
            cur[held] = q[held] * O[d, held]
            delta = np.abs(n - cur)
            c_vec = delta * cost
            turn[i] = delta.sum() / E
            gross[i] = np.abs(n).sum() / E
            E0 = E
            E -= c_vec.sum()
            if track:
                cc += c_vec / E0
                wn[i] = n
                drop = (n == 0) & (cur != 0)
                wk[i, ~drop] -= c_vec[~drop]
                if i > 0:
                    wk[i - 1, drop] -= c_vec[drop]
            q = np.zeros(M)
            nz = n != 0
            q[nz] = n[nz] / O[d, nz]
            p0[nz] = O[d, nz]
            efill[nz] = E
            i_cur = i
            held = nz
            pv = np.zeros(M)
            pv[held] = q[held] * (C[d, held] - O[d, held])
            base = O[d]
        else:
            pv = np.zeros(M)
            if held.any():
                pv[held] = q[held] * (C[d, held] - C[d - 1, held])
            base = C[d - 1] if d > 0 else O[d]
        hit = np.zeros(M, bool)
        if liq and held.any():
            hit = held & (q < 0) & (D.H[d] >= LIQ * p0)
            if hit.any():
                pv[hit] = q[hit] * (LIQ * p0[hit] - base[hit])
        fv = np.zeros(M)
        if held.any():
            notional = np.abs(q[held] * O[d, held])
            rate = F[d, held]
            f = np.where(np.isfinite(rate), -np.sign(q[held]) * notional * np.nan_to_num(rate), -notional * xs.DEFAULT_FUND_DAY)
            if k != 1.0:
                f = np.where(f < 0, k * f, f)
            fv[held] = f
            fv[hit] = np.minimum(fv[hit], 0.0)                 # liquidation day: a payment is charged, a receipt is not
        assert np.isfinite(pv).all() and np.isfinite(fv).all()
        E0 = E
        E += pv.sum() + fv.sum()
        if track and held.any():
            cp += pv / E0
            cf += fv / E0
            wk[i_cur] += pv + fv
        if hit.any():
            c_vec = np.abs(q[hit] * LIQ * p0[hit]) * cost[hit]
            for c in np.where(hit)[0]:
                events.append((d, int(c), float(abs(q[c]) * p0[c] / efill[c]), float(abs(q[c]) * p0[c] / E0)))
            E1 = E
            E -= c_vec.sum()
            if track:
                cc[hit] += c_vec / E1
                wk[i_cur, hit] -= c_vec
            q[hit] = 0.0
        eq[d] = E
    wr = np.append(eopen[1:], eq[N - 1]) / eopen - 1
    out = {"reb": reb, "eq": eq, "wr": wr, "turn": turn, "gross": gross, "liq": events}
    if track:
        out.update(cp=cp, cf=cf, cc=cc, wk=wk, wn=wn)
    return out


# ── listing age (days since the first Binance spot or perp bar) ────────────────────────────────────────────────────
def spot_base(perp: str) -> str:
    b = perp[:-4]
    for pre in ("1000000", "1000", "1M"):                       # the app's _spot_start prefix rule
        if b.startswith(pre) and len(b) > len(pre):
            return b[len(pre):]
    return b


def first_day(D) -> np.ndarray:
    """Per coin column: int day number (days since 1970-01-01) of min(first spot 1d bar with volume, first perp bar)."""
    out = np.full(D.M, np.nan)
    dn = (D.days.tz_localize(None).values.astype("datetime64[D]").astype(np.int64))
    for j, s in enumerate(D.syms):
        c = []
        f = SPOT / f"{spot_base(s)}USDT.parquet"
        if f.exists():
            x = pd.read_parquet(f, columns=["quote_volume"])
            x = x[x["quote_volume"] > 0]
            if len(x):
                c.append(int(x.index[0].tz_localize(None).to_datetime64().astype("datetime64[D]").astype(np.int64)))
        ok = np.where(np.isfinite(D.O[:, j]))[0]
        if len(ok):
            c.append(int(dn[ok[0]]))
        if c:
            out[j] = min(c)
    return out


def age_days(D, t: int, first: np.ndarray) -> np.ndarray:
    day = D.days[t].tz_localize(None).to_datetime64().astype("datetime64[D]").astype(np.int64)
    return day - first


# ── rebalance dates ────────────────────────────────────────────────────────────────────────────────────────────────
def rebalances(D, freq: str, lo, hi) -> np.ndarray:
    m = D.mondays(lo, hi)
    if freq == "W":
        return m
    ym = D.days[m].strftime("%Y-%m")
    keep = np.r_[True, ym[1:] != ym[:-1]]                       # first Monday of each month
    return m[keep]


# ── Part B weights ─────────────────────────────────────────────────────────────────────────────────────────────────
def alts(D, t: int, n: int, excl: set | None = None) -> np.ndarray:
    """Top n coins other than BTC by 30-day quote volume (xs.universe rule)."""
    cols = xs.universe(D, t, n + 1)
    cols = cols[cols != D.btc]
    return cols[:n]


def basket_beta(D, t: int, cols: np.ndarray, days: int = 90) -> float:
    lo = max(1, t - days)
    r = D.C[lo:t] / D.C[lo - 1:t - 1] - 1
    a = np.nanmean(r[:, cols], axis=1)
    b = r[:, D.btc]
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() < 60:
        return 1.0
    a, b = a[ok], b[ok]
    return float(np.clip(np.cov(a, b)[0, 1] / np.var(b, ddof=1), 0.5, 3.0))


def weights_b(D, reb: np.ndarray, spec: dict, first: np.ndarray, rng=None) -> tuple[np.ndarray, dict]:
    """Target weights per rebalance for a base Part B version. rng: random cohort control (same counts, random coins)."""
    W = np.zeros((len(reb), D.M))
    info = {"n_long": [], "n_short": [], "beta": [], "aside": 0}
    for i, t in enumerate(reb):
        t = int(t)
        kind = spec["kind"]
        if kind == "btc_vs_alts":
            cols = alts(D, t, spec["n"])
            if rng is not None:
                raise ValueError("no random control for B1/B2")
            beta = basket_beta(D, t, cols) if spec.get("beta") else 1.0
            W[i, D.btc] = beta / (1 + beta)
            W[i, cols] = -1 / (1 + beta) / len(cols)
            info["beta"].append(beta)
            info["n_long"].append(1)
            info["n_short"].append(len(cols))
            continue
        cols = alts(D, t, spec["n"])
        age = age_days(D, t, first)[cols]
        young = cols[(age >= 30) & (age <= 365)]
        old = cols[age > 730]
        if kind == "age_spread":
            if len(young) < spec["min_leg"] or len(old) < spec["min_leg"]:
                info["aside"] += 1
                info["n_long"].append(0)
                info["n_short"].append(0)
                continue
            if rng is not None:                                   # random split of the same pool, same counts
                pool = rng.permutation(cols)
                old, young = pool[:len(old)], pool[len(old):len(old) + len(young)]
            W[i, old] = 0.5 / len(old)
            W[i, young] = -0.5 / len(young)
            info["n_long"].append(len(old))
            info["n_short"].append(len(young))
        elif kind == "btc_vs_young":
            if len(young) < spec["min_leg"]:
                info["aside"] += 1
                info["n_long"].append(0)
                info["n_short"].append(0)
                continue
            if rng is not None:
                young = rng.choice(cols, len(young), replace=False)
            W[i, D.btc] = 0.5
            W[i, young] = -0.5 / len(young)
            info["n_long"].append(1)
            info["n_short"].append(len(young))
        else:
            raise ValueError(kind)
    return W, info


def squeeze_on(D, t: int, n: int = 50, days: int = 50, leak: int = 0) -> bool:
    """True = stand aside: the equal-weight top-n alt index relative to BTC (members as of t, closes through
    t-1+leak) is above its own `days`-day average."""
    cols = alts(D, t, n)
    hi = t + leak
    lo = hi - days - 1
    if lo < 0:
        return False                                            # under 50 days of panel history (Feb 2020): guard off
    r = D.C[lo + 1:hi] / D.C[lo:hi - 1] - 1
    a = np.nan_to_num(np.nanmean(r[:, cols], axis=1))
    b = np.nan_to_num(r[:, D.btc])
    rel = np.cumprod((1 + a) / (1 + b))
    return bool(rel[-1] > rel.mean())


def vol_scale(D, reb: np.ndarray, W: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """round 10's VM overlay (xs.vol_scale) on the liquidation-aware book: min(1, target / sigma_t), sigma_t from the
    unscaled book's daily net returns (1x costs) over t-30..t-1, target = median sigma of all earlier rebalances."""
    dr = xs.daily_returns(simulate(D, reb, W, 1.0))
    sig = np.array([xs.trailing_sigma(dr, int(t)) for t in reb])
    s = np.ones(len(reb))
    for i in range(len(reb)):
        past = sig[:i][np.isfinite(sig[:i])]
        if np.isfinite(sig[i]) and len(past) >= 4 and sig[i] > 0:
            s[i] = min(1.0, float(np.median(past)) / sig[i])
    return W * s[:, None], s


# ── metrics ────────────────────────────────────────────────────────────────────────────────────────────────────────
def weekly(D, run: dict) -> dict:
    """Weekly marks for any rebalance frequency: equity at each Monday open (= the Sunday close mark; 1.0 at the
    first rebalance) to the next, the last week to the final close. Returns a run-like dict for xs.metrics."""
    s0 = int(run["reb"][0])
    mons = D.mondays(D.days[s0], D.days[-1] + pd.Timedelta("1D"))
    eq = run["eq"]
    m = np.array([1.0 if t == s0 else eq[t - 1] for t in mons])
    wr = np.append(m[1:], eq[-1]) / m - 1
    return {**run, "reb": mons, "wr": wr}


def liq_summary(D, run: dict) -> dict:
    ev = run["liq"]
    by = {}
    for d, c, nf, lf in ev:
        y = int(D.days[d].year)
        by.setdefault(y, [0, 0.0])
        by[y][0] += 1
        by[y][1] += lf
    return {"n": len(ev), "loss_sum_pct_of_equity": round(sum(e[3] for e in ev) * 100, 3),
            "by_year": {y: {"n": v[0], "loss_pct": round(v[1] * 100, 3)} for y, v in sorted(by.items())},
            "coins": sorted({D.syms[c] for _, c, _, _ in ev}),
            "worst": sorted([[str(D.days[d].date()), D.syms[c], round(lf * 100, 3)] for d, c, _, lf in ev],
                            key=lambda x: -x[2])[:10]}


def basket_gate(m1: dict, m2: dict, s_ex: float, holdout: bool = False) -> dict:
    yrs = m1["by_year"]
    share = float(np.mean([v["ret_pct"] > 0 for v in yrs.values()]))
    g = {"sharpe_1x_ge_1.0": m1["sharpe"] >= 1.0, "sharpe_2x_ge_0.5": m2["sharpe"] >= 0.5,
         "max_dd_ge_-25": m1["max_dd_pct"] >= -25, "sharpe_without_10_best_ge_0.5": s_ex >= 0.5,
         "positive_years_ge_60pct": share >= 0.6}
    if holdout:
        g["t_ge_2.5"] = m1["t_weeks"] >= 2.5
    return g


def best_coins(D, run: dict, n: int = 10, exclude: tuple = ()) -> np.ndarray:
    net = run["cp"] + run["cf"] - run["cc"]
    used = np.where((run["wn"] != 0).any(axis=0))[0]
    used = np.array([c for c in used if c not in exclude], int)
    return used[np.argsort(-net[used])[:n]]


def without(D, cols: np.ndarray):
    """A shallow copy of D with these coins never in any universe (round 10 coin_check: their volume set to 0)."""
    import copy
    D2 = copy.copy(D)
    D2.QV = D.QV.copy()
    D2.QV[:, cols] = 0.0
    return D2


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(obj, name: str) -> Path:
    f = OUT / name
    f.write_text(json.dumps(obj, indent=1, default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x)))
    return f
