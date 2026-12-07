"""Accounts, tail stress, Monte Carlo, edge decay, Kelly and the book, on the trade lists built by build_lds.py and
build_dns.py. Method fixed in data/results/research/crypto_round11/sizing_book/predeclared.md.

  .venv/bin/python -I scripts/research/crypto_round11/sizing_book/analyze.py      # writes OUT/results.json
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

from edgewise.backtest import montecarlo as app_mc  # noqa: E402

OUT = lib.OUT
RUNS = 10_000
YEARS = 2
D1 = pd.Timedelta(days=1)


# ── data ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
MCOLS = [("marks", "notl"), ("marks_f2", "notl_f2"), ("marks_2x", "notl_2x"), ("marks_1h", "notl_1h")]


def calendar(x: pd.Series) -> pd.Series:
    """LDS marks are per bar of the listing segment, and a segment may skip a day (gaps of 2 days or less). Put every
    walk's marks on calendar days: a day without a bar keeps the previous mark and notional. Each walk (1x, paid
    funding x2, 2x, 1h) keeps its own exit bar."""
    s = pd.read_parquet(lib.CACHE / "spot_1d" / f"{x['coin_spot']}.parquet", columns=["close"]).index
    bars = s[s >= x["entry_day"]]
    x = x.copy()
    for mc, nc in MCOLS:
        n = len(x[mc])
        b = bars[:n]
        if (b[-1] - b[0]).days + 1 == n:
            continue
        days = pd.date_range(b[0], b[-1], freq="D")
        for c in (mc, nc):
            x[c] = pd.Series(list(x[c]), index=b).reindex(days).ffill().tolist()
    x["exit_day"] = x["entry_day"] + pd.Timedelta(days=len(x["marks"]) - 1)
    return x


def load() -> pd.DataFrame:
    lds = pd.concat([pd.read_parquet(OUT / "lds_design.parquet"), pd.read_parquet(OUT / "lds_holdout.parquet")], ignore_index=True)
    lds = lds.rename(columns={"coin": "coin_spot"})
    lds["coin"] = lds["perp"].fillna(lds["coin_spot"])
    lds["rule"], lds["cap"] = "LDS", lib.CAP["LDS"]
    lds["entry_day"], lds["exit_day"] = lds["entry_time"], lds["exit_time"]
    lds["delisting_only"] = False
    lds["hourly_close"], lds["first_hour"] = None, pd.NaT
    lds = lds.apply(calendar, axis=1)
    dns = pd.read_parquet(OUT / "dns_trades.parquet")
    dns["coin_spot"] = dns["coin"]
    dns["rule"], dns["cap"] = "DNS", lib.CAP["DNS"]
    dns["r_f2"] = dns["r"] + np.minimum(dns["fund_pct"] / 100, 0) / dns["stop_pct"]
    dns["marks_2x"] = [list(m[:-1]) + [r] for m, r in zip(dns["marks"], dns["r_2x"], strict=True)]
    dns["marks_f2"] = [list(m[:-1]) + [r] for m, r in zip(dns["marks"], dns["r_f2"], strict=True)]
    dns["marks_1h"] = dns["marks"]
    for c in ("notl_2x", "notl_f2", "notl_1h"):
        dns[c] = dns["notl"]
    dns["r_1h"] = dns["r"]
    keep = ["sample", "rule", "coin", "coin_spot", "entry_time", "exit_time", "entry_day", "exit_day", "stop_pct", "cap",
            "r", "r_2x", "r_f2", "r_1h", "fund_pct", "fund_r", "net_pct", "reason", "delisting_only", "hourly_close",
            "first_hour", *[c for p in MCOLS for c in p]]
    return pd.concat([lds[keep], dns[keep]], ignore_index=True)


def samples(T: pd.DataFrame) -> dict:
    L, D = T[T["rule"] == "LDS"], T[T["rule"] == "DNS"]
    bh0, bh1 = lib.DNS_CUT, lib.HOLD_END_DNS
    bd0, bd1 = lib.VAL_START, lib.DESIGN_CUT - D1
    out = {
        "LDS holdout": (L[L["sample"] == "holdout"], lib.DESIGN_CUT, lib.HOLD_END_LDS),
        "LDS design": (L[L["sample"] == "validation"], lib.VAL_START, lib.DESIGN_CUT - D1),
        "DNS holdout": (D[D["sample"] == "holdout"], lib.DNS_CUT, lib.HOLD_END_DNS),
        "DNS design": (D[D["sample"] == "design"], D.loc[D["sample"] == "design", "entry_day"].min(), lib.DNS_CUT - D1),
        "DNS holdout, delistings only (split chosen after the look)":
            (D[(D["sample"] == "holdout") & D["delisting_only"]], lib.DNS_CUT, lib.HOLD_END_DNS),
        "Book holdout": (pd.concat([L[(L["sample"] == "holdout") & L["entry_day"].between(bh0, bh1)], D[D["sample"] == "holdout"]]), bh0, bh1),
        "Book design": (pd.concat([L[L["sample"] == "validation"], D[(D["sample"] == "design") & D["entry_day"].between(bd0, bd1)]]), bd0, bd1),
    }
    return {k: (v[0].reset_index(drop=True), pd.Timestamp(v[1]), pd.Timestamp(v[2])) for k, v in out.items()}


def grid(tr: pd.DataFrame, a: pd.Timestamp, b: pd.Timestamp, col: str = "marks") -> pd.DatetimeIndex:
    end = max(b, (tr["entry_day"] + pd.to_timedelta(tr[col].apply(len) - 1, unit="D")).max())
    return pd.date_range(a, end, freq="D")


# ── Monte Carlo ──────────────────────────────────────────────────────────────────────────────────────────────────────
def mc_single(vals: np.ndarray, risk_pct: float, n: int, runs: int = RUNS, seed: int = lib.SEED) -> np.ndarray:
    """The app's `montecarlo.simulate` with the draw count set to n (identical method; asserted equal when n = len)."""
    rng = np.random.default_rng(seed)
    sims = rng.choice(vals, size=(runs, n), replace=True)
    eq = np.cumprod(1 + sims * risk_pct / 100, axis=1)
    return np.concatenate([np.ones((runs, 1)), eq], axis=1)


