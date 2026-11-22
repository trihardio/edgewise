"""Edgewise command line: `python -m edgewise <command>` (or the make shortcuts).

  new-strategy "Name"            create strategies/<slug>.yaml + vault spec note
  validate  <yaml> [--symbol]    check every rule/indicator against real (or demo) data
  backtest  <yaml> [--symbol] [--tf] [--start] [--end] [--oos 0.3] [--engine native|backtestingpy]
  demo                           run the example strategy on synthetic data (works offline)
  agent <bot> "task" [--dry-run] run a bot through Claude Code on your Claude subscription
  sync-claude                    export agents/ as Claude Code subagents (.claude/agents/edgewise)
  doctor                         check your setup (python deps, claude CLI, auth mode)
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


# ── helpers ──────────────────────────────────────────────────
def _slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def _print_table(rows: dict[str, dict]) -> None:
    keys = ["trades", "win_rate_pct", "expectancy_r", "profit_factor", "return_pct", "max_drawdown_pct",
            "sharpe"]
    print(f"{'':16}" + "".join(f"{k[:14]:>15}" for k in keys))
    for label, s in rows.items():
        vals = []
        for k in keys:
            v = s.get(k)
            vals.append(f"{v:>15.2f}" if isinstance(v, float) and v != float("inf") else f"{str(v):>15}")
        print(f"{label:16}" + "".join(vals))


# ── commands ─────────────────────────────────────────────────
def cmd_new_strategy(a: argparse.Namespace) -> int:
    name, slug = a.name, _slug(a.name)
    ydst = ROOT / "strategies" / f"{slug}.yaml"
    ndst = ROOT / "vault" / "10-Strategies" / "Strategies" / f"{name}.md"
    if ydst.exists():
        print(f"exists: {ydst.relative_to(ROOT)}")
        return 1
    tpl = (ROOT / "strategies" / "_template.yaml").read_text(encoding="utf-8")
    ydst.write_text(tpl.replace("__NAME__", name), encoding="utf-8")
    if not ndst.exists():
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        note = (ROOT / "vault" / "_templates" / "Strategy.md").read_text(encoding="utf-8")
        note = note.replace("{{title}}", name).replace("{{date}}", today)
        note = note.replace("code:               # src/edgewise/strategies/<family>/<name>.py",
                            f"code: strategies/{slug}.yaml")
        ndst.write_text(note, encoding="utf-8")
    print(f"created {ydst.relative_to(ROOT)}\ncreated {ndst.relative_to(ROOT)}\n"
          f"next: edit the rules, then  make backtest s=strategies/{slug}.yaml")
    return 0


def _load(a: argparse.Namespace):
    from edgewise.data.market import load_ohlcv
    from edgewise.strategies.spec import load_spec

    spec = load_spec(a.spec)
    symbol = a.symbol or spec.symbols[0]
    tf = a.tf or spec.timeframe
    spec.timeframe = tf
    start, end = a.start or spec.start, a.end or spec.end
    df = load_ohlcv(symbol, tf, start, end)
    return spec, symbol, df


def cmd_validate(a: argparse.Namespace) -> int:
    from edgewise.strategies.spec import validate

    spec, symbol, df = _load(a)
    problems = validate(spec, df)
    if problems:
        print("✗ " + "\n✗ ".join(problems))
        return 1
    print(f"✓ {spec.name}: all rules evaluate on {symbol} {spec.timeframe} ({len(df)} bars)")
    return 0


def cmd_backtest(a: argparse.Namespace) -> int:
    from edgewise.backtest import engine, metrics, report

    spec, symbol, df = _load(a)
    if a.engine == "backtestingpy":
        from edgewise.backtest.bt_adapter import run_backtestingpy

        out = run_backtestingpy(spec, df, symbol, engine.Costs.from_spec(spec))
        print(out["stats"])
        print(f"chart: {out['html']}")
        return 0

    res = engine.run(spec, df, symbol)
    eq0 = float(spec.risk.get("initial_equity", 10_000))
    (t_is, e_is), (t_oos, e_oos), cut = metrics.split_is_oos(res.trades, res.equity, a.oos)
    stress = engine.run(spec, df, symbol, costs=res.costs.scaled(2.0))
    s = {"all": metrics.stats(res.trades, res.equity, spec.timeframe, eq0),
         "is": metrics.stats(t_is, e_is, spec.timeframe, eq0),
         "oos": metrics.stats(t_oos, e_oos, spec.timeframe, float(e_oos.iloc[0]) if len(e_oos) else eq0),
         "x2": metrics.stats(stress.trades, stress.equity, spec.timeframe, eq0)}
    g = metrics.gates(s["oos"], s["is"], s["x2"])
    v = metrics.verdict(g)
    print(f"\n{spec.name} · {symbol} · {spec.timeframe} · {df.index[0]:%Y-%m-%d} → {df.index[-1]:%Y-%m-%d}")
    _print_table({"all": s["all"], "in-sample": s["is"], "out-of-sample": s["oos"], "2x costs": s["x2"]})
    print("\ngates: " + "  ".join(f"{k}={'✓' if x['pass'] else '✗'}" for k, x in g.items()))
    print(f"verdict: {v.upper()}")
    if not a.no_report:
        paths = report.write({"spec": spec, "symbol": symbol, "result": res, "stats": s, "gates": g,
                              "verdict": v, "cut": cut, "oos_frac": a.oos, "engine": "native",
                              "period": f"{df.index[0]:%Y-%m-%d} → {df.index[-1]:%Y-%m-%d}"})
        print(f"report: {paths['note']}\ntrades: {paths['trades_csv']}")
    if a.json:
        print(json.dumps({"verdict": v, "stats": s, "gates": g}, default=str))
    return 0


def cmd_demo(a: argparse.Namespace) -> int:
    ns = argparse.Namespace(spec=str(ROOT / "strategies" / "examples" / "ema-pullback.yaml"),
                            symbol="SYNTH:demo", tf="4h", start=None, end=None, oos=0.3,
                            engine="native", no_report=a.no_report, json=False)
    print("Demo: example strategy on synthetic data (offline). Real data: make backtest s=… symbol=…")
    return cmd_backtest(ns)


def cmd_agent(a: argparse.Namespace) -> int:
    from edgewise.core.claude_cli import run_bot

    out = run_bot(a.bot, a.task, dry_run=a.dry_run)
    print(json.dumps(out, indent=2, default=str) if a.dry_run else out.get("result", out))
    return 0 if out.get("ok", True) else 1


def cmd_sync_claude(a: argparse.Namespace) -> int:
    from edgewise.core.claude_cli import sync_claude_agents

    written = sync_claude_agents()
    print(f"wrote {len(written)} subagents to .claude/agents/edgewise/")
    return 0


def cmd_doctor(a: argparse.Namespace) -> int:
    import importlib
    import os

    ok = True
    print(f"python {sys.version.split()[0]}")
    for m in ("yaml", "pandas", "numpy", "yfinance", "ccxt", "backtesting", "matplotlib"):
        try:
            importlib.import_module(m)
            print(f"  ✓ {m}")
        except ImportError:
            print(f"  ✗ {m}  (make setup)")
            ok = ok and m in ("backtesting", "matplotlib", "yfinance", "ccxt")
    claude = shutil.which("claude")
    print(f"claude CLI: {'✓ ' + claude if claude else '✗ not found (install Claude Code, then run `claude` and /login)'}")
    if os.environ.get("ANTHROPIC_API_KEY"):
        print("⚠ ANTHROPIC_API_KEY is set: `claude -p` would bill the API instead of your subscription. "
              "Edgewise strips it for agent runs when agents.backend = claude-subscription.")
    else:
        print("✓ no ANTHROPIC_API_KEY in env → agents use your Claude subscription login")
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="edgewise", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("new-strategy")
    s.add_argument("name")
    s.set_defaults(fn=cmd_new_strategy)

    for name, fn in (("validate", cmd_validate), ("backtest", cmd_backtest)):
        s = sub.add_parser(name)
        s.add_argument("spec")
        s.add_argument("--symbol")
        s.add_argument("--tf")
        s.add_argument("--start")
        s.add_argument("--end")
        if name == "backtest":
            s.add_argument("--oos", type=float, default=0.3)
            s.add_argument("--engine", choices=["native", "backtestingpy"], default="native")
            s.add_argument("--no-report", action="store_true")
            s.add_argument("--json", action="store_true")
        s.set_defaults(fn=fn)

    s = sub.add_parser("demo")
    s.add_argument("--no-report", action="store_true")
    s.set_defaults(fn=cmd_demo)

    s = sub.add_parser("agent")
    s.add_argument("bot")
    s.add_argument("task")
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(fn=cmd_agent)

    sub.add_parser("sync-claude").set_defaults(fn=cmd_sync_claude)
    sub.add_parser("doctor").set_defaults(fn=cmd_doctor)

    a = p.parse_args(argv)
    try:
        return a.fn(a)
    except Exception as e:  # noqa: BLE001 — friendly CLI errors
        if "--debug" in sys.argv:
            raise
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
