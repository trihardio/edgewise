"""Letter grades (A to F) for strategies backtested on real data.

A saved result is graded from its own `gates` (thresholds come from config/risk.yaml when the test ran)
and its out-of-sample stats. Synthetic results are never graded. The rules are written out in
`write_note` (vault/40-Backtests/Strategy Grades.md). A grade ranks strategies; it is not proof of an edge.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from lemma.core import memo

ROOT = Path(__file__).resolve().parents[3]
NOTE = ROOT / "vault" / "40-Backtests" / "Strategy Grades.md"
LETTERS = "ABCDEF"  # best first
THIN_TRADES = 30  # fewer out-of-sample trades than this caps a grade at D
CRITICAL = ("must_survive_2x_costs", "min_expectancy_r")  # one failure here is D, not C
# Rassam's minimum net gain for a winning trade, by kind (memory: intraday 3-5%, swing 10-15%; a bagger doubles).
# An average win under it caps the grade at B: the strategy may be positive but its wins are not worth the trade.
MIN_WIN_PCT = {"swing": 10.0, "intraday": 3.0, "bagger": 100.0}
TOP_TRADES = 3       # single test: the result must stay positive without its best 3 out-of-sample trades, else C at most
MIN_BREADTH = 50.0   # old stock-batch rule (half the stocks positive, median stock > 0); used only without saved trades
# Stock batch, 2026-11-28 (D-093): on IDX most stocks trade once out of sample, so "half the stocks positive" was the
# win rate under another name. A batch is carried by a few stocks when (a) resampling whole stocks puts the pooled
# expectancy at or below 0R in more than 5% of draws, or (b) it is at or below 0R without its best 5% of stocks.
TOP_STOCKS = 0.05    # share of stocks (by summed out-of-sample R) left out in test (b), at least TOP_TRADES stocks
DRAWS = 2000         # stock-clustered bootstrap draws for test (a); fixed seed so a grade does not flicker

_WHY = {
    "min_trades": lambda v, t: f"Only {v:g} out-of-sample trades; the gate needs {t:g}",
    "min_profit_factor": lambda v, t: f"Out-of-sample profit factor {v:g} is below the {t:g} gate",
    "max_drawdown_pct": lambda v, t: f"Out-of-sample max drawdown {v:g}% is worse than the {t:g}% limit",
    "min_expectancy_r": lambda v, t: f"Out-of-sample expectancy {v:g}R is below the {t:g}R gate",
    "min_oos_to_is_ratio": lambda v, t: f"Out-of-sample expectancy is only {v:g} of in-sample; the gate needs {t:g}",
    "must_survive_2x_costs": lambda v, t: f"Expectancy at 2x costs is {v:g}R; it must stay above zero",
}


def _ramp(x: float, lo: float, hi: float) -> float:
    """0 at lo, 1 at hi, linear in between. lo > hi gives a falling ramp."""
    return min(1.0, max(0.0, (x - lo) / (hi - lo)))


def is_synthetic(full: dict[str, Any]) -> bool:
    return bool(full.get("synthetic")) or str(full.get("symbol") or "").upper().startswith("SYNTH:")


def _oos_trades(full: dict[str, Any]) -> list[dict[str, Any]]:
    cut = full.get("cut")
    return [t for t in full.get("trades") or [] if cut is None or (t.get("entry_time") or 0) >= cut]


def robustness(full: dict[str, Any], kind: str) -> dict[str, Any]:
    """How the result holds up beyond its average: for a stock batch, how many stocks work and the median stock; for a
    single test, whether it stays positive without its best trades. Also the average winning trade in % against
    Rassam's minimum for the kind. `share` (0 to 1) feeds the score; `cap` is the best grade it allows."""
    out: dict[str, Any] = {"cap": "A", "share": None, "why": [], "avg_win_pct": None, "min_win_pct": MIN_WIN_PCT[kind]}
    if full.get("batch") and full.get("stock_r"):
        out["avg_win_pct"] = (full.get("summary") or {}).get("pooled_avg_win_pct")
        c = clustered(full["stock_r"])
        out |= {"p05_r": c["p05_r"], "without_top_r": c["without_top_r"]}
        # stocks bought in the same month share one market, so whole months are resampled as well
        by_month = clustered(full["month_r"]) if full.get("month_r") else None
        if kind != "bagger" and by_month and by_month["p05_r"] <= 0:
            out["cap"] = "C"
            out["why"].append(f"Carried by a few months: resampling whole entry months ({len(full['month_r'])} of them) gives "
                              f"{by_month['p05_r']:+.2f}R at the 5th percentile; it must stay above 0R")
        if c["exp_r"] > 0:
            out["share"] = _ramp(c["without_top_r"] / c["exp_r"], 0, 0.7)
        if kind != "bagger" and (c["p05_r"] <= 0 or c["without_top_r"] <= 0):
            out["cap"] = "C"
            out["why"].append(f"Carried by a few stocks: resampling whole stocks gives {c['p05_r']:+.2f}R at the 5th "
                              f"percentile and the {c['dropped']} best stocks left out give {c['without_top_r']:+.2f}R; "
                              f"both must stay above 0R")
    elif full.get("batch"):
        s = full.get("summary") or {}
        pos, med = s.get("positive_share_pct"), s.get("median_expectancy_r")
        out["avg_win_pct"] = s.get("pooled_avg_win_pct")
        if pos is not None:
            out["share"] = _ramp(pos, 30, 70)
            if kind != "bagger" and (pos < MIN_BREADTH or (med is not None and med <= 0)):
                out["cap"] = "C"
                out["why"].append(f"Carried by a few stocks: {pos:g}% of the stocks with trades are positive and the "
                                  f"median stock is {med:+.2f}R, so the pooled result does not describe a typical stock")
    else:
        t = _oos_trades(full)
        rs = sorted((float(x.get("r") or 0) for x in t), reverse=True)
        if len(rs) > TOP_TRADES:
            total, rest = sum(rs), sum(rs[TOP_TRADES:])
            out["share"] = _ramp(rest / total, 0, 0.7) if total > 0 else 0.0
            if kind != "bagger" and total > 0 and rest <= 0:
                out["cap"] = "C"
                out["why"].append(f"Depends on its best {TOP_TRADES} trades: without them the other {len(rs) - TOP_TRADES} "
                                  f"out-of-sample trades net {rest:+.1f}R")
        wins = [100 * x["pnl"] / abs(x["entry"] * x["qty"]) for x in t
                if (x.get("pnl") or 0) > 0 and x.get("entry") and x.get("qty")]
        out["avg_win_pct"] = sum(wins) / len(wins) if wins else None
    w = out["avg_win_pct"]
    if w is not None and w < out["min_win_pct"]:
        if out["cap"] == "A":
            out["cap"] = "B"
        out["why"].append(f"The average winning trade is +{w:.1f}% net, under your +{out['min_win_pct']:g}% minimum for "
                          f"a {kind} trade")
    return out


