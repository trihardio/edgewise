"""Crypto round 11, positioning: design run (everything < 2024-07-01). Rules: predeclared.md (sha256 in looks.json).

Writes design_results.json, design_table.md, design_events.csv (H3b trades), correlations.json.
  .venv/bin/python -I scripts/research/crypto_round11/positioning/run_design.py
"""
from __future__ import annotations

import copy
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

xs = lib.xs
DRAWS, SEED = 200, 7
TS = lambda s: pd.Timestamp(s, tz="UTC")  # noqa: E731

BASKETS = {
    "H1a-tta-wk": dict(freq="W", sig="tta7", long_high=True, q=5, start="2023-01-09"),
    "H1b-tta-day": dict(freq="D", sig="tta_last", long_high=True, q=5, start="2023-01-02"),
    "H1c-ttp-wk": dict(freq="W", sig="ttp7", long_high=True, q=5, start="2023-01-09"),
    "H1d-ttp-day": dict(freq="D", sig="ttp_last", long_high=True, q=5, start="2023-01-02"),
    "H1R-replication": dict(freq="D", sig="ttp_last", long_high=False, q=10, start="2023-01-02", qv90=5e6),
    "H2a-ls-bin-wk": dict(freq="W", sig="ls7", long_high=False, q=5, start="2021-12-13"),
    "H2b-ls-byb-wk": dict(freq="W", sig="by7", long_high=False, q=5, start="auto"),
    "H3a-oi-basket": dict(freq="W", sig="crowd", long_high=False, q=5, start="2021-12-13"),
    "H4-gap-wk": dict(freq="W", sig="gap7", long_high=True, q=5, start="2023-01-09"),
}


class Sig:
    """Positioning signals at decision day t from rows <= t-1 (leak=1 hands the version day t)."""

    def __init__(self, D, A: dict):
        self.D = D
        lg = lambda x: np.log(np.where(x > 0, x, np.nan))  # noqa: E731
        self.L = {"tta": lg(A["tta_mean"]), "ttp": lg(A["ttp_mean"]), "ls": lg(A["ls_mean"]),
                  "tta_last": lg(A["tta_last"]), "ttp_last": lg(A["ttp_last"]),
                  "by": lg(A["by_buy"] / A["by_sell"]), "oi": A["oi_last"]}
        self.L["gap"] = self.L["tta"] - self.L["ls"]

    def __call__(self, name: str, t: int, cols: np.ndarray, leak: int = 0) -> np.ndarray:
        L, D = self.L, self.D
        if name.endswith("7") and name[:-1] in L:
            return lib.mean7(L[name[:-1]], t, leak)[cols]
        if name.endswith("_last"):
            return L[name][t - 1 + leak, cols]
        if name == "crowd":
            a, b = t - 1 + leak, t - 8 + leak
            doi = L["oi"][a, cols] / L["oi"][b, cols] - 1
            r7 = D.C[a, cols] / D.C[b, cols] - 1
            f7, has = D.FS[t - 7 + leak:t + leak, cols].sum(axis=0), D.FK[t - 7 + leak:t + leak, cols].sum(axis=0) > 0
            ok = np.isfinite(doi) & np.isfinite(r7) & has
            out = np.full(len(cols), np.nan)
            if ok.sum():
                out[ok] = lib.pct_rank(doi[ok]) + lib.pct_rank(r7[ok]) + lib.pct_rank(f7[ok])
            return out
        if name in ("fund7", "ret7", "ret14", "doi7"):
            if name == "fund7":
                return np.where(D.FK[t - 7:t, cols].sum(axis=0) > 0, D.FS[t - 7:t, cols].sum(axis=0), np.nan)
            if name == "doi7":
                return L["oi"][t - 1, cols] / L["oi"][t - 8, cols] - 1
            n = int(name[3:])
            return D.C[t - 1, cols] / D.C[t - 1 - n, cols] - 1
        raise KeyError(name)


def pool(D, t: int, v: dict) -> np.ndarray:
    cols = xs.universe(D, t, 100)
    if v.get("qv90"):
        cols = cols[(t >= 90) & (D.QV[t - 90:t, cols].sum(axis=0) / 90 >= v["qv90"])]
    return cols


