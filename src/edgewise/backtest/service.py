"""One backtest pipeline for the CLI and the API.

Engine run, in-sample / out-of-sample split, 2x cost stress run, gates, verdict, vault report,
and the saved JSON result (`data/results/api/<id>.json`) that the API lists and serves.
"""

from __future__ import annotations

import json
import re
import time
import uuid
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgewise.backtest import engine, metrics, report
from edgewise.backtest.grade import grade_result, is_synthetic
from edgewise.core.jsonsafe import sanitize
from edgewise.data.market import load_ohlcv
from edgewise.strategies.spec import StrategySpec

ROOT = Path(__file__).resolve().parents[3]
API_RESULTS = ROOT / "data" / "results" / "api"
MAX_EQUITY_POINTS = 1500
SUMMARY_KEYS = ("id", "name", "spec", "symbol", "tf", "period", "verdict", "gates_passed",
                "gates_total", "ran_at", "synthetic", "grade", "score",
                "grade_reason")  # grade, score, grade_reason (the first reason): computed, not stored
_ID = re.compile(r"[\w.-]+")  # \w: coins with Chinese names keep their own file
BATCH_PREFIX = "batch."


def load_data(spec: StrategySpec, symbol: str | None = None, tf: str | None = None,
              start: str | None = None, end: str | None = None) -> tuple[str, pd.DataFrame]:
    """Resolve symbol/timeframe/dates (arguments win over the spec) and load the bars."""
    symbol = symbol or spec.symbols[0]
    spec.timeframe = tf or spec.timeframe
    return symbol, load_ohlcv(symbol, spec.timeframe, start or spec.start, end or spec.end)


def result_id(spec: StrategySpec, symbol: str) -> str:
    # futures and Yahoo-style symbols carry '!' or '=' (COMEX:GC1!), which read_result()'s id check rejects: map them to '_'
    safe = re.sub(r"[^\w.-]", "_", symbol.replace(":", "-").replace("/", ""))
    return f"{spec.slug}__{safe}__{spec.timeframe}"


def run_backtest(spec: StrategySpec, symbol: str, df: pd.DataFrame, oos: float = 0.3,
                 write_report: bool = True) -> dict[str, Any]:
    """Run the native engine. Values in the returned dict are raw (inf and Timestamps intact).

    With `write_report` it also writes the vault report and saves the JSON result; the JSON
    result is then in `out["full"]` and the report paths in `out["paths"]`.
    """
    res = engine.run(spec, df, symbol)
    eq0 = float(spec.risk.get("initial_equity", 10_000))
    (t_is, e_is), (t_oos, e_oos), cut = metrics.split_is_oos(res.trades, res.equity, oos)
    stress = engine.run(spec, df, symbol, costs=res.costs.scaled(2.0))
    s = {"all": metrics.stats(res.trades, res.equity, spec.timeframe, eq0),
         "is": metrics.stats(t_is, e_is, spec.timeframe, eq0),
         "oos": metrics.stats(t_oos, e_oos, spec.timeframe, float(e_oos.iloc[0]) if len(e_oos) else eq0),
         "x2": metrics.stats(stress.trades, stress.equity, spec.timeframe, eq0)}
    # risk.yaml: every gate is judged out of sample, so the 2x-cost gate reads the stress run's trades after the cut
    x2_oos = stress.trades[stress.trades["entry_time"] >= cut] if cut is not None and len(stress.trades) else stress.trades
    s2 = {"trades": len(x2_oos), "expectancy_r": float(x2_oos["r"].mean()) if len(x2_oos) else 0.0}
    g = metrics.gates(s["oos"], s["is"], s2)
    out: dict[str, Any] = {
        "spec": spec, "symbol": symbol, "result": res, "stats": s, "gates": g, "x2_oos": s2,
        "verdict": metrics.verdict(g), "cut": cut, "oos_frac": oos, "engine": "native",
        "period": f"{df.index[0]:%Y-%m-%d} → {df.index[-1]:%Y-%m-%d}", "paths": None}
    if write_report:
        out["paths"] = report.write(out)
        out["full"] = _save(full_result(out))
    return out


def full_result(run: dict[str, Any]) -> dict[str, Any]:
    """The JSON shape documented in docs/api.md ("full result"), safe for strict JSON."""
    spec, res, g = run["spec"], run["result"], run["gates"]
    n = len(res.equity)
    keep = np.unique(np.linspace(0, n - 1, min(n, MAX_EQUITY_POINTS)).round().astype(int))  # first..last
    spec_path = spec.path.relative_to(ROOT).as_posix() if spec.path and spec.path.is_relative_to(ROOT) \
        else str(spec.path)
    return sanitize({
        "id": result_id(spec, run["symbol"]), "name": spec.name, "spec": spec_path,
        "symbol": run["symbol"], "tf": spec.timeframe, "period": run["period"],
        "verdict": run["verdict"], "gates_passed": sum(x["pass"] for x in g.values()),
        "gates_total": len(g), "ran_at": int(time.time()),
        "synthetic": run["symbol"].upper().startswith("SYNTH:"),
        "stats": run["stats"], "gates": g, "cut": run["cut"], "oos_frac": run["oos_frac"],
        "costs": asdict(res.costs),
        "equity": [{"t": t, "v": v} for t, v in res.equity.iloc[keep].items()],
        "trades": res.trades.to_dict("records"),
        "report": run["paths"]["note"] if run["paths"] else None})


def _file(rid: str) -> Path:
    """Where a saved result lives. IDX batch members (`batch.<job>.…`; a slug has no '.') sit in a subfolder, so the
    `*.json` globs of list_results() and grade._load() skip them: 45 rows a run must not flood the Saved tests list."""
    return (API_RESULTS / "batch" if rid.startswith(BATCH_PREFIX) else API_RESULTS) / f"{rid}.json"


def _save(full: dict[str, Any]) -> dict[str, Any]:
    path = _file(full["id"])
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{uuid.uuid4().hex}.tmp")  # readers never see a half-written file
    tmp.write_text(json.dumps(full, allow_nan=False), encoding="utf-8")
    tmp.replace(path)
    return full


def list_results() -> list[dict[str, Any]]:
    """Summaries of saved results, newest first."""
    rows = []
    for p in API_RESULTS.glob("*.json"):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            g = None if is_synthetic(d) else grade_result(d)  # real data only: synthetic gets no grade
            rows.append({k: d.get(k) for k in SUMMARY_KEYS} | {
                "grade": g and g["grade"], "score": g and g["score"], "grade_reason": g and (g["reasons"] or [None])[0]})
        except (OSError, ValueError, AttributeError):
            continue  # one unreadable file must not hide the rest
    return sorted(rows, key=lambda r: r["ran_at"] or 0, reverse=True)


def read_result(rid: str) -> dict[str, Any] | None:
    """A saved full result, or None when the id is malformed, unknown or unreadable."""
    if not _ID.fullmatch(rid):
        return None
    try:
        return json.loads(_file(rid).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