def clustered(stock_r: dict[str, list[float]], draws: int = DRAWS, seed: int = 0) -> dict[str, Any]:
    """Pooled out-of-sample expectancy (R per trade) of a stock batch, its 5th percentile when whole stocks are
    resampled with replacement, and its value without the best TOP_STOCKS of stocks by summed R."""
    import numpy as np

    rs = [list(v) for v in stock_r.values() if v]
    sums, counts = np.array([sum(v) for v in rs]), np.array([len(v) for v in rs])
    if not len(rs):
        return {"exp_r": 0.0, "p05_r": 0.0, "without_top_r": 0.0, "dropped": 0}
    pick = np.random.default_rng(seed).integers(0, len(rs), size=(draws, len(rs)))
    boot = sums[pick].sum(axis=1) / counts[pick].sum(axis=1)
    k = min(len(rs) - 1, max(TOP_TRADES, round(TOP_STOCKS * len(rs))))
    keep = np.argsort(sums)[:len(rs) - k]
    return {"exp_r": float(sums.sum() / counts.sum()), "p05_r": round(float(np.percentile(boot, 5)), 3),
            "without_top_r": round(float(sums[keep].sum() / max(1, counts[keep].sum())), 3), "dropped": k}


def _kind_of(full: dict[str, Any]) -> str:
    from lemma.strategies.spec import trade_kind

    if full.get("batch") and full.get("mode") in MIN_WIN_PCT:
        return full["mode"]
    try:
        raw = yaml.safe_load((ROOT / str(full.get("spec") or "")).read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError, IsADirectoryError):
        raw = {}
    return trade_kind(raw if isinstance(raw, dict) else {}, full.get("tf"))