def targets(D, S: Sig, reb: np.ndarray, v: dict, leak: int = 0):
    W = np.zeros((len(reb), D.M))
    pools, legs = [], []
    for i, t in enumerate(reb):
        cols = pool(D, int(t), v)
        s = S(v["sig"], int(t), cols, leak)
        ok = np.isfinite(s)
        cols, s = cols[ok], s[ok]
        k = max(int(0.1 * len(cols)), 1) if v["q"] == 10 else len(cols) // v["q"]
        if len(cols) >= 20:
            W[i] = xs.basket(s, cols, k, not v["long_high"], D.M)
        pools.append(cols)
        legs.append(k if len(cols) >= 20 else 0)
    return W, pools, legs


def rebs(D, v: dict, S: Sig, end: pd.Timestamp) -> np.ndarray:
    if v["start"] == "auto":                           # first Monday with >= 20 coins carrying the signal
        for t in D.mondays(TS("2020-03-02"), end):
            if np.isfinite(S(v["sig"], int(t), xs.universe(D, int(t), 100))).sum() >= 20:
                v["start"] = D.days[t].strftime("%Y-%m-%d")
                break
    lo = TS(v["start"])
    if v["freq"] == "W":
        return D.mondays(lo, end)
    return np.where((D.days >= lo) & (D.days < end))[0]


def sharpe(m: dict, v: dict) -> float:
    return m["sharpe"] if v["freq"] == "W" else m["sharpe_daily"]


def random_W(D, pools, legs, rng):
    W = np.zeros((len(pools), D.M))
    for i, (cols, nl) in enumerate(zip(pools, legs)):
        if nl and len(cols) >= 2 * nl:
            pick = rng.choice(cols, 2 * nl, replace=False)
            W[i, pick[:nl]] = 0.5 / nl
            W[i, pick[nl:]] = -0.5 / nl
    return W


def evaluate(D, S, name, v, end=lib.CUT, controls=True) -> dict:
    reb = rebs(D, v, S, end)
    W, pools, legs = targets(D, S, reb, v)
    r1 = lib.simulate(D, reb, W, 1.0, track=True)
    m1 = xs.metrics(D, r1)
    m2 = xs.metrics(D, lib.simulate(D, reb, W, 2.0))
    net = r1["cp"] + r1["cf"] - r1["cc"]
    used = np.where((r1["wn"] != 0).any(axis=0))[0]
    top10 = used[np.argsort(-net[used])[:10]]
    D2 = copy.copy(D)
    D2.QV = D.QV.copy()
    D2.QV[:, top10] = 0.0
    W2 = targets(D2, S, reb, v)[0]
    m10 = xs.metrics(D2, lib.simulate(D2, reb, W2, 1.0))
    per = 13 if v["freq"] == "W" else 91
    yrs = {y: r for y, r in m1["by_year"].items() if r["weeks"] >= per}
    pos_share = float(np.mean([r["ret_pct"] > 0 for r in yrs.values()])) if yrs else 0.0
    out = {"spec": v, "rebalances": int(len(reb)), "first": str(D.days[reb[0]].date()), "last": str(D.days[reb[-1]].date()),
           "avg_coins_ranked": float(np.mean([len(p) for p in pools])), "avg_leg": float(np.mean(legs)),
           "flat_periods": int(sum(1 for x in legs if x == 0)),
           "sharpe_1x": sharpe(m1, v), "sharpe_2x": sharpe(m2, v), "t_1x": m1["t_weeks"],
           "mean_period_pct_1x": m1["mean_week_pct"], "total_pct_1x": m1["total_pct"], "total_pct_2x": m2["total_pct"],
           "max_dd_pct": m1["max_dd_pct"], "sharpe_without_top10_coins": sharpe(m10, v),
           "top10_coins": [D.syms[c] for c in top10], "years": {int(y): r for y, r in m1["by_year"].items()},
           "positive_year_share": pos_share, "liquidations": r1["liquidations"],
           "sum_price_pct": m1["sum_price_pct"], "sum_funding_pct": m1["sum_funding_pct"], "sum_cost_pct": m1["sum_cost_pct"],
           "avg_turnover": m1["avg_turnover"], "coins": m1["coins"], "legs": m1["legs"], "worst_period_pct": m1["worst_week_pct"],
           "sharpe_weekly_1x": m1["sharpe"], "sharpe_daily_1x": m1["sharpe_daily"]}
    g = {"sharpe_1x_ge_1": out["sharpe_1x"] >= 1.0, "sharpe_2x_ge_0.5": out["sharpe_2x"] >= 0.5,
         "dd_ge_-25": out["max_dd_pct"] >= -25, "without_top10_ge_0.5": out["sharpe_without_top10_coins"] >= 0.5,
         "pos_years_ge_60pct": pos_share >= 0.6}
    out["gate"] = g
    out["pass"] = all(g.values())
    if controls:
        Wl = targets(D, S, reb, v, leak=1)[0]
        out["leak_sharpe_1x"] = sharpe(xs.metrics(D, lib.simulate(D, reb, Wl, 1.0)), v)
        Dz = copy.copy(D)
        Dz.cost = np.zeros(D.M)                          # trading cost off, funding kept: compares signal content
        real_z = sharpe(xs.metrics(Dz, lib.simulate(Dz, reb, W, 1.0)), v)
        rng = np.random.default_rng(SEED)
        rz = np.array([sharpe(xs.metrics(Dz, lib.simulate(Dz, reb, random_W(D, pools, legs, rng), 1.0)), v) for _ in range(DRAWS)])
        rng = np.random.default_rng(SEED)
        ok = np.isfinite(D.O[reb])
        aw = np.array([sharpe(xs.metrics(Dz, lib.simulate(Dz, reb, np.where(ok, W[rng.permutation(len(reb))], 0.0), 1.0)), v)
                       for _ in range(DRAWS)])
        out["controls"] = {"sharpe_no_trading_cost": real_z, "random_baskets_p50": float(np.median(rz)),
                           "random_baskets_p95": float(np.percentile(rz, 95)),
                           "real_percentile_vs_random": float((rz < real_z).mean() * 100),
                           "any_period_p50": float(np.median(aw)), "any_period_p95": float(np.percentile(aw, 95)),
                           "real_percentile_vs_any_period": float((aw < real_z).mean() * 100),
                           "note": "Sharpe with trading costs set to zero (funding kept) for real and random books alike"}
    out["_W"], out["_reb"] = W, reb
    return out


