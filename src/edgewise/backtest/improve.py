"""Strategy improver: search a spec's `params:` grid on in-sample data only, then try to break the winner.

    edgewise improve strategies/x.yaml [--symbol] [--tf] [--start] [--end] [--oos 0.3] [--folds 4] [--max-combos 48]

1. Grid search on the in-sample part (first 1 − oos of the bars). Score = in-sample expectancy (R) when a combo has
   enough trades; the pick is the combo with the best *plateau* score (its own score averaged with its grid
   neighbours), so a lone spike surrounded by losers is not chosen.
2. The pick runs through the normal backtest (service.run_backtest): out-of-sample stats, 2x costs, risk.yaml gates,
   vault report.
3. Walk-forward: anchored folds; each fold re-tunes on everything before it and is scored on the fold itself.
4. Monte Carlo: the out-of-sample trades are resampled 2,000 times; the 95th-percentile max drawdown is compared to
   risk.yaml → backtest_gates.monte_carlo_dd95_max_pct.
Nothing here edits the strategy file. The report says which settings won and whether they survived.
"""

from __future__ import annotations

import itertools
import math
import random
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from edgewise.backtest import engine, service
from edgewise.backtest.montecarlo import monte_carlo
from edgewise.strategies.spec import load_spec, spec_params

ROOT = Path(__file__).resolve().parents[3]
VAULT = ROOT / "vault" / "40-Backtests"


def _combos(params: dict[str, dict[str, Any]], max_combos: int, seed: int = 7) -> list[dict[str, Any]]:
    names = list(params)
    grid = [dict(zip(names, vals, strict=True)) for vals in itertools.product(*(params[n]["grid"] for n in names))]
    if len(grid) > max_combos:
        grid = random.Random(seed).sample(grid, max_combos)
    return grid


def _score(path: Path, combo: dict[str, Any], df: pd.DataFrame, symbol: str, min_trades: int) -> tuple[float, int]:
    spec = load_spec(path, combo)
    res = engine.run(spec, df, symbol)
    n = len(res.trades)
    if n < min_trades:
        return -math.inf, n
    return float(res.trades["r"].mean()), n


def _plateau(params: dict[str, dict[str, Any]], scored: list[dict[str, Any]]) -> None:
    """Add 'plateau' = mean score of the combo and its neighbours (one grid step away in one parameter)."""
    pos = {n: {v: i for i, v in enumerate(params[n]["grid"])} for n in params}
    by_key = {tuple(pos[n][c["combo"][n]] for n in params): c for c in scored}
    for key, c in by_key.items():
        vals = [c["score"]]
        for d, _ in enumerate(key):
            for step in (-1, 1):
                nb = by_key.get(key[:d] + (key[d] + step,) + key[d + 1:])
                if nb is not None:
                    vals.append(nb["score"])
        finite = [v for v in vals if math.isfinite(v)]
        c["plateau"] = float(np.mean(finite)) if len(finite) == len(vals) else -math.inf


def search(path: Path, df: pd.DataFrame, symbol: str, max_combos: int, min_trades: int) -> list[dict[str, Any]]:
    params = spec_params(yaml.safe_load(path.read_text(encoding="utf-8")) or {})
    if not params:
        raise ValueError(f"{path.name} has no params: block, so there is nothing to tune.")
    scored = []
    for combo in _combos(params, max_combos):
        s, n = _score(path, combo, df, symbol, min_trades)
        scored.append({"combo": combo, "score": s, "trades": n})
    _plateau(params, scored)
    return sorted(scored, key=lambda c: (c["plateau"], c["score"]), reverse=True)