def grade_result(full: dict[str, Any], kind: str | None = None) -> dict[str, Any]:
    """Grade one saved result (the JSON from `service.full_result`, or a stock batch from `batch_results`).
    `kind` (swing, intraday, bagger) sets the winning-trade minimum; by default it is read from the result."""
    gates = full.get("gates") or {}
    stats = full.get("stats") or {}
    oos, x2 = stats.get("oos") or {}, stats.get("x2") or {}
    ex, trades = oos.get("expectancy_r") or 0, oos.get("trades") or 0
    failed = [k for k, g in gates.items() if not g.get("pass")]
    need = (gates.get("min_trades") or {}).get("threshold") or 100  # fallback only if the gate is missing
    kind = kind or _kind_of(full)
    rob = robustness(full, kind)
    # robustness takes 15 points: breadth of stocks (batch) or the share of R left without the best trades (single);
    # a result without enough trades to say gets half
    score = round(
        25 * _ramp(ex, 0, 0.5) + 15 * _ramp(oos.get("profit_factor") or 0, 1, 2)
        + 15 * _ramp(abs(oos.get("max_drawdown_pct") or 0), 40, 10)
        + 10 * _ramp((gates.get("min_oos_to_is_ratio") or {}).get("value") or 0, 0, 1)
        + 10 * _ramp(x2.get("expectancy_r") or 0, 0, 0.15) + 10 * _ramp(trades, 0, need)
        + 15 * (0.5 if rob["share"] is None else rob["share"]), 1)

    thin = trades < THIN_TRADES
    reasons: list[str] = []
    if not gates:
        grade = "F"
        reasons.append("No gate results are saved for this test")
    elif ex <= 0 or full.get("verdict") == "reject":
        grade = "F"
        if ex <= 0:
            reasons.append(f"Out-of-sample expectancy {ex:.2f}R is not positive")
        if full.get("verdict") == "reject":
            reasons.append("The backtest verdict is reject")
    elif len(failed) >= 2:
        grade = "D"
    elif failed:
        grade = "D" if failed[0] in CRITICAL else "C"
        if grade == "D":
            reasons.append("The one failed gate is 2x-cost survival or expectancy, which caps the grade at D")
    else:
        grade = "A" if score >= 80 else "B"
        reasons.append(f"All {len(gates)} gates pass" + (f" and the score is {score:g}" if grade == "A"
                                                          else f", but the score {score:g} is under 80 for an A"))
    if LETTERS.index(grade) < LETTERS.index(rob["cap"]):
        reasons.insert(0, f"Capped at {rob['cap']}: {rob['why'][0][0].lower()}{rob['why'][0][1:]}")
        grade = rob["cap"]
        reasons += rob["why"][1:]
    else:
        reasons += rob["why"]
    if thin:
        capped = grade in "ABC"
        if capped:
            grade = "D"
        reasons.insert(0, f"Only {trades:g} out-of-sample trades; under {THIN_TRADES} is too thin to trust"
                          + (", so the grade is capped at D" if capped else ""))
    if full.get("stale"):
        reasons.append(f"Out of date: {full['stale']}. Run the batch again")
    for k in failed:
        if (k == "min_trades" and thin) or (k == "min_expectancy_r" and ex <= 0):
            continue  # already said above
        g = gates[k]
        is_ex = (stats.get("is") or {}).get("expectancy_r") or 0
        if k == "min_oos_to_is_ratio" and is_ex <= 0:  # the engine scores the ratio 0 when in-sample is not positive
            reasons.append(f"In-sample expectancy {is_ex:.2f}R is not positive, so the out-of-sample to in-sample ratio cannot pass")
            continue
        why = _WHY.get(k)
        reasons.append(why(g.get("value") or 0, g.get("threshold") or 0) if why else f"Gate {k} failed")
    return {"grade": grade, "score": score, "reasons": reasons, "thin": thin, "kind": kind,
            "avg_win_pct": None if rob["avg_win_pct"] is None else round(rob["avg_win_pct"], 2),
            "gates_passed": len(gates) - len(failed), "gates_total": len(gates)}