# ── H3b event ─────────────────────────────────────────────────────────────────────────────────────────────────────
def flush(S, D, t, cols, leak=0):
    oi = S.L["oi"]
    a, b = t - 1 + leak, t - 4 + leak
    doi = oi[a, cols] / oi[b, cols] - 1
    r3 = D.C[a, cols] / D.C[b, cols] - 1
    return np.isfinite(doi) & np.isfinite(r3) & (doi <= -0.15) & (r3 <= -0.10), np.isfinite(doi) & np.isfinite(r3)


def event_trades(D, S, lo, hi, end, leak=0, k=1.0):
    bars, fund, rows, busy = {}, {}, [], {}
    days = np.where((D.days >= lo) & (D.days <= hi))[0]
    for t in days:
        cols = xs.universe(D, int(t), 100)
        sig, _ = flush(S, D, int(t), cols, leak)
        for j in cols[sig]:
            s = D.syms[j]
            et = D.days[t]
            if busy.get(s, et) > et:
                continue
            if s not in bars:
                bars[s], fund[s] = lib.bars1h(s, end), lib.funding1(s, end)
            r = lib.long_trade(bars[s], fund[s], s, et, lib.atr14(D, int(t), j), k=k)
            if r is None:
                continue
            busy[s] = r["exit_time"]
            rows.append({"sym": s, "t": int(t), "day": et, **r})
    return pd.DataFrame(rows), bars, fund


def tstats(df: pd.DataFrame, col: str = "R") -> dict:
    if df.empty:
        return {"n": 0}
    R = df[col].to_numpy()
    byday = df.groupby("day")[col].sum()
    days = df.groupby("day")[col].mean()
    bycoin = df.groupby("sym")[col].sum().sort_values()
    win, loss = R[R > 0], R[R <= 0]
    yrs = max((df["day"].max() - df["day"].min()).days / 365.25, 1e-9)
    return {"n": int(len(R)), "entry_days": int(df["day"].nunique()), "coins": int(df["sym"].nunique()),
            "mean_R": float(R.mean()), "pf": float(win.sum() / -loss.sum()) if len(loss) and loss.sum() < 0 else None,
            "win_rate": float((R > 0).mean()),
            "be_win_rate": float(-loss.mean() / (win.mean() - loss.mean())) if len(win) and len(loss) else None,
            "t_day_clustered": float(days.mean() / days.std(ddof=1) * np.sqrt(len(days))) if len(days) > 2 else None,
            "sum_R": float(R.sum()), "without_best5_days_sum_R": float(byday.sort_values().iloc[:-5].sum()),
            "without_best10_coins_sum_R": float(bycoin.iloc[:-10].sum()),
            "trades_per_year": float(len(R) / yrs),
            "by_year": {int(y): {"n": int(len(g)), "mean_R": round(float(g[col].mean()), 3)}
                        for y, g in df.groupby(df["day"].dt.year)},
            "exits": df["why"].value_counts().to_dict()}