def walk_forward(path: Path, df: pd.DataFrame, symbol: str, folds: int, max_combos: int,
                 min_trades: int) -> list[dict[str, Any]]:
    """Anchored: the data is cut into folds + 1 chunks; fold i tunes on chunks 0..i-1 and is scored on chunk i
    (indicators warm up on the earlier data, only trades entered inside the fold count)."""
    edges = np.linspace(0, len(df), folds + 2).astype(int)
    out = []
    for i in range(1, folds + 1):
        train, upto = df.iloc[: edges[i]], df.iloc[: edges[i + 1]]
        ranked = search(path, train, symbol, max_combos, max(10, min_trades // 2))
        best = ranked[0] if ranked and math.isfinite(ranked[0]["plateau"]) else None
        row = {"fold": i, "test_from": df.index[edges[i]], "test_to": df.index[edges[i + 1] - 1],
               "params": best["combo"] if best else None, "trades": 0, "expectancy_r": None}
        if best:
            res = engine.run(load_spec(path, best["combo"]), upto, symbol)
            t = res.trades[res.trades["entry_time"] >= df.index[edges[i]]]
            row.update(trades=len(t), expectancy_r=float(t["r"].mean()) if len(t) else None)
        out.append(row)
    return out


def improve(path: str | Path, symbol: str | None = None, tf: str | None = None, start: str | None = None,
            end: str | None = None, oos: float = 0.3, folds: int = 4, max_combos: int = 48,
            min_trades: int = 30) -> dict[str, Any]:
    path = Path(path).resolve()
    base = load_spec(path)
    symbol, df = service.load_data(base, symbol, tf, start, end)
    cut = int(len(df) * (1 - oos))
    ranked = search(path, df.iloc[:cut], symbol, max_combos, min_trades)
    best = ranked[0] if ranked and math.isfinite(ranked[0]["plateau"]) else None
    if best is None:
        report = _write(path, base, symbol, ranked, None, [], {}, oos, note="No combo had enough in-sample trades.")
        return {"ranked": ranked, "best": None, "report": report}
    spec = load_spec(path, best["combo"])
    spec.timeframe = base.timeframe
    spec.name = f"{spec.name} (tuned)"  # its own vault report; the baseline report stays as it is
    run = service.run_backtest(spec, symbol, df, oos, write_report=True)
    wf = walk_forward(path, df, symbol, folds, max(12, max_combos // 2), min_trades)
    t = run["result"].trades
    oos_r = t[t["entry_time"] >= run["cut"]]["r"] if run["cut"] is not None else t["r"].iloc[0:0]
    gates_cfg = (yaml.safe_load((ROOT / "config" / "risk.yaml").read_text(encoding="utf-8")) or {}).get("backtest_gates", {})
    mc = monte_carlo(oos_r, float(spec.risk.get("risk_per_trade_pct", 1.0)))
    mc["dd95_max_pct"] = float(gates_cfg.get("monte_carlo_dd95_max_pct", 35))
    mc["pass"] = bool(math.isfinite(mc["dd95_pct"]) and mc["dd95_pct"] <= mc["dd95_max_pct"])
    report = _write(path, spec, symbol, ranked, run, wf, mc, oos)
    return {"ranked": ranked, "best": best, "run": run, "walk_forward": wf, "monte_carlo": mc, "report": report}


def _fmt(v: Any, nd: int = 2) -> str:
    if v is None or (isinstance(v, float) and not math.isfinite(v)):
        return "–"
    return f"{v:.{nd}f}" if isinstance(v, float) else str(v)


def _write(path: Path, spec: Any, symbol: str, ranked: list[dict[str, Any]], run: dict[str, Any] | None,
           wf: list[dict[str, Any]], mc: dict[str, Any], oos: float, note: str = "") -> Path:
    VAULT.mkdir(parents=True, exist_ok=True)
    day = datetime.now(UTC).strftime("%Y-%m-%d")
    out = VAULT / f"{day} {spec.name} {symbol.replace(':', '-')} {spec.timeframe} improve.md"
    wf_pos = sum(1 for r in wf if (r["expectancy_r"] or 0) > 0)
    gates_ok = bool(run) and all(g["pass"] for g in run["gates"].values())
    verdict = ("forward-test candidate" if gates_ok and mc.get("pass") and wf and wf_pos >= math.ceil(len(wf) * 0.75)
               else "not proven" if run else "no result")
    lines = ["---", "type: improve", f"strategy: {spec.name}", f"spec: {path.relative_to(ROOT)}", f"symbol: {symbol}",
             f"timeframe: {spec.timeframe}", f"date: {day}", f"verdict: {verdict}", "tags: [backtest, improve]", "---",
             f"# Improve: {spec.name} · {symbol} · {spec.timeframe}", "",
             (f"**Verdict: {verdict}.** Search ran on the first {int((1 - oos) * 100)}% of bars only; everything below the "
              "search table is judged on data the search never saw."), ""]
    if note:
        lines += [note, ""]
    lines += ["## Search (in-sample)", "", "| Rank | Params | IS expectancy (R) | Plateau (R) | IS trades |", "|---|---|---|---|---|"]
    for i, c in enumerate(ranked[:8], 1):
        lines.append(f"| {i} | `{c['combo']}` | {_fmt(c['score'])} | {_fmt(c['plateau'])} | {c['trades']} |")
    if run:
        s = run["stats"]
        lines += ["", f"## Chosen settings: `{ranked[0]['combo']}`", "",
                  "| | In-sample | Out-of-sample | 2x costs |", "|---|---|---|---|"]
        for key, label in (("trades", "Trades"), ("win_rate_pct", "Win rate %"), ("expectancy_r", "Expectancy (R)"),
                           ("profit_factor", "Profit factor"), ("max_drawdown_pct", "Max drawdown %")):
            lines.append(f"| {label} | {_fmt(s['is'].get(key))} | {_fmt(s['oos'].get(key))} | {_fmt(s['x2'].get(key))} |")
        lines += ["", "Gates (out-of-sample, config/risk.yaml): " + ", ".join(
            f"{k} {'✓' if v['pass'] else '✗'}" for k, v in run["gates"].items()) + f". Engine verdict: **{run['verdict'].upper()}**.",
            f"Backtest report: [[{Path(run['paths']['note']).stem}]]" if run.get("paths") else ""]
    if wf:
        lines += ["", "## Walk-forward (anchored, re-tuned each fold)", "", "| Fold | Test window | Params | Trades | Expectancy (R) |",
                  "|---|---|---|---|---|"]
        for r in wf:
            lines.append(f"| {r['fold']} | {r['test_from']:%Y-%m-%d} → {r['test_to']:%Y-%m-%d} | `{r['params']}` | {r['trades']} | "
                         f"{_fmt(r['expectancy_r'])} |")
        lines.append(f"\n{wf_pos} of {len(wf)} folds positive.")
    if mc:
        lines += ["", "## Monte Carlo (out-of-sample trades resampled 2,000×)", "",
                  (f"Median max drawdown {_fmt(mc['dd50_pct'], 1)}%, 95th percentile {_fmt(mc['dd95_pct'], 1)}% "
                   f"(limit {_fmt(mc['dd95_max_pct'], 0)}%: {'pass' if mc['pass'] else 'fail'}); "
                   f"{_fmt(mc['p_loss_pct'], 1)}% of runs end below the start.")]
    lines += ["", ("Costs: market fees and slippage from config/markets.yaml. Crypto funding is not modelled: shorts on "
                   "perpetuals look slightly better here than they would trade."), ""]
    out.write_text("\n".join(line for line in lines if line is not None) + "\n", encoding="utf-8")
    return out