def _load() -> list[dict[str, Any]]:
    from lemma.backtest.service import API_RESULTS  # late: service imports this module

    out = []
    for p in sorted(API_RESULTS.glob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue  # one unreadable file must not hide the rest
        if isinstance(d, dict):
            out.append(d)
    return out + batch_results()


def batch_results() -> list[dict[str, Any]]:
    """Finished stock batches (IDX, NASDAQ) as gradeable results: the pooled out-of-sample gates are the same six a
    single backtest has. Left out: a hand-picked ("custom") list, which is selection and not a test, and jobs saved
    before the pooled gates existed. A rerun of the same universe, mode and filter replaces the older run."""
    from lemma.backtest.batch import BATCH_DIR  # late: batch imports the engine

    newest: dict[tuple[Any, ...], dict[str, Any]] = {}
    for p in sorted(BATCH_DIR.glob("*.json")):
        try:
            j = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(j, dict):
            continue
        d = j.get("detail") or {}
        if j.get("status") != "done" or not d.get("gates") or j.get("universe") == "custom":
            continue
        key = (j.get("spec"), j.get("universe"), j.get("mode"), j.get("filter") or "none")
        if key not in newest or (j.get("started") or 0) > (newest[key].get("started") or 0):
            newest[key] = j
    out = []
    for j in newest.values():
        d, clean = j["detail"], (j.get("filter") or "none") != "none"
        st = d.get("stats") or {}
        out.append({"id": j["job_id"], "spec": j["spec"], "name": j.get("name") or "", "tf": j.get("tf"),
                    "symbol": f"{j['universe']} · {j.get('done') or 0} stocks" + (", junk filter" if clean else ""),
                    "gates": d["gates"], "verdict": d.get("verdict"), "batch": True, "stocks": j.get("done") or 0,
                    "mode": j.get("mode"), "summary": j.get("summary") or {}, "stock_r": _stock_r(j["job_id"]),
                    "month_r": _stock_r(j["job_id"], month=True), "stale": _stale(j),
                    "stats": {"is": st.get("is") or {}, "oos": st.get("oos") or {},
                              "x2": {"expectancy_r": st.get("x2_expectancy_r")}}})
    return out


def rules_key(spec: Any) -> str:
    """A short hash of what decides the trades, so a grade can tell that the YAML's rules moved after its test."""
    parts = [spec.indicators, spec.long, spec.short, spec.exit, (spec.raw or {}).get("entry")]
    return hashlib.md5(repr(parts).encode()).hexdigest()[:12]


def _stale(j: dict[str, Any]) -> str | None:
    """Why a saved batch no longer describes the strategy as it would be tested today, or None."""
    from lemma.backtest.batch import MODES, stock_spec
    from lemma.backtest.engine import Costs
    from lemma.strategies.spec import load_spec

    sym = next((r.get("symbol") for r in j.get("rows") or []), None)
    if not sym or not isinstance(j.get("costs"), dict):
        return None
    try:
        spec = load_spec(ROOT / j["spec"])
        now = asdict(Costs.from_spec(stock_spec(spec, j["mode"], sym, None)))
    except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError):
        return None
    old = [k for k, v in now.items() if float(j["costs"].get(k) or 0) != float(v)]
    why = ["costs changed since (" + ", ".join(old) + ")"] if old else []
    if j.get("rules") and j["rules"] != rules_key(spec):
        why.append("the rules changed since")
    limits, own = MODES.get(j["mode"], {}), spec.exit.get("time_stop_bars")
    if any(j.get(k) != limits.get(k) for k in ("cap_days", "soft_days")) \
            and (not own or any(r.get("time_stop_bars") not in (None, own) for r in j.get("rows") or [])):  # own shorter stop: same
        why.append("the holding limits changed since")
    return " and ".join(why) or None