def bundles(tr: pd.DataFrame, a: pd.Timestamp, b: pd.Timestamp, f: float | dict, cap: bool, shift: dict,
            scale_wins: dict | None = None) -> np.ndarray:
    """One row per calendar week (Monday start) of the window: the P&L path, in units of the week-start equity, of the
    trades entered that week (each at its weekday offset, capped risk, final R plus the rule's shift, held after exit).
    f: one risk fraction, or {rule: fraction}. scale_wins: {rule: k}, a winning trade's whole path times k (an
    alternative edge cut used only after the results, not in the pre-declared rule)."""
    w0 = (a - pd.Timedelta(days=a.weekday())).normalize()
    nW = (b - w0).days // 7 + 1
    L = 7 + int(tr["marks"].apply(len).max()) + 1
    P = np.zeros((nW, L))
    for x in tr.itertuples():
        dd = (x.entry_day - w0).days
        w, off = dd // 7, dd % 7
        if not 0 <= w < nW:
            continue
        fr = f[x.rule] if isinstance(f, dict) else f
        eff = min(fr, x.cap * x.stop_pct) if cap else fr
        m = np.asarray(x.marks, float).copy()
        if scale_wins and m[-1] > 0:
            m *= scale_wins.get(x.rule, 1.0)
        m[-1] += shift.get(x.rule, 0.0)
        P[w, off:off + len(m)] += eff * m
        P[w, off + len(m):] += eff * m[-1]
    return P


def mc_block(P: np.ndarray, weeks: int = 52 * YEARS, runs: int = RUNS, seed: int = lib.SEED) -> np.ndarray:
    """Equity paths (runs, 7 x weeks + 1), start 1.0. Week w of a path is a random week of the sample, sized on the
    equity at the close before it; its P&L path is added from day 7w and its final value stays after its last day."""
    nW, L = P.shape
    rng = np.random.default_rng(seed)
    k = rng.integers(0, nW, (runs, weeks))
    D = 7 * weeks
    acc = np.zeros((runs, D + L))
    tail = np.zeros((runs, D + L + 1))      # difference array: a bundle's final P&L held from its last day on
    level, pending = np.zeros(runs), []
    for w in range(weeks):
        day = 7 * w - 1
        while pending and pending[0][0] <= day:
            level += pending.pop(0)[1]
        ew = np.maximum(1.0 + acc[:, day] + level, 0.0) if w else np.ones(runs)   # equity at the close before the week
        pk = P[k[:, w]]
        acc[:, 7 * w:7 * w + L] += ew[:, None] * pk
        held = ew * pk[:, -1]
        tail[:, 7 * w + L] += held
        pending.append((7 * w + L, held))
    eq = 1.0 + acc[:, :D] + np.cumsum(tail, axis=1)[:, :D]
    return np.concatenate([np.ones((runs, 1)), np.maximum(eq, 0.0)], axis=1)


