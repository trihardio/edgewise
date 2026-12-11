"""Day-by-day backtest of the IDX brief: replay every past session with the brief's own code, then score it.

For each session the brief's rules see only that day's close (build.day_frame, build.candidates, build.plan) and the
outcome is read from the bars that came after (build.resolve). Scored:
- the composite's next-session range forecast (how often the low and the high stayed inside each band),
- the direction rules: always "up" (the base rate) and "follow the US night",
- every intraday and swing pick, with fees, slippage, tick sizes and the upper price limit (signals.simulate),
  under three cost models: the config's, fees only (auction fills), and double costs (the stress gate),
- the risk map: what each tier did over the next 5 and 10 sessions.

In-sample is IS_START..IS_END: rules and thresholds were chosen there. Everything after IS_END is out of sample and
was run once, after the rules were frozen. Gates come from config/risk.yaml → backtest_gates.
"""

from __future__ import annotations

import copy
import json
from typing import Any

import numpy as np
import pandas as pd
import yaml

from edgewise.backtest.montecarlo import max_drawdown_pct, monte_carlo
from edgewise.brief import build as B
from edgewise.core.jsonsafe import sanitize
from edgewise.data.market import ROOT

IS_START, IS_END = "2022-06-01", "2025-05-31"
COSTS = ("base", "fees_only", "double")


def _cost_cfg(idx_cfg: dict[str, Any], model: str) -> dict[str, Any]:
    c = copy.deepcopy(idx_cfg)
    if model == "fees_only":
        c["slippage_ticks"] = 0
    elif model == "double":
        c["slippage_ticks"] = 2 * int(idx_cfg.get("slippage_ticks", 1))
        c["fees"] = {k: 2 * v for k, v in idx_cfg["fees"].items()}
    return c


def run(ctx: B.Context, start: str = IS_START, end: str | None = None,
        scores: dict[str, str] | None = None) -> dict[str, Any]:
    """Replay sessions in [start, end]. `scores` overrides the ranking rule per kind (for comparing families)."""
    d = ctx.dates
    lo_i = int(d.searchsorted(pd.Timestamp(start)))
    hi_i = len(d) - 1 if end is None else int(d.searchsorted(pd.Timestamp(end), side="right")) - 1
    close = ctx.index["close"].to_numpy(dtype=float)
    ilow, ihigh = ctx.index["low"].to_numpy(dtype=float), ctx.index["high"].to_numpy(dtype=float)
    adjc = ctx.arrays["close"]
    cols = list(ctx.p["close"].columns)
    cfgs = {m: _cost_cfg(ctx.idx_cfg, m) for m in COSTS}
    bands = [c for c in ctx.bands.columns if c != "atr_pct"]
    days, picks, tiers = [], [], []
    for i in range(lo_i, hi_i + 1):
        if not np.isfinite(close[i]):
            continue
        date = d[i]
        nxt = i + 1 if i + 1 < len(d) and np.isfinite(close[i + 1]) else None
        row: dict[str, Any] = {"date": date, "resolved": nxt is not None}
        if nxt is not None:
            row["up"] = bool(close[nxt] > close[i])
            row["move"] = close[nxt] / close[i] - 1
            row["spx"], row["fresh"] = float(ctx.night["spx"].iloc[i]), bool(ctx.night["fresh"].iloc[i])
            for b in bands:
                v = float(ctx.bands[b].iloc[i])
                row[b] = None if not np.isfinite(v) else bool(ilow[nxt] >= v if b.startswith("low") else ihigh[nxt] <= v)
        days.append(row)
        r = B.day_frame(ctx, i)
        if r.empty:
            continue
        for kind in ("intraday", "swing"):
            for rank, t in enumerate(B.candidates(ctx, r, kind, (scores or {}).get(kind))):
                pl = B.plan(ctx, i, t, kind)
                for m in COSTS:
                    saved = ctx.idx_cfg
                    ctx.idx_cfg = cfgs[m]
                    try:
                        out = B.resolve(ctx, i, t, pl)
                    finally:
                        ctx.idx_cfg = saved
                    if out is None:
                        continue
                    picks.append({"date": date, "kind": kind, "ticker": t, "rank": rank, "cost": m, **out})
        for tier, part in r.groupby("tier"):
            j = [cols.index(t) for t in part.index]
            for n in (5, 10):
                if i + n < len(d):
                    fwd = adjc[i + n, j] / adjc[i, j] - 1
                    fwd = fwd[np.isfinite(fwd)]
                    if len(fwd):
                        tiers.append({"date": date, "tier": tier, "n": n, "mean": float(fwd.mean()),
                                      "down": float((fwd < 0).mean()), "count": len(fwd)})
    return {"days": pd.DataFrame(days), "picks": pd.DataFrame(picks), "tiers": pd.DataFrame(tiers)}