def _stock_r(job_id: str, month: bool = False) -> dict[str, list[float]]:
    """A batch's out-of-sample R values by stock, or by entry month, from its saved trades ({} for jobs saved without them)."""
    from lemma.backtest.batch import get_trades

    out: dict[str, list[float]] = {}
    for t in (get_trades(job_id) or {}).get("trades") or []:
        if t.get("r") is not None:
            k = f"{datetime.fromtimestamp(t['entry_time'], UTC):%Y-%m}" if month else t["symbol"]
            out.setdefault(k, []).append(float(t["r"]))
    return out


def _market(spec: str) -> str | None:
    try:
        return (yaml.safe_load((ROOT / spec).read_text(encoding="utf-8")) or {}).get("market")
    except (OSError, yaml.YAMLError, AttributeError):
        return None


def kept_grades() -> list[dict[str, Any]]:
    """`strategy_grades()`, computed again only when a result, a strategy or a setting changed on disk (4 s each time
    before). Shared between callers: read it, never change it."""
    from lemma.backtest.batch import BATCH_DIR
    from lemma.backtest.service import API_RESULTS
    from lemma.strategies.editor import TRASH

    files = memo.stamp((API_RESULTS, "*.json"), (BATCH_DIR, "*.json"), (ROOT / "strategies", "**/*.yaml"),
                       (ROOT / "config", "markets.yaml"), (ROOT / "config", "risk.yaml"), (TRASH, "*"))
    return memo.kept("grade-rows", files, strategy_grades)