def mc_figures(eq: np.ndarray) -> dict:
    dd = 100 * (1 - eq / np.maximum.accumulate(eq, axis=1)).max(axis=1)
    fin = eq[:, -1]
    yr = 100 * (np.where(fin > 0, fin, 0) ** (1 / YEARS) - 1)
    return {"yearly_median_pct": round(float(np.median(yr)), 1), "yearly_p5_pct": round(float(np.percentile(yr, 5)), 1),
            "final_median_pct": round(float(100 * (np.median(fin) - 1)), 1), "dd95_pct": round(float(np.percentile(dd, 95)), 1),
            "dd50_pct": round(float(np.median(dd)), 1), "p_dd25_pct": round(float(100 * (dd >= 25).mean()), 1),
            "p_dd35_pct": round(float(100 * (dd >= 35).mean()), 1),
            "p_touch_75pct_of_start": round(float(100 * (eq.min(axis=1) <= 0.75).mean()), 1),
            "p_loss_pct": round(float(100 * (fin < 1).mean()), 1)}


# ── Kelly ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def kelly(R: np.ndarray) -> np.ndarray:
    """Full-Kelly risk fraction per row of R (rows = samples of trades): the root of mean(R / (1 + f R)) = 0 by bisection
    on [0, 0.999 / |worst R|]; 0 when the mean is not positive."""
    R = np.atleast_2d(R)
    hi = 0.999 / np.maximum(-R.min(axis=1), 1e-9)
    lo = np.zeros(len(R))
    g = lambda f: (R / (1 + f[:, None] * R)).mean(axis=1)  # noqa: E731
    at_hi = g(hi) > 0
    for _ in range(60):
        mid = (lo + hi) / 2
        pos = g(mid) > 0
        lo, hi = np.where(pos, mid, lo), np.where(pos, hi, mid)
    f = (lo + hi) / 2
    f = np.where(R.mean(axis=1) <= 0, 0.0, f)
    return np.where(at_hi, 0.999 / np.maximum(-R.min(axis=1), 1e-9), f)


# ── stress pieces ────────────────────────────────────────────────────────────────────────────────────────────────────
def streaks(tr: pd.DataFrame, sizes: list[float]) -> dict:
    s = tr.sort_values(["entry_time", "coin"])
    r = s["r"].to_numpy()
    best, cur, runs = 0, [], []
    for v in r:
        if v < 0:
            cur.append(v)
        else:
            if cur:
                runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    longest = max(runs, key=len) if runs else []
    worst = min(runs, key=lambda x: np.prod([1 + 0.01 * v for v in x])) if runs else []
    out = {"longest_losing_run": len(longest), "longest_run_sum_r": round(float(np.sum(longest)), 2),
           "worst_run_trades": len(worst), "worst_run_sum_r": round(float(np.sum(worst)), 2),
           "drawdown_of_longest_run_pct": {str(f): round(100 * (1 - float(np.prod([1 + f / 100 * v for v in longest]))), 1) for f in sizes},
           "drawdown_of_worst_run_pct": {str(f): round(100 * (1 - float(np.prod([1 + f / 100 * v for v in worst]))), 1) for f in sizes}}
    if (tr["rule"] == "DNS").all():
        dayr = tr.groupby(tr["entry_time"].dt.normalize())["r"].sum().sort_index()
        run = longest_d = 0
        for v in dayr:
            run = run + 1 if v < 0 else 0
            longest_d = max(longest_d, run)
        out["longest_losing_notice_days"] = int(longest_d)
        out["notice_days"] = int(len(dayr))
    return out


