"""Write backtest results: vault report note, trades CSV, equity chart (if matplotlib is installed)."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
VAULT_BT = ROOT / "vault" / "40-Backtests"
RESULTS = ROOT / "data" / "results"


def _rel(p: Path) -> str:
    return str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p)  # tests write outside the repo


def _fmt(v: Any) -> str:
    if isinstance(v, float):
        return "∞" if v == float("inf") else f"{v:,.2f}"
    return "" if v is None else str(v)


ROWS = [("trades", "Trades"), ("win_rate_pct", "Win rate %"), ("avg_win_r", "Avg win (R)"),
        ("avg_loss_r", "Avg loss (R)"), ("expectancy_r", "Expectancy (R)"), ("profit_factor", "Profit factor"),
        ("return_pct", "Return %"), ("cagr_pct", "CAGR %"), ("max_drawdown_pct", "Max drawdown %"),
        ("sharpe", "Sharpe"), ("sortino", "Sortino"), ("var95_pct", "VaR 95%, one bar %"),
        ("es975_pct", "Expected shortfall 97.5%, one bar %"), ("max_underwater_days", "Longest time under water (days)"),
        ("tail5_r", "Worst 5% of trades, mean (R)"), ("exposure_pct", "Exposure %"),
        ("avg_bars_held", "Avg bars held"), ("longest_losing_streak", "Longest losing streak")]


def _orders_lines(spec: Any, res: Any) -> list[str]:
    """Stop-order strategies (backtest/orders.py): day and fill counters, long vs short legs, range size, daily limit."""
    m = res.meta.get("orders")
    if not m:
        return []
    import yaml

    from edgewise.backtest import orders

    limit = float((yaml.safe_load((ROOT / "config" / "risk.yaml").read_text(encoding="utf-8")).get("account") or {})
                  .get("max_daily_loss_pct", 3.0))
    x = orders.summary(res, limit)
    placed = max(m["days_placed"], 1)
    out = [
        "## Stop orders", "",
        (f"Days in data {m['days_total']} (no bars: {m['days_no_bars']}, skipped by `when`: {m['days_skipped_when']}, "
         f"no levels: {m['days_skipped_levels']}). Days with orders placed: {m['days_placed']}; with at least one fill: "
         f"{m['days_with_fill']}; with both legs filled: {m['days_both_legs']} ({100 * m['days_both_legs'] / placed:.1f}% "
         f"of placed days). Legs placed {m['legs_placed']}, filled {m['legs_filled']} ({m['gap_fills']} at a gap open), "
         f"cancelled unfilled at flat time {m['legs_cancelled_unfilled']}."), "",
        (f"Ambiguous bars (the fill bar also touched the stop, stop assumed): {m['ambiguous_entry_bars']} of "
         f"{m['legs_filled']} fills. Bars where an open leg touched both stop and target: {m['stop_and_target_same_bar']}."), "",
        (f"Range (entry to entry): mean {x['range_mean']:.2f} ({x['range_pct_mean']:.2f}% of price), median "
         f"{x['range_median']:.2f} ({x['range_pct_median']:.2f}%). Worst day {x['worst_day_pct']:.2f}% of equity; days at "
         f"or beyond the {x['max_daily_loss_pct']:.0f}% daily loss limit (risk.yaml): {x['days_over_daily_limit']}; days "
         f"with two losing legs: {x['days_two_legs_lost']}."), "",
        "| Leg | Trades | Win % | Expectancy (R) | Sum R | Profit factor |", "|---|---|---|---|---|---|"]
    for side, v in x["by_side"].items():
        out.append(f"| {side} | {v['trades']} | {_fmt(v['win_rate_pct'])} | {_fmt(v['expectancy_r'])} | {_fmt(v['sum_r'])} | "
                   f"{_fmt(v['profit_factor'])} |")
    return out + ["", "```yaml", yaml.safe_dump({"orders": spec.raw["orders"]}, sort_keys=False).rstrip(), "```", ""]


def write(run: dict[str, Any]) -> dict[str, str]:
    """`run` is the dict built by edgewise.cli.backtest (spec, symbol, stats, gates, verdict, result…)."""
    spec, res = run["spec"], run["result"]
    date = datetime.now(UTC).strftime("%Y-%m-%d")
    stamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    sym_safe = run["symbol"].replace(":", "-").replace("/", "")
    title = f"{date} {spec.name} {sym_safe} {spec.timeframe}"
    VAULT_BT.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)

    trades_csv = RESULTS / f"{stamp}-{spec.slug}-{sym_safe}-{spec.timeframe}-trades.csv"
    res.trades.to_csv(trades_csv, index=False)

    chart_rel = None
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        assets = VAULT_BT / "assets"
        assets.mkdir(exist_ok=True)
        chart = assets / f"{stamp}-{spec.slug}-{sym_safe}.png"
        fig, ax = plt.subplots(figsize=(10, 3.2), dpi=110)
        ax.plot(res.equity.index, res.equity.values, lw=1.2)
        if run.get("cut") is not None:
            ax.axvline(run["cut"], ls="--", lw=1, color="gray")
            ax.text(run["cut"], ax.get_ylim()[1], "  out-of-sample →", va="top", fontsize=8, color="gray")
        ax.set_title(f"{spec.name} · {run['symbol']} · {spec.timeframe}", fontsize=10)
        ax.grid(alpha=0.2)
        fig.tight_layout()
        fig.savefig(chart)
        plt.close(fig)
        chart_rel = f"assets/{chart.name}"
    except ImportError:
        pass

    s_all, s_is, s_oos, s_x2 = run["stats"]["all"], run["stats"]["is"], run["stats"]["oos"], run["stats"]["x2"]
    lines = [
        "---", "type: backtest", f'strategy: "[[{spec.name}]]"', f"symbols: [{run['symbol']}]",
        f"timeframe: {spec.timeframe}", f"period: {run['period']}", f"engine: {run['engine']}",
        f"verdict: {run['verdict']}", "tags: [backtest]", "source: edgewise", f"updated: {date}", "---",
        f"# {title}", "",
        (f"**Verdict: {run['verdict'].upper()}** · spec `{spec.path.relative_to(ROOT) if spec.path else ''}` · "
         f"costs: buy {res.costs.buy_fee_pct}% / sell {res.costs.sell_fee_pct}% / slippage "
         + (f"{res.costs.slippage_ticks:g} tick" if res.costs.slippage_ticks else f"{res.costs.slippage_bps} bps")
         + f" · lot {res.costs.lot_size or 'fractional'}"), "",
    ]
    if chart_rel:
        lines += [f"![[{chart_rel}]]", ""]
    lines += ["## Results", "", "| Metric | All | In-sample | Out-of-sample | 2× costs |", "|---|---|---|---|---|"]
    for key, label in ROWS:
        lines.append(f"| {label} | {_fmt(s_all.get(key))} | {_fmt(s_is.get(key))} | {_fmt(s_oos.get(key))} | "
                     f"{_fmt(s_x2.get(key))} |")
    lines += ["", f"Out-of-sample starts **{run['cut']}** (last {int(run['oos_frac'] * 100)}% of bars).", "",
              "## Gates (`config/risk.yaml → backtest_gates`, judged out-of-sample)", "",
              "| Gate | Threshold | Value | Pass |", "|---|---|---|---|"]
    for k, v in run["gates"].items():
        lines.append(f"| {k} | {_fmt(v['threshold'])} | {_fmt(v['value'])} | {'✅' if v['pass'] else '❌'} |")
    exits = s_all.get("exits") or {}
    lines += ["", "## Exits", "", ", ".join(f"{k}: {v}" for k, v in exits.items()) or "n/a", ""]
    lines += _orders_lines(spec, res)
    lines += ["## Rules tested", "", "```yaml"]
    for side in ("long", "short"):
        sd = getattr(spec, side)
        if sd:
            lines.append(f"{side}:")
            lines += [f"  - {r}" for r in sd.rules]
            if sd.confluences:
                lines.append(f"  confluences (min {sd.min_score}): " + ", ".join(c["name"] for c in sd.confluences))
    lines += [f"exit: {spec.exit}", "```", "", f"Trades: `{_rel(trades_csv)}`", "",
              "## What we learned", "", "- ", ""]
    note = VAULT_BT / f"{title}.md"
    note.write_text("\n".join(lines), encoding="utf-8")
    return {"note": _rel(note), "trades_csv": _rel(trades_csv),
            "chart": chart_rel or ""}