def strategy_grades(results: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """One row per spec file, best first. Grade = best result's grade, capped at B unless the strategy
    grades B or better on at least 2 distinct symbols (`robust`). Synthetic results are skipped."""
    from lemma.strategies.editor import deleted_specs

    gone = deleted_specs()  # a deleted strategy's saved results stay on disk as evidence but no longer rank
    by_spec: dict[str, list[tuple[dict[str, Any], dict[str, Any]]]] = {}
    for d in _load() if results is None else results:
        if not is_synthetic(d) and d.get("spec") not in gone:
            by_spec.setdefault(d.get("spec") or "", []).append((d, grade_result(d)))
    out = []
    for spec, pairs in by_spec.items():
        rows = []
        for d, g in pairs:
            oos = (d.get("stats") or {}).get("oos") or {}
            rows.append({"id": d.get("id"), "symbol": d.get("symbol"), "tf": d.get("tf"), "grade": g["grade"],
                         "score": g["score"], "thin": g["thin"], "expectancy_r": oos.get("expectancy_r"),
                         "profit_factor": oos.get("profit_factor"), "trades": oos.get("trades"),
                         "verdict": d.get("verdict"), "reasons": g["reasons"]})
        rows.sort(key=lambda r: (LETTERS.index(r["grade"]), -r["score"], r["id"] or ""))
        best = rows[0]
        # two symbols at B or better, or one stock batch at B or better (its gates pool many stocks already)
        robust = (len({r["symbol"] for r in rows if r["grade"] in "AB"}) >= 2
                  or any(g["grade"] in "AB" and (d.get("stocks") or 0) >= 2 for d, g in pairs))
        out.append({"spec": spec, "slug": Path(spec).stem, "market": _market(spec),
                    "name": min((d.get("name") or "" for d, _ in pairs), key=len).removesuffix(" (tuned)"),
                    "grade": "B" if best["grade"] == "A" and not robust else best["grade"],
                    "score": best["score"], "robust": robust, "results": rows})
    return sorted(out, key=lambda s: (LETTERS.index(s["grade"]), -s["score"], s["slug"]))


def _norm_spec(spec: str) -> str:
    p = Path(spec)
    return p.relative_to(ROOT).as_posix() if p.is_absolute() and p.is_relative_to(ROOT) else p.as_posix()


def _norm_symbol(s: str) -> str:
    return s.replace(":", "-").upper()


def grade_for(spec: str, symbol: str, tf: str, grades: list[dict[str, Any]] | None = None,
              untuned: bool = False) -> dict[str, Any] | None:
    """The grade of the exact test of `spec` on `symbol` and `tf` (`tested_here` True), else the
    strategy-level grade (`tested_here` False, `best_on` names where it did best), else None.
    `untuned`: ignore "(tuned)" runs. Their parameters live only in memory, so a signal computed from the YAML's own
    parameters (the Screener's hunt) must not borrow their grade."""
    spec = _norm_spec(spec)
    strat = next((s for s in (strategy_grades() if grades is None else grades) if s["spec"] == spec), None)
    if strat is None:
        return None
    results = [r for r in strat["results"] if not (untuned and "-tuned__" in (r.get("id") or ""))]
    if not results:
        return None
    here = next((r for r in results if r["tf"] == tf and _norm_symbol(r["symbol"] or "") == _norm_symbol(symbol)), None)
    if here:
        return {"spec": spec, "tested_here": True, "robust": strat["robust"], **here}
    best = results[0]  # strat["results"] is sorted best first
    grade = strat["grade"] if not untuned else ("B" if best["grade"] == "A" and not strat["robust"] else best["grade"])
    return {"spec": spec, "grade": grade, "score": strat["score"] if not untuned else best["score"],
            "robust": strat["robust"], "tested_here": False, "best_on": f"{best['symbol']} {best['tf']}",
            "reasons": best["reasons"]}


def _f(x: Any, nd: int = 2) -> str:
    return "n/a" if x is None else f"{x:.{nd}f}"


_INTRO = """\
Every strategy backtested on real market data gets a letter from A to F. Synthetic tests are left out.
A grade ranks strategies for you and the Screener bot. It does not prove an edge: only the gates in
`config/risk.yaml` plus a forward test do that."""

_RULES = """\
## How grades work

| Grade | Meaning |
|---|---|
| A | Every gate passes, the score is 80 or more, and nothing below caps it |
| B | Every gate passes |
| C | Exactly one gate fails, and it is not 2x-cost survival or expectancy |
| D | Positive out-of-sample expectancy but two or more gates fail, or one of those two gates fails, or fewer than 30 out-of-sample trades |
| F | Out-of-sample expectancy is zero or negative, or the verdict is reject |

**Caps (2026-11-25), so an average cannot hide a weak typical trade:**
- *Carried by a few stocks* (stock batch, rule of 2026-11-28): resampling whole stocks 2,000 times puts the pooled
  out-of-sample expectancy at or below 0R at the 5th percentile, or leaving out the best 5% of stocks (at least 3)
  does. Capped at C. The rule before it (half the stocks positive and a positive median stock) measured the win rate
  on IDX, where most stocks trade once out of sample; it still applies to batches saved without their trades.
- *Depends on its best 3 trades* (single test): the other out-of-sample trades net 0R or less. Capped at C.
- *Wins too small for the kind*: the average winning trade is under Rassam's minimum net gain, +10% for a swing, +3% for
  an intraday trade (held up to 3 weeks), +100% for a bagger. Capped at B.
- A bagger is expected to live on a few huge winners, so the first two caps do not apply to it.
The kind is the strategy's `kind:` (swing, intraday, bagger), else swing on daily or weekly bars and intraday below.

A strategy takes its best result's grade, capped at B unless at least 2 different symbols grade B or better (robust).
A stock batch (IDX or NASDAQ, many stocks at once) counts as one result, graded on its pooled out-of-sample gates;
a batch at B or better is robust by itself. Hand-picked ("custom") stock lists are not graded: choosing the stocks
after seeing results is selection, not a test. A rerun of the same universe replaces the older run.
Tuned runs of the same spec file count as results of that strategy. The score runs 0 to 100 and only orders
strategies inside a letter: out-of-sample expectancy 25 (full at 0.5R), profit factor 15 (1 to 2), drawdown 15
(40% to 10%), out-of-sample to in-sample ratio 10 (0 to 1), expectancy at 2x costs 10 (full at 0.15R), trade count 10
(full at the gate minimum), robustness 15 (stock batch: the pooled expectancy kept without the best 5% of stocks,
0 to 70%; single test: the share of net R left without the best 3 trades, 0 to 70%; half marks when there are too few
trades to say)."""


def target_text(row: dict[str, Any], months: dict[str, list[float]], cfg: dict[str, Any]) -> str:
    """How a result stands against the profit-a-trade target (config/risk.yaml, targets): its average, and in how many
    calendar years. "HIT" needs the average and every counted year."""
    ex, goal = row.get("expectancy_r"), cfg["expectancy_r"]
    if ex is None:
        return "n/a"
    years: dict[str, list[float]] = {}
    for m, r in months.items():
        years.setdefault(m[:4], []).extend(r)
    means = [sum(r) / len(r) for r in years.values() if len(r) >= cfg["min_trades_a_year"]]
    hit = sum(x >= goal for x in means)
    said = f"{hit} of {len(means)} years" if means else "years not saved"
    return f"{'HIT' if ex >= goal and means and hit == len(means) else 'no'}, {said}"


def write_note(grades: list[dict[str, Any]] | None = None) -> Path:
    """(Re)write vault/40-Backtests/Strategy Grades.md. Returns its path."""
    grades = strategy_grades() if grades is None else grades
    passing = [g for g in grades if g["grade"] in "AB"]
    goal = yaml.safe_load((ROOT / "config" / "risk.yaml").read_text(encoding="utf-8"))["targets"]
    notes = ROOT / "vault" / "10-Strategies" / "Strategies"
    verdict = (f"{len(passing)} of {len(grades)} strategies pass every gate on at least one real test." if passing
               else f"None of the {len(grades)} graded strategies passes every gate on real data yet.")
    L = ["---", "type: system", "generated: true", f"generated_at: {datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
         "tags: [system, backtest]", "---", "# Strategy Grades", "",
         "> [!warning] Generated by `python -m lemma grades`. This note is overwritten on every run, so don't edit it.",
         "", _INTRO, "", verdict, "", _RULES, "", "## Ranking", "",
         (f"Target: {goal['expectancy_r']:g}R average net profit a trade, out of sample, in every year with at least "
          f"{goal['min_trades_a_year']} trades (Rassam, D-217). It is a target, not a gate: it changes no grade."), "",
         "| Strategy | Grade | Score | R a trade | 1R target | Robust | Market | Results |", "|---|---|---|---|---|---|---|---|"]
    for g in grades:
        best = g["results"][0]
        L.append(f"| {g['name']} | {g['grade']} | {g['score']:g} | {_f(best['expectancy_r'])} | "
                 f"{target_text(best, _stock_r(best['id'] or '', month=True), goal)} | {'yes' if g['robust'] else 'no'} | "
                 f"{g['market'] or 'n/a'} | {len(g['results'])} |")
    for g in grades:
        robust = "robust" if g["robust"] else "not robust (needs B or better on 2 symbols)"
        L += ["", f"## {g['name']}", "", f"Spec `{g['spec']}`. Grade {g['grade']}, score {g['score']:g}, {robust}."]
        if (notes / f"{g['name']}.md").exists():
            L.append(f"Strategy note: [[{g['name']}]].")
        L += ["", "| Result | Symbol | TF | Grade | Score | OOS trades | OOS expectancy (R) | OOS profit factor | Verdict | Why |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for r in g["results"]:
            why = "; ".join(r["reasons"][:2])
            L.append(f"| {r['id']} | {r['symbol']} | {r['tf']} | {r['grade']} | {r['score']:g} | {r['trades']} | "
                     f"{_f(r['expectancy_r'])} | {_f(r['profit_factor'])} | {r['verdict']} | {why} |")
    NOTE.parent.mkdir(parents=True, exist_ok=True)
    NOTE.write_text("\n".join(L) + "\n", encoding="utf-8")
    return NOTE