def event_controls(D, S, real: pd.DataFrame, bars, fund, lo, hi, end, reps=20) -> dict:
    rng = np.random.default_rng(SEED)
    days = np.where((D.days >= lo) & (D.days <= hi))[0]
    same_day, same_coin = [], []
    for _ in range(reps):
        for _, r in real.iterrows():
            t = r["t"]
            cols = xs.universe(D, t, 100)
            sig, valid = flush(S, D, t, cols)
            cand = cols[valid & ~sig]
            if len(cand):
                j = int(rng.choice(cand))
                s = D.syms[j]
                if s not in bars:
                    bars[s], fund[s] = lib.bars1h(s, end), lib.funding1(s, end)
                x = lib.long_trade(bars[s], fund[s], s, D.days[t], lib.atr14(D, t, j))
                if x:
                    same_day.append(x["R"])
            j = D.col[r["sym"]]
            for _try in range(20):
                t2 = int(rng.choice(days))
                if j in set(xs.universe(D, t2, 100)):
                    x = lib.long_trade(bars[r["sym"]], fund[r["sym"]], r["sym"], D.days[t2], lib.atr14(D, t2, j))
                    if x:
                        same_coin.append(x["R"])
                    break
    R = real["R"].to_numpy()
    out = {}
    for lab, c in (("same_day_other_coin", same_day), ("same_coin_random_day", same_coin)):
        c = np.array(c)
        out[lab] = {"n": int(len(c)), "mean_R": float(c.mean()) if len(c) else None,
                    "welch_t_real_minus_control": float(st.ttest_ind(R, c, equal_var=False).statistic) if len(c) > 2 else None}
    return out


def run_event(D, S, end=lib.CUT, lo="2021-12-05", hi="2024-06-23", controls=True) -> dict:
    lo, hi = TS(lo), TS(hi)
    real, bars, fund = event_trades(D, S, lo, hi, end)
    out = {"spec": "H3b-flush-event, predeclared.md", "window": [str(lo.date()), str(hi.date())]}
    if real.empty:
        out["stats_1x"] = {"n": 0}
        out["pass"] = False
        return out
    r2, _, _ = event_trades(D, S, lo, hi, end, k=2.0)
    s1, s2 = tstats(real), tstats(r2)
    out.update(stats_1x=s1, stats_2x={"n": s2["n"], "mean_R": s2["mean_R"]})
    real.to_csv(lib.OUT / ("design_events.csv" if end == lib.CUT else "holdout_events.csv"), index=False)
    if controls:
        lk, _, _ = event_trades(D, S, lo, hi, end, leak=1)
        out["leak"] = tstats(lk) if not lk.empty else {"n": 0}
        out["controls"] = event_controls(D, S, real, bars, fund, lo, hi, end)
    c = out.get("controls", {})
    g = {"n_ge_100": s1["n"] >= 100, "days_ge_40": s1["entry_days"] >= 40, "mean_ge_0.15R": s1["mean_R"] >= 0.15,
         "mean_2x_gt_0": s2["mean_R"] > 0, "pf_ge_1.3": (s1["pf"] or 0) >= 1.3,
         "t_ge_2.5": (s1["t_day_clustered"] or 0) >= 2.5, "ex_best5_days_gt_0": s1["without_best5_days_sum_R"] > 0,
         "ex_best10_coins_gt_0": s1["without_best10_coins_sum_R"] > 0,
         "beats_controls_t2": all((x.get("welch_t_real_minus_control") or 0) >= 2.0 for x in c.values()) if c else False}
    out["gate"] = g
    out["pass"] = all(g.values())
    return out