def pair_corr(paths: list[pd.Series], min_common: int) -> dict:
    paths = [x for x in paths if len(x) >= min_common]
    cs = []
    for i in range(len(paths)):
        for j in range(i + 1, len(paths)):
            a, b = paths[i], paths[j]
            if a.index[-1] < b.index[0] or b.index[-1] < a.index[0]:
                continue
            c = pd.concat([a, b], axis=1, join="inner").dropna()
            if len(c) >= min_common and c.iloc[:, 0].std() > 0 and c.iloc[:, 1].std() > 0:
                cs.append(float(c.iloc[:, 0].corr(c.iloc[:, 1])))
    cs = np.asarray(cs)
    return {"pairs": int(len(cs)), "mean_corr": round(float(cs.mean()), 3) if len(cs) else None,
            "median_corr": round(float(np.median(cs)), 3) if len(cs) else None,
            "share_above_0.5": round(float((cs > 0.5).mean()), 3) if len(cs) else None}


def lds_paths(tr: pd.DataFrame) -> list[pd.Series]:
    out = []
    for x in tr.itertuples():
        s = pd.read_parquet(lib.CACHE / "spot_1d" / f"{x.coin_spot}.parquet", columns=["close"])["close"]
        s = s[(s.index >= x.entry_day - D1) & (s.index <= x.exit_day)]
        out.append(-s.pct_change().dropna())          # the short's daily return
    return out


def dns_paths(tr: pd.DataFrame) -> list[pd.Series]:
    out = []
    for x in tr.itertuples():
        c = np.asarray(x.hourly_close, float)
        idx = pd.date_range(x.first_hour, periods=len(c), freq="h")
        out.append(-pd.Series(c, index=idx).pct_change().dropna())
    return out


def clusters(tr: pd.DataFrame, sizes: list[float]) -> dict:
    w = tr["entry_day"] - pd.to_timedelta(tr["entry_day"].dt.day_of_week, unit="D")
    wk = tr.groupby(w)["r"].agg(["sum", "size"])
    worst_w = wk["sum"].idxmin()
    ex = tr.set_index("exit_day")["r"].sort_index()
    roll = ex.groupby(level=0).sum().asfreq("D", fill_value=0).rolling(30, min_periods=1).sum()
    eff = lambda f, sub: float(sum(min(f / 100, c * sp) * r for c, sp, r in zip(sub["cap"], sub["stop_pct"], sub["r"], strict=True)))  # noqa: E731
    in_w = tr[w == worst_w]
    end30 = roll.idxmin()
    in_30 = tr[(tr["exit_day"] > end30 - pd.Timedelta(days=30)) & (tr["exit_day"] <= end30)]
    return {"worst_entry_week": str(worst_w.date()), "worst_entry_week_trades": int(wk.loc[worst_w, "size"]),
            "worst_entry_week_sum_r": round(float(wk.loc[worst_w, "sum"]), 2),
            "worst_entry_week_pct_of_equity": {str(f): round(100 * eff(f, in_w), 2) for f in sizes},
            "max_trades_one_entry_week": int(wk["size"].max()),
            "worst_30d_closed_sum_r": round(float(roll.min()), 2), "worst_30d_ends": str(end30.date()),
            "worst_30d_pct_of_equity": {str(f): round(100 * eff(f, in_30), 2) for f in sizes}}


def funding_table(tr: pd.DataFrame) -> dict:
    f = tr["fund_pct"]
    return {"trades": int(len(f)), "mean_pct_of_notional": round(float(f.mean()), 3), "median": round(float(f.median()), 3),
            "p5": round(float(f.quantile(0.05)), 2), "p1": round(float(f.quantile(0.01)), 2), "worst": round(float(f.min()), 2),
            "best": round(float(f.max()), 2), "share_paid": round(float((f < 0).mean()), 3),
            "mean_r": round(float(tr["fund_r"].mean()), 4), "worst_r": round(float(tr["fund_r"].min()), 3),
            "mean_trade_r": round(float(tr["r"].mean()), 4), "mean_trade_r_paid_x2": round(float(tr["r_f2"].mean()), 4)}