def trade_stats(t: pd.DataFrame, risk_pct: float) -> dict[str, Any]:
    """Stats of resolved picks (one cost model). R = net profit per share over the planned risk per share."""
    if t.empty:
        return {"listed": 0, "trades": 0}
    f = t[t["filled"]].sort_values("date")
    out: dict[str, Any] = {"listed": len(t), "trades": len(f), "unfilled": int(len(t) - len(f))}
    if f.empty:
        return out
    r = f["r"].to_numpy(dtype=float)
    r = r[np.isfinite(r)]
    wins, losses = r[r > 0].sum(), -r[r < 0].sum()
    eq = np.concatenate([[1.0], np.cumprod(1 + r * risk_pct / 100)])
    mc = monte_carlo(pd.Series(r), risk_pct) if len(r) >= 30 else {}
    out.update({
        "win_rate": float((f["ret"] > 0).mean()), "avg_ret_pct": float(100 * f["ret"].mean()),
        "median_ret_pct": float(100 * f["ret"].median()), "expectancy_r": float(r.mean()),
        "profit_factor": float(wins / losses) if losses > 0 else None,
        "max_drawdown_pct": float(max_drawdown_pct(eq)), "median_days": float(f["days"].median()),
        "exits": {k: float(v) for k, v in f["why"].value_counts(normalize=True).items()},
        "by_year": {str(y): {"trades": len(g), "win_rate": float((g["ret"] > 0).mean()),
                             "expectancy_r": float(g["r"].mean())} for y, g in f.groupby(f["date"].dt.year)},
        "mc_dd95_pct": mc.get("dd95_pct"),
    })
    return out


def _period(df: pd.DataFrame, lo: str | None, hi: str | None) -> pd.DataFrame:
    if df.empty:
        return df
    m = pd.Series(True, index=df.index)
    if lo:
        m &= df["date"] >= pd.Timestamp(lo)
    if hi:
        m &= df["date"] <= pd.Timestamp(hi)
    return df[m]


def summarise(res: dict[str, Any], lo: str | None, hi: str | None, risk_pct: float) -> dict[str, Any]:
    days = _period(res["days"], lo, hi)
    days = days[days["resolved"]] if len(days) else days
    out: dict[str, Any] = {"from": lo, "to": hi, "sessions": len(days)}
    if len(days):
        night = days[days["fresh"] & (days["spx"].abs() >= 0.0025)]
        out["direction"] = {
            "up_rate": float(days["up"].mean()),
            "always_up_accuracy": float(max(days["up"].mean(), 1 - days["up"].mean())),
            "follow_us_night": {"sessions": len(night),
                                "accuracy": float(((night["spx"] > 0) == night["up"]).mean()) if len(night) else None},
            "median_abs_move_pct": float(100 * days["move"].abs().median()),
        }
        rng = {}
        for b in sorted({c[3:] if c.startswith("low") else c[4:] for c in days.columns if c[:3] in ("low", "hig")}):
            lo_ok, hi_ok = days[f"low{b}"].dropna().astype(bool), days[f"high{b}"].dropna().astype(bool)
            both = (days[f"low{b}"].astype("boolean") & days[f"high{b}"].astype("boolean")).dropna()
            rng[b] = {"target": float(int(b.split("_")[0]) / 100), "sessions": len(both), "low_held": float(lo_ok.mean()),
                      "high_held": float(hi_ok.mean()), "both_held": float(both.mean())}
        out["range"] = rng
    pk = _period(res["picks"], lo, hi)
    out["picks"] = {}
    for kind in ("intraday", "swing"):
        out["picks"][kind] = {m: trade_stats(pk[(pk["kind"] == kind) & (pk["cost"] == m)], risk_pct)
                              for m in COSTS} if len(pk) else {}
    tr = _period(res["tiers"], lo, hi)
    out["tiers"] = {}
    if len(tr):
        for (tier, n), g in tr.groupby(["tier", "n"]):
            w = g["count"].to_numpy(dtype=float)
            out["tiers"].setdefault(tier, {})[f"fwd{n}"] = {
                "mean_pct": float(100 * np.average(g["mean"], weights=w)),
                "down_rate": float(np.average(g["down"], weights=w)), "stock_days": int(w.sum())}
    return out