def correlations(D, S, versions: dict) -> dict:
    """Description only: cross-sectional Spearman of each positioning signal with round 10's signals."""
    out = {}
    feats = ["tta7", "ttp7", "tta_last", "ls7", "by7", "gap7", "doi7", "crowd"]
    for f in feats:
        lo = "2023-01-09" if f.startswith(("tta", "ttp", "gap")) else "2021-12-13"
        rec = {g: [] for g in ("fund7", "ret7", "ret14")}
        for t in D.mondays(TS(lo), lib.CUT):
            cols = xs.universe(D, int(t), 100)
            x = S(f, int(t), cols)
            for g in rec:
                y = S(g, int(t), cols)
                ok = np.isfinite(x) & np.isfinite(y)
                if ok.sum() >= 20:
                    rec[g].append(st.spearmanr(x[ok], y[ok]).statistic)
        out[f] = {g: {"weeks": len(v), "mean_rho": float(np.mean(v)) if v else None,
                      "t": float(np.mean(v) / np.std(v, ddof=1) * np.sqrt(len(v))) if len(v) > 2 else None}
                  for g, v in rec.items()}
    for a, b in (("ls7", "by7"), ("tta7", "ttp7"), ("tta7", "ls7"), ("doi7", "ret7")):   # positioning vs positioning
        rho = []
        lo = "2023-01-09" if a.startswith("tta") else "2021-12-13"
        for t in D.mondays(TS(lo), lib.CUT):
            cols = xs.universe(D, int(t), 100)
            x, y = S(a, int(t), cols), S(b, int(t), cols)
            ok = np.isfinite(x) & np.isfinite(y)
            if ok.sum() >= 20:
                rho.append(st.spearmanr(x[ok], y[ok]).statistic)
        out.setdefault("pairs", {})[f"{a} vs {b}"] = {"weeks": len(rho), "mean_rho": float(np.mean(rho)) if rho else None}
    # weekly-return correlation with round 10-style baskets on the same universe and dates
    for name, r in versions.items():
        v = r["spec"]
        if v["freq"] != "W":
            continue
        reb = r["_reb"]
        wr = lib.simulate(D, reb, r["_W"], 1.0)["wr"]
        for lab, sig, lowlong in (("P1-7d funding (long low)", "fund7", True), ("P2-14d momentum (long high)", "ret14", False)):
            W = np.zeros((len(reb), D.M))
            for i, t in enumerate(reb):
                cols = xs.universe(D, int(t), 100)
                s = S(sig, int(t), cols)
                ok = np.isfinite(s)
                if ok.sum() >= 20:
                    W[i] = xs.basket(s[ok], cols[ok], ok.sum() // 5, lowlong, D.M)
            w2 = lib.simulate(D, reb, W, 1.0)["wr"]
            out.setdefault("weekly_return_corr", {}).setdefault(name, {})[lab] = float(np.corrcoef(wr, w2)[0, 1])
    return out


def main() -> None:
    t0 = time.time()
    D = lib.data()
    A = lib.binance_features(D, lib.CUT) | lib.bybit_features(D, lib.CUT)
    S = Sig(D, A)
    res = {}
    for name, v in BASKETS.items():
        res[name] = evaluate(D, S, name, dict(v))
        r = res[name]
        print(name, "n", r["rebalances"], "S1", round(r["sharpe_1x"], 2), "S2", round(r["sharpe_2x"], 2), "t", round(r["t_1x"], 2),
              "dd", round(r["max_dd_pct"], 1), "ex10", round(r["sharpe_without_top10_coins"], 2), "pass", r["pass"],
              round(time.time() - t0), flush=True)
    ev = run_event(D, S)
    print("H3b", json.dumps(ev.get("stats_1x"))[:300], "pass", ev["pass"], flush=True)
    cand = [n for n in res if n != "H1R-replication"]
    best = max(cand, key=lambda n: res[n]["sharpe_1x"])
    h5 = {"best": best}
    for side, lab in ((1, "long_only"), (-1, "short_only")):
        W = xs.leg(res[best]["_W"], side)
        reb = res[best]["_reb"]
        m1 = xs.metrics(D, lib.simulate(D, reb, W, 1.0, track=True))
        m2 = xs.metrics(D, lib.simulate(D, reb, W, 2.0))
        v = res[best]["spec"]
        h5[lab] = {"sharpe_1x": sharpe(m1, v), "sharpe_2x": sharpe(m2, v), "t_1x": m1["t_weeks"], "total_pct_1x": m1["total_pct"],
                   "max_dd_pct": m1["max_dd_pct"], "years": m1["by_year"]}
    corr = correlations(D, S, res)
    for r in res.values():
        r.pop("_W"), r.pop("_reb")
    out = {"versions": res, "H3b-flush-event": ev, "H5_single_legs": h5,
           "_meta": {"cut": str(lib.CUT.date()), "draws": DRAWS, "seed": SEED, "seconds": round(time.time() - t0)}}
    (lib.OUT / "design_results.json").write_text(json.dumps(out, indent=1, default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x)))
    (lib.OUT / "correlations.json").write_text(json.dumps(corr, indent=1))
    print("done", round(time.time() - t0))


if __name__ == "__main__":
    main()