# ── main ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
def main() -> None:
    t0 = time.time()
    T = load()
    S = samples(T)
    res: dict = {"sizes_pct": lib.SIZES, "runs": RUNS, "seed": lib.SEED, "horizon_years": YEARS, "samples": {}}

    # the app's Monte Carlo and mine are the same method (draw count aside)
    v = S["LDS holdout"][0]["r"].to_numpy()
    assert np.array_equal(app_mc.simulate(v, 1.0, 50, lib.SEED), mc_single(v, 1.0, len(v), 50, lib.SEED))

    for name, (tr, a, b) in S.items():
        days = grid(tr, a, b)
        years = ((b - a).days + 1) / 365.25
        blk: dict = {"trades": int(len(tr)), "coins": int(tr["coin"].nunique()), "entry_days": int(tr["entry_day"].nunique()),
                     "window": [str(a.date()), str(b.date())], "trades_per_year": round(len(tr) / years, 1),
                     "mean_r": round(float(tr["r"].mean()), 4), "mean_r_2x": round(float(tr["r_2x"].mean()), 4),
                     "win_pct": round(100 * float((tr["r"] > 0).mean()), 1),
                     "by_rule": {k: {"trades": int(len(g)), "mean_r": round(float(g["r"].mean()), 4)} for k, g in tr.groupby("rule")},
                     "account": {}, "account_nocap": {}, "account_paid_funding_x2": {}, "account_2x_costs": {},
                     "account_1h_fills": {}, "mc_single": {}, "mc_block": {}}
        for f in lib.SIZES:
            blk["account"][str(f)] = lib.stats(lib.account(tr, days, f))
            for key, kw in (("account_nocap", {"cap": False}), ("account_paid_funding_x2", {"marks_col": "marks_f2", "notl_col": "notl_f2"}),
                            ("account_2x_costs", {"marks_col": "marks_2x", "notl_col": "notl_2x"}),
                            ("account_1h_fills", {"marks_col": "marks_1h", "notl_col": "notl_1h"})):
                trk = tr if "marks_col" not in kw else tr.assign(marks=tr[kw["marks_col"]])
                dk = grid(trk, a, b)
                s2 = lib.stats(lib.account(tr, dk, f, **kw))
                blk[key][str(f)] = {k: s2[k] for k in ("final_pct", "cagr_pct", "max_dd_pct", "worst_week_pct")}
        # Monte Carlo, edge as measured, halved and zero (each rule shifted by its own mean)
        means = tr.groupby("rule")["r"].mean().to_dict()
        n_single = int(round(YEARS * len(tr) / years))
        for label, k in (("edge", 1.0), ("edge_half", 0.5), ("edge_zero", 0.0)):
            shift = {r: -(1 - k) * m for r, m in means.items()}
            blk["mc_single"][label], blk["mc_block"][label] = {}, {}
            r_shift = tr["r"].to_numpy() + tr["rule"].map(shift).to_numpy()
            for f in lib.SIZES:
                scale = np.minimum(1.0, tr["cap"].to_numpy() * tr["stop_pct"].to_numpy() / (f / 100))
                blk["mc_single"][label][str(f)] = mc_figures(mc_single(r_shift * scale, f, n_single))
                blk["mc_block"][label][str(f)] = mc_figures(mc_block(bundles(tr, a, b, f / 100, True, shift)))
        blk["mc_single_draws"] = n_single
        res["samples"][name] = blk
        print(f"{name}: {time.time() - t0:.0f}s", flush=True)

    # ── tail stress tables ──
    L, D = T[T["rule"] == "LDS"], T[T["rule"] == "DNS"]
    Lh, Ld, Dh, Dd = L[L["sample"] == "holdout"], L[L["sample"] == "validation"], D[D["sample"] == "holdout"], D[D["sample"] == "design"]
    ld_all = pd.concat([pd.read_parquet(OUT / "lds_design.parquet"), pd.read_parquet(OUT / "lds_holdout.parquet")])
    gap = {}
    for s_name, g in (("LDS validation", ld_all[ld_all["sample"] == "validation"]), ("LDS holdout", ld_all[ld_all["sample"] == "holdout"])):
        diff = g["r_1h"] - g["r"]
        gap[s_name] = {"trades": int(len(g)), "mean_r_daily_fills": round(float(g["r"].mean()), 4),
                       "mean_r_1h_fills": round(float(g["r_1h"].mean()), 4), "trades_changed": int((diff.abs() > 1e-9).sum()),
                       "trades_worse": int((diff < -1e-9).sum()), "worst_change_r": round(float(diff.min()), 3),
                       "best_change_r": round(float(diff.max()), 3),
                       "fills_beyond_stop_daily": int((g["overshoot_1d"] > 0).sum()), "fills_beyond_stop_1h": int((g["overshoot_1h"] > 0).sum()),
                       "worst_overshoot_pct_of_stop_daily": round(100 * float(g["overshoot_1d"].max()), 2),
                       "worst_overshoot_pct_of_stop_1h": round(100 * float(g["overshoot_1h"].max()), 2),
                       "hourly_days_missing": int(g["hourly_days_missing"].sum())}
    dns_all = pd.read_parquet(OUT / "dns_trades.parquet")
    for s_name, g in (("DNS design", dns_all[dns_all["sample"] == "design"]), ("DNS holdout", dns_all[dns_all["sample"] == "holdout"])):
        gap[s_name] = {"trades": int(len(g)), "fills_beyond_stop_1h": int((g["reason"] == "stop_gap").sum()),
                       "worst_overshoot_pct_of_stop_1h": round(100 * float(g["overshoot"].max()), 2),
                       "halted_exits": int((g["reason"] == "halted").sum()),
                       "halted_r": [round(float(x), 2) for x in g.loc[g["reason"] == "halted", "r"]]}
    g_worst = float(max(ld_all["overshoot_1d"].max(), ld_all["overshoot_1h"].max(), dns_all["overshoot"].max()))
    gap["worst_observed_overshoot_used_pct_of_stop"] = round(100 * g_worst, 2)
    gap["same_day_stress_worst_day_loss_pct_of_equity"] = {}
    for name in ("LDS holdout", "LDS design", "DNS holdout", "Book holdout"):
        tr, a, b = S[name]
        days = grid(tr, a, b)
        gap["same_day_stress_worst_day_loss_pct_of_equity"][name] = {
            str(f): round(float(lib.account(tr, days, f, gap_g=g_worst)["gap_stress_pct"].max()), 2) for f in lib.SIZES}
    res["gap_risk"] = gap
    res["funding"] = {"LDS training": funding_table(L[L["sample"] == "training"]), "LDS validation": funding_table(Ld),
                      "LDS holdout": funding_table(Lh), "DNS design": funding_table(Dd), "DNS holdout": funding_table(Dh)}
    res["clustering"] = {
        "LDS validation": {"daily_return_corr_of_concurrent_trades (>= 5 common days)": pair_corr(lds_paths(Ld), 5)} | clusters(Ld, lib.SIZES),
        "LDS holdout": {"daily_return_corr_of_concurrent_trades (>= 5 common days)": pair_corr(lds_paths(Lh), 5)} | clusters(Lh, lib.SIZES),
        "DNS design": {"hourly_return_corr_of_concurrent_trades (>= 12 common hours)": pair_corr(dns_paths(Dd), 12)} | clusters(Dd, lib.SIZES),
        "DNS holdout": {"hourly_return_corr_of_concurrent_trades (>= 12 common hours)": pair_corr(dns_paths(Dh), 12)} | clusters(Dh, lib.SIZES)}
    res["streaks"] = {"LDS validation": streaks(Ld, lib.SIZES), "LDS holdout": streaks(Lh, lib.SIZES),
                      "DNS design": streaks(Dd, lib.SIZES), "DNS holdout": streaks(Dh, lib.SIZES)}

    # ── Kelly ──
    rng = np.random.default_rng(lib.SEED)
    kel = {}
    for name, g in (("LDS training", L[L["sample"] == "training"]), ("LDS validation", Ld), ("LDS holdout", Lh),
                    ("DNS design", Dd), ("DNS holdout", Dh)):
        r = g["r"].to_numpy()
        full = float(kelly(r)[0])
        boot = kelly(r[rng.integers(0, len(r), (RUNS, len(r)))])
        grid_f = np.arange(0, 0.999 / max(-r.min(), 1e-9), 0.0005)
        gl = np.array([np.mean(np.log1p(x * r)) for x in grid_f])
        kel[name] = {"trades": int(len(r)), "mean_r": round(float(r.mean()), 4), "full_kelly_pct": round(100 * full, 2),
                     "full_kelly_grid_pct": round(100 * float(grid_f[gl.argmax()]), 2), "half_kelly_pct": round(50 * full, 2),
                     "bootstrap_p5_pct": round(100 * float(np.percentile(boot, 5)), 2),
                     "bootstrap_median_pct": round(100 * float(np.median(boot)), 2),
                     "bootstrap_p95_pct": round(100 * float(np.percentile(boot, 95)), 2),
                     "bootstrap_share_zero": round(float((boot == 0).mean()), 3),
                     "mean_over_variance_pct": round(100 * float(r.mean() / r.var()), 2)}
    res["kelly"] = kel

    # ── book: correlation of the two rules' daily returns ──
    book = {}
    for name, (lk, dk) in (("Book holdout", ("LDS holdout", "DNS holdout")), ("Book design", ("LDS design", "DNS design"))):
        tr, a, b = S[name]
        days = grid(tr, a, b)
        el = lib.account(tr[tr["rule"] == "LDS"], days, 1.0)["equity"]
        ed = lib.account(tr[tr["rule"] == "DNS"], days, 1.0)["equity"]
        rl, rd = el.pct_change().fillna(0), ed.pct_change().fillna(0)
        both = (rl != 0) & (rd != 0)
        wl, wd = el.resample("W-SUN").last().pct_change().dropna(), ed.resample("W-SUN").last().pct_change().dropna()
        book[name] = {"daily_corr_all_days": round(float(rl.corr(rd)), 3), "daily_corr_days_both_moved": round(float(rl[both].corr(rd[both])), 3),
                      "days_both_moved": int(both.sum()), "weekly_corr": round(float(wl.corr(wd)), 3),
                      "same_size": {str(f): {k: {m: res["samples"][s]["account"][str(f)][m] for m in ("cagr_pct", "max_dd_pct")}
                                             for k, s in (("LDS", lk), ("DNS", dk), ("both", name))} for f in lib.SIZES}}
        # LDS alone on the book window (its holdout starts 2024-07; the book holdout starts 2025-01)
        book[name]["LDS_alone_on_book_window"] = {str(f): {m: lib.stats(lib.account(tr[tr["rule"] == "LDS"], days, f))[m]
                                                           for m in ("cagr_pct", "max_dd_pct")} for f in lib.SIZES}
        book[name]["DNS_alone_on_book_window"] = {str(f): {m: lib.stats(lib.account(tr[tr["rule"] == "DNS"], days, f))[m]
                                                           for m in ("cagr_pct", "max_dd_pct")} for f in lib.SIZES}
    # third sleeve, described only: round 10 weekly funding tilt (design window)
    wk = pd.read_csv(lib.ROOT / "data" / "results" / "research" / "crypto_round10" / "xs_portfolio" / "weekly_design.csv", index_col=0)
    wk.index = pd.to_datetime(wk.index, utc=True)
    tilt = wk["P1-3d-top30|1x"].dropna()
    tr, a, b = S["Book design"]
    days = grid(tr, a, b)
    eL = lib.account(tr[tr["rule"] == "LDS"], days, 1.0)["equity"]
    eD = lib.account(tr[tr["rule"] == "DNS"], days, 1.0)["equity"]
    t_in = tilt[(tilt.index >= a) & (tilt.index <= b)]
    # tilt rows are Monday-open to Monday-open weeks stamped on their Monday; account weeks end on Sunday's close
    wL = eL.resample("W-MON", label="left", closed="left").last().pct_change()
    wD = eD.resample("W-MON", label="left", closed="left").last().pct_change()
    j = pd.concat([t_in.rename("tilt"), wL.rename("LDS"), wD.rename("DNS")], axis=1, join="inner").dropna()
    book["third_sleeve_funding_tilt_P1-3d-top30"] = {
        "weeks_overlap": int(len(j)), "window": [str(a.date()), str(b.date())],
        "tilt_weekly_mean_pct": round(100 * float(t_in.mean()), 3), "tilt_weekly_sd_pct": round(100 * float(t_in.std()), 3),
        "tilt_sharpe_in_window": round(float(t_in.mean() / t_in.std() * np.sqrt(52)), 2),
        "tilt_max_dd_in_window_pct": round(100 * float(((1 + t_in).cumprod() / (1 + t_in).cumprod().cummax() - 1).min()), 1),
        "corr_with_LDS_weekly": round(float(j["tilt"].corr(j["LDS"])), 3), "corr_with_DNS_weekly": round(float(j["tilt"].corr(j["DNS"])), 3),
        "note": "design window only; failed round 10's coins test (Sharpe 1.15 -> 0.24 without the ten best coins); no holdout"}
    res["book"] = book
    res["seconds"] = round(time.time() - t0)
    (OUT / "results.json").write_text(json.dumps(res, indent=1, default=str))
    print("done", res["seconds"], "s")


if __name__ == "__main__":
    main()