def gates(oos: dict[str, Any], is_: dict[str, Any], limits: dict[str, Any]) -> dict[str, Any]:
    """config/risk.yaml → backtest_gates for one pick kind, on the out-of-sample base-cost trades."""
    b, d, i = oos.get("base") or {}, oos.get("double") or {}, (is_.get("base") or {})
    e_oos, e_is = b.get("expectancy_r"), i.get("expectancy_r")
    ratio = (e_oos / e_is) if e_oos is not None and e_is and e_is > 0 else None

    def g(value: Any, ok: bool, threshold: Any) -> dict[str, Any]:
        return {"value": value, "threshold": threshold, "pass": bool(ok)}

    pf, dd, mc = b.get("profit_factor"), b.get("max_drawdown_pct"), b.get("mc_dd95_pct")
    return {
        "min_trades": g(b.get("trades", 0), b.get("trades", 0) >= limits["min_trades"], limits["min_trades"]),
        "min_profit_factor": g(pf, pf is not None and pf >= limits["min_profit_factor"], limits["min_profit_factor"]),
        "max_drawdown_pct": g(dd, dd is not None and dd <= limits["max_drawdown_pct"], limits["max_drawdown_pct"]),
        "min_expectancy_r": g(e_oos, e_oos is not None and e_oos >= limits["min_expectancy_r"],
                              limits["min_expectancy_r"]),
        "min_oos_to_is_ratio": g(ratio, ratio is not None and ratio >= limits["min_oos_to_is_ratio"],
                                 limits["min_oos_to_is_ratio"]),
        "must_survive_2x_costs": g(d.get("expectancy_r"), (d.get("expectancy_r") or -1) > 0, "> 0"),
        "monte_carlo_dd95_max_pct": g(mc, mc is not None and mc <= limits["monte_carlo_dd95_max_pct"],
                                      limits["monte_carlo_dd95_max_pct"]),
    }


def compare(ctx: B.Context, kinds: dict[str, list[str]], start: str = IS_START, end: str = IS_END,
            risk_pct: float = 1.0) -> list[dict[str, Any]]:
    """In-sample only: every ranking family for each pick kind, so one can be chosen before the out-of-sample run."""
    rows = []
    for kind, names in kinds.items():
        for name in names:
            res = run(ctx, start, end, scores={kind: name})
            pk = res["picks"]
            for m in COSTS:
                s = trade_stats(pk[(pk["kind"] == kind) & (pk["cost"] == m)], risk_pct) if len(pk) else {}
                rows.append({"kind": kind, "score": name, "cost": m, **{k: s.get(k) for k in (
                    "trades", "win_rate", "avg_ret_pct", "expectancy_r", "profit_factor", "median_days")},
                    "by_year": {y: round(v["expectancy_r"], 3) for y, v in (s.get("by_year") or {}).items()}})
    return rows


def full(ctx: B.Context | None = None, write: bool = True) -> dict[str, Any]:
    """The whole test: in-sample and out-of-sample summaries, gates per pick kind, saved for the brief's scorecard."""
    ctx = ctx or B.Context.load()
    limits = yaml.safe_load((ROOT / "config" / "risk.yaml").read_text(encoding="utf-8"))
    risk_pct = float(limits["account"]["risk_per_trade_pct"])
    res = run(ctx, IS_START, None)
    is_ = summarise(res, IS_START, IS_END, risk_pct)
    oos_start = str((pd.Timestamp(IS_END) + pd.Timedelta(days=1)).date())
    oos = summarise(res, oos_start, str(ctx.dates[-1].date()), risk_pct)
    g = {k: gates(oos["picks"].get(k) or {}, is_["picks"].get(k) or {}, limits["backtest_gates"])
         for k in ("intraday", "swing")}
    passed = {k: all(x["pass"] for x in v.values()) for k, v in g.items()}
    pk = res["picks"]
    last = pk[pk["cost"] == "base"].sort_values("date").tail(40) if len(pk) else pk
    out = {
        "built_at": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ"),
        "data": {"first": str(ctx.dates[0].date()), "last": str(ctx.dates[-1].date()),
                 "source": "IDX daily summaries (www.idx.id)" if "fbuy" in ctx.p else "Yahoo Finance daily bars",
                 "stocks": int(ctx.p["close"].shape[1])},
        "rules": {"picks": ctx.cfg["picks"], "in_sample": [IS_START, IS_END], "out_of_sample_from": oos_start,
                  "costs": {"buy_pct": ctx.idx_cfg["fees"]["buy_pct"], "sell_pct": ctx.idx_cfg["fees"]["sell_pct"],
                            "slippage_ticks": ctx.idx_cfg.get("slippage_ticks", 1)}},
        "in_sample": is_, "out_of_sample": oos, "gates": g, "gates_passed": bool(passed and all(passed.values())),
        "gates_passed_by_kind": passed,
        # what the brief shows beside each pick: the out-of-sample record of that kind of pick
        "picks": {k: {"all": (oos["picks"].get(k) or {}).get("base") or {},
                      "in_sample": (is_["picks"].get(k) or {}).get("base") or {}} for k in ("intraday", "swing")},
        "recent": [{"date": str(x.date.date()), "kind": x.kind, "ticker": x.ticker, "filled": bool(x.filled),
                    "why": x.why, "ret_pct": None if not x.filled else float(100 * x.ret),
                    "r": None if not x.filled else float(x.r)} for x in last.itertuples()],
    }
    out = sanitize(out)
    if write:
        B.BRIEFS.mkdir(parents=True, exist_ok=True)
        (B.BRIEFS / "backtest.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    return out
