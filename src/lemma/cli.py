"""Lemma command line: `python -m lemma <command>` (or the make shortcuts).

  new-strategy "Name"            create strategies/<slug>.yaml + vault spec note
  validate  <yaml> [--symbol]    check every rule/indicator against real (or demo) data
  backtest  <yaml> [--symbol] [--tf] [--start] [--end] [--oos 0.3] [--engine native|backtestingpy]
  improve   <yaml> [--symbol] [--tf] [--oos 0.3] [--folds 4] [--max-combos 48]   tune params: on in-sample, then
                                 out-of-sample, walk-forward and Monte Carlo; writes a vault report (no AI)
  demo                           run the example strategy on synthetic data (works offline)
  agent <bot> "task" [--dry-run] run a bot through Claude Code on your Claude subscription
  news us|idx|crypto [--limit]   latest free headlines for a market (config/news.yaml), JSON (no AI)
  news <SYMBOL> [--hours 72]     headlines about one ticker or coin (Google News + the feeds), JSON (no AI)
  fundamentals <SYMBOL>          statements, ratios, valuation, next earnings for an IDX or US stock, JSON (no AI)
  recall "words" | D-206        search every note, backtest, research file, memory and past chat (local, no AI)
  sync-claude                    export agents/ as Claude Code subagents (.claude/agents/lemma)
  doctor                         check your setup (python deps, claude CLI, auth mode)
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import UTC, datetime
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
            vals.append(f"{v:>15.2f}" if isinstance(v, float) and v != float("inf") else f"{v!s:>15}")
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
        today = datetime.now(UTC).strftime("%Y-%m-%d")
        note = (ROOT / "vault" / "_templates" / "Strategy.md").read_text(encoding="utf-8")
        note = note.replace("{{title}}", name).replace("{{date}}", today)
        note = note.replace("code:               # src/lemma/strategies/<family>/<name>.py",
                            f"code: strategies/{slug}.yaml")
        ndst.write_text(note, encoding="utf-8")
    print(f"created {ydst.relative_to(ROOT)}\ncreated {ndst.relative_to(ROOT)}\n"
          f"next: edit the rules, then  make backtest s=strategies/{slug}.yaml")
    return 0


def _load(a: argparse.Namespace):
    from lemma.backtest.service import load_data
    from lemma.strategies.spec import load_spec

    spec = load_spec(a.spec)
    symbol, df = load_data(spec, a.symbol, a.tf, a.start, a.end)
    return spec, symbol, df


def cmd_validate(a: argparse.Namespace) -> int:
    from lemma.strategies.spec import validate

    spec, symbol, df = _load(a)
    problems = validate(spec, df)
    if problems:
        print("✗ " + "\n✗ ".join(problems))
        return 1
    print(f"✓ {spec.name}: all rules evaluate on {symbol} {spec.timeframe} ({len(df)} bars)")
    return 0


def cmd_backtest(a: argparse.Namespace) -> int:
    from lemma.backtest import engine, service

    spec, symbol, df = _load(a)
    if a.engine == "backtestingpy":
        from lemma.backtest.bt_adapter import run_backtestingpy

        out = run_backtestingpy(spec, df, symbol, engine.Costs.from_spec(spec))
        print(out["stats"])
        print(f"chart: {out['html']}")
        return 0

    run = service.run_backtest(spec, symbol, df, a.oos, write_report=not a.no_report)
    s, g, v = run["stats"], run["gates"], run["verdict"]
    print(f"\n{spec.name} · {symbol} · {spec.timeframe} · {run['period']}")
    _print_table({"all": s["all"], "in-sample": s["is"], "out-of-sample": s["oos"], "2x costs": s["x2"]})
    print("\ngates: " + "  ".join(f"{k}={'✓' if x['pass'] else '✗'}" for k, x in g.items()))
    print(f"verdict: {v.upper()}")
    if run["paths"]:
        print(f"report: {run['paths']['note']}\ntrades: {run['paths']['trades_csv']}")
    if a.json:
        print(json.dumps({"verdict": v, "stats": s, "gates": g}, default=str))
    return 0


def cmd_horizons(a: argparse.Namespace) -> int:
    """Where the markets of one Brief page may be in a day to three years: ranges and base rates (free data, no AI)."""
    from lemma.brief import horizons

    for i in horizons.markets(a.group)["items"]:
        print(f"\n{i['name']}, {i['as_of']}, {i['price']:,.6g}: {i['verdict']}")
        for r in i["rows"]:
            up = "" if r["p_up"] is None else f", rose {r['p_up']:.0%} of the time before"
            held = f"range held {r['record']['held80']:.0f}%" if r["record"] else "no test record"
            print(f"  {r['label']:<8} {r['until']}  80%: {r['lo80']:,.6g} to {r['hi80']:,.6g}{up} ({held}{', too few periods to judge' if r['judge'] == 'few' else ''})")
    return 0


def cmd_week(a: argparse.Namespace) -> int:
    """This week in world markets: every market's week, cross-market signals and next week's calls (free data, no AI)."""
    from lemma.brief import week

    try:
        out = week.latest(a.date, refresh=a.update)
    except Exception as e:  # noqa: BLE001 - network and provider errors: say it, keep the saved reports
        print(f"week: {e}", file=sys.stderr)
        return 1
    print(json.dumps(out) if a.json else week.digest(out))
    return 0


def cmd_crypto_brief(a: argparse.Namespace) -> int:
    """The crypto brief up to the last 1h close, with the forecast for the next 4 hours (free data, no AI)."""
    from lemma.brief import crypto

    try:
        b = crypto.build(live=not a.closed)
    except Exception as e:  # noqa: BLE001 - network and provider errors: say it, keep the saved briefs
        print(f"crypto-brief: {e}", file=sys.stderr)
        return 1
    print(f"{b['key']} ({'up to the last 1h close' if b['live'] else 'closed daily candles'}): {b['headline']}")
    for name, side in ((b["forecast"] or {}).get("sides") or {}).items():
        print(f"\n{name.upper()} next hours (80% range, % from the last close):")
        for r in side["hours"]:
            lo, hi = r["close"]
            print(f"  {r['h']}h: {r['p_up']:.0%} chance of a higher close, {r['call'] or 'no clear lean'}; close {lo:+.2f}% to {hi:+.2f}%")
    for name in ("btc", "alts"):
        s = b[name]
        print(f"\n{name.upper()}: {s['verdict'] or 'not enough data'}"
              f"{', leaning ' + s['lean'] if s['lean'] else ''} (net {s['net']:+d} of {s['groups_voting']} groups)")
        for g in s["groups"]:
            print(f"  {g['label']}: {g['vote'] or 'no data'}")
            for c in g["checks"]:
                print(f"    {c['label']}: {c['vote'] or 'no data'} · {c['value']}")
    for e in b["errors"]:
        print(f"missing: {e}", file=sys.stderr)
    return 0


def cmd_breadth(a: argparse.Namespace) -> int:
    """Rebuild the market-breadth table the DSL function `breadth(n)` reads (free daily bars, no AI, about 2 minutes)."""
    from lemma.data import breadth

    try:
        out = breadth.build(a.market)
    except Exception as e:  # noqa: BLE001 - network and provider errors: say it, leave the old table
        print(f"breadth: {e}", file=sys.stderr)
        return 1
    print(f"{out['file']}: {out['stocks']} stocks, {out['sessions']} sessions, last {out['last']} · above 20-day "
          f"{out['above20']:.0%} · 50-day {out['above50']:.0%} · 200-day {out['above200']:.0%}")
    return 0


def cmd_pumps(a: argparse.Namespace) -> int:
    """List likely pump-and-dumps from the IDX Brief's cached daily bars and save them for the pump reviewer."""
    from lemma.backtest import pumps

    if a.market == "crypto":  # the live fast movers on USDT perps, staged by the 2026-11-28 event study
        out = pumps.crypto_movers(a.venue, a.top)
        pumps.MOVERS_CANDIDATES.parent.mkdir(parents=True, exist_ok=True)
        pumps.MOVERS_CANDIDATES.write_text(json.dumps(out, indent=1), encoding="utf-8")
        print(f"{len(out['rows'])} movers on {a.venue} at {out['as_of']} → "
              f"{pumps.MOVERS_CANDIDATES.relative_to(pumps.ROOT)}\n{out['rules']}")
        for r in out["rows"]:
            print(f"{r['symbol']:<22} {r['stage']:<9} {r['bias'] or '-':<5} {r['why']}")
        return 0
    try:
        rows = pumps.scan(a.days, a.top)
    except OSError as e:
        print(f"pumps: no daily bars at {pumps.PANEL} ({e}). Run `make brief-update` (or open the Brief once) first.")
        return 1
    print(f"{len(rows)} stocks flagged in the last {a.days} sessions → {pumps.CANDIDATES.relative_to(pumps.ROOT)}")
    for r in rows:
        print(f"{r['symbol']:<10} flagged {r['flag_days']:>3}d · run-up {r['max_runup_pct']:>6}% · "
              f"{r['big_up_days']} big up days · {r['drop_from_high_pct']:>6}% from high · Rp {r['value_20d']:,.0f}/day")
    return 0


def cmd_batch(a: argparse.Namespace) -> int:
    """The Strategy Tester's IDX stocks run from the shell (bots use this): waits for the job, prints the verdict."""
    import time

    from lemma.backtest import batch
    from lemma.strategies.spec import load_spec

    try:
        universe, label = batch.resolve_universe(None if a.symbols else a.universe, a.symbols or None)
        job_id = batch.start_job(load_spec(a.spec), a.mode, universe, label, a.start, a.oos_from or a.oos, a.filter, a.end)
    except batch.BatchInputError as e:
        print(f"batch: {e}")
        return 2
    job = batch.get_job(job_id)
    while job and job["status"] == "running":
        time.sleep(1)
        job = batch.get_job(job_id)
    if not job or job["status"] != "done":
        print(f"batch failed: {(job or {}).get('error') or 'job lost'}")
        return 1
    s = job["summary"] or {}
    print(f"{job['name']} · {a.mode} · {job['tf']} · {label}: {s.get('verdict', '')}")
    d = job.get("detail") or {}
    if d.get("gates"):
        g = d["gates"]
        fails = ", ".join(f"{k} {v['value']} vs {v['threshold']}" for k, v in g.items() if not v["pass"])
        print(f"gates {sum(bool(v['pass']) for v in g.values())}/{len(g)} · verdict {d['verdict']}"
              + (f" · failed: {fails}" if fails else ""))
    print(f"job {job_id} · report: {job['report']}")
    return 0


def cmd_improve(a: argparse.Namespace) -> int:
    from lemma.backtest.improve import improve

    out = improve(a.spec, a.symbol, a.tf, a.start, a.end, a.oos, a.folds, a.max_combos, a.min_trades)
    best = out.get("best")
    print(f"best in-sample settings: {best['combo'] if best else 'none (too few trades)'}")
    if best:
        r, mc = out["run"], out["monte_carlo"]
        o = r["stats"]["oos"]
        print(f"out-of-sample: {o.get('trades', 0)} trades, expectancy {o.get('expectancy_r', 0):.2f}R, "
              f"PF {o.get('profit_factor', 0):.2f}, verdict {r['verdict'].upper()}")
        print("walk-forward: " + ", ".join(f"fold {w['fold']}: {w['expectancy_r'] if w['expectancy_r'] is None else round(w['expectancy_r'], 2)}R "
                                            f"({w['trades']} trades)" for w in out["walk_forward"]))
        print(f"monte carlo: 95th-pct max drawdown {mc['dd95_pct']:.1f}% (limit {mc['dd95_max_pct']:.0f}%)")
    print(f"report: {out['report']}")
    return 0


def cmd_demo(a: argparse.Namespace) -> int:
    ns = argparse.Namespace(spec=str(ROOT / "strategies" / "examples" / "ema-pullback.yaml"),
                            symbol="SYNTH:demo", tf="4h", start=None, end=None, oos=0.3,
                            engine="native", no_report=a.no_report, json=False)
    print("Demo: example strategy on synthetic data (offline). Real data: make backtest s=… symbol=…")
    return cmd_backtest(ns)


def cmd_agent(a: argparse.Namespace) -> int:
    from lemma.core.claude_cli import run_bot

    out = run_bot(a.bot, a.task, dry_run=a.dry_run, model=a.model)
    print(json.dumps(out, indent=2, default=str) if a.dry_run else out.get("result", out))
    return 0 if out.get("ok", True) else 1


def cmd_sync_claude(a: argparse.Namespace) -> int:
    from lemma.core.claude_cli import sync_claude_agents

    written = sync_claude_agents()
    print(f"wrote {len(written)} subagents to .claude/agents/lemma/")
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
              "Lemma strips it for agent runs when agents.backend = claude-subscription.")
    else:
        print("✓ no ANTHROPIC_API_KEY in env → agents use your Claude subscription login")
    return 0 if ok else 1


def cmd_news(a: argparse.Namespace) -> int:
    from lemma.data import news
    out = (news.feed(a.target, a.limit)["items"] if a.target in news.GROUPS
           else news.search(a.target, a.hours, a.limit))
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return 0


def cmd_fundamentals(a: argparse.Namespace) -> int:
    from lemma.data import fundamentals
    print(json.dumps(fundamentals.get(a.symbol), indent=1, ensure_ascii=False, default=str))
    return 0


def cmd_onchain(a: argparse.Namespace) -> int:
    from lemma.data import onchain
    from lemma.data.onchain import labels

    if a.what == "labels":
        print(json.dumps(labels.fetch(), indent=1))
        return 0
    run = {"transfers": lambda: onchain.transfers(a.asset, a.hours), "flows": lambda: onchain.exchange_flows(a.asset or "BTC", a.hours),
           "smart": lambda: onchain.smart_money(a.asset), "stables": onchain.stablecoins,
           "crowd": lambda: onchain.positioning([a.asset.upper()] if a.asset else None)}[a.what]
    print(json.dumps(run(), indent=1, default=str))
    return 0


def cmd_lse(a: argparse.Namespace) -> int:
    from lemma.data import lse

    return lse.main(a.args)


def cmd_company_docs(a: argparse.Namespace) -> int:
    from lemma.research import company_docs
    docs = list(company_docs.read(a.symbol, fresh=a.fresh))
    read_at = (docs[0].get("cached") if docs else None) or "now"
    print(json.dumps(company_docs.summary({"symbol": a.symbol.upper(), "read_at": read_at, "docs": docs}),
                     indent=1, ensure_ascii=False))
    return 0


def cmd_sectors(a: argparse.Namespace) -> int:
    """IDX sector weights, contributions to the market return, variance shares and breadth (no AI)."""
    from lemma.core.jsonsafe import sanitize
    from lemma.quant import sectors
    print(json.dumps(sanitize(sectors.build()), indent=1, ensure_ascii=False, default=str))
    return 0


def cmd_range(a: argparse.Namespace) -> int:
    """Next session's range forecast for one asset and, with --equity, the size table under config/risk.yaml."""
    from lemma.portfolio import risk
    from lemma.quant import range as rg
    fc = rg.forecast(a.asset)
    best = fc["oos"]["models"][fc["model"]]
    out = {k: fc[k] for k in ("key", "name", "model", "last_bar", "for_date", "close", "iv", "today",
                                              "median", "band80", "contracts", "source")}
    out["out_of_sample"] = {"sessions": fc["oos"]["n_oos"], "since": fc["oos"]["first"], **best}
    if a.equity:
        out["size"] = risk.range_size(fc, a.equity, a.stop_pct, a.contract, a.risk_pct)
    print(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    return 0


def cmd_recall(a: argparse.Namespace) -> int:
    """Search the project's whole memory, or print one decision or hit in full (no AI)."""
    from contextlib import closing

    from lemma.vault import recall

    query = " ".join(a.query)
    if m := re.fullmatch(r"[Dd]-?(\d+)", query):
        print(recall.decision(m[1]))
        return 0
    with closing(recall.refresh()) as con:
        if a.start:
            recall.START.write_text(recall.start_page(), encoding="utf-8")
            files, parts = (con.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in ("files", "parts"))
            print(f"indexed {files} files ({parts} sections); wrote {recall.START.relative_to(ROOT)}")
            return 0
        if a.show:
            row = con.execute("SELECT path, line, head, body FROM parts WHERE rowid=?", (a.show,)).fetchone()
            print(f"{row[0]}:{row[1]}  {row[2]}\n{row[3]}" if row else f"no hit {a.show}; search again")
            return 0 if row else 1
        if not query:
            print("give words to search, a decision number, --show ID or --start", file=sys.stderr)
            return 2
        hits = recall.search(con, query, a.limit, a.kind)
        for h in hits:
            print(f"#{h['id']} [{h['kind']} {h['day']}] {h['path']}:{h['line']}  {h['head'][:120]}\n    {h['text'][:320]}")
        if not hits:
            print("nothing found; try fewer or other words")
    return 0


def cmd_app(a: argparse.Namespace) -> int:
    """Any screen's data from the running API, GET only (tool app.read): what the bots see of the app."""
    from lemma.core import app_read
    try:
        print(app_read.read(a.path, a.limit))
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    return 0


def cmd_quant(a: argparse.Namespace) -> int:
    """Quant > Models tools for the bots (config/tools.yaml quant.garch, quant.pca, quant.correlation, quant.crossvenue): JSON, no AI."""
    from lemma.core.jsonsafe import sanitize
    from lemma.data.market import DataError
    from lemma.quant import corr, crossvenue, garch, pca
    try:
        out = {"garch": lambda: garch.forecast(a.asset, a.horizon), "pca": lambda: pca.run(a.basket, a.method),
               "correlation": lambda: corr.matrix_tool(a.preset, a.tf, a.n, a.mode),
               "crossvenue": crossvenue.snapshot}[a.tool]()
    except (DataError, ValueError) as e:
        out = {"error": str(e)[:300]}
    if a.tool == "pca" and "scores" in out:  # the plot series are ~50 KB; a bot needs the figures, not the series
        ab = out.get("absorption") or {}
        out = {**{k: v for k, v in out.items() if k not in ("dates", "scores")},
               "absorption": {**ab, **{k: ab[k][-12:] for k in ("dates", "pc1") if k in ab}}}
    print(json.dumps(sanitize(out), indent=1, ensure_ascii=False, default=str))
    return 1 if "error" in out else 0


def cmd_stock(a: argparse.Namespace) -> int:
    """Stock analysis for one IDX stock: the JSON behind the Brief's Stock analysis tab (free data, no AI)."""
    import warnings

    from lemma.research import stock

    warnings.simplefilter("ignore")  # yfinance's pandas notes would bury the JSON a bot reads
    try:
        path = stock.write(a.symbol if ":" in a.symbol else f"IDX:{a.symbol}")
    except Exception as e:  # noqa: BLE001 - a CLI prints the reason and exits non-zero
        print(f"error: {e}", file=sys.stderr)
        return 1
    out = json.loads(path.read_text(encoding="utf-8"))
    if not a.full:  # the bots read this: drop the long series, keep every figure a report cites
        out["performance"].pop("path", None)
        if out.get("foreign"):
            out["foreign"]["rows"] = out["foreign"]["rows"][:22]
        if out.get("pack"):
            out["pack"] = {k: out["pack"].get(k) for k in ("as_of", "price", "levels", "verdict", "scenarios", "notes")}
        if out.get("actions"):
            out["actions"]["history"] = out["actions"]["history"][:25]
    print(json.dumps({"file": str(path), **out}, ensure_ascii=False, indent=1))
    return 0


def cmd_avgdown(a: argparse.Namespace) -> int:
    """Average-down maths for one losing long: the position, each stage of the add plan, the checks and the move on the
    last closed daily bar (free data, no AI; advice only, nothing is ordered)."""
    import warnings

    from lemma.portfolio import average_down as ad
    from lemma.portfolio import risk

    warnings.simplefilter("ignore")  # yfinance's pandas notes would bury the JSON a bot reads
    symbol = a.symbol if ":" in a.symbol else f"IDX:{a.symbol}"
    try:
        lot = float((risk._config()[0].get(risk.market_of(symbol)) or {}).get("lot_size", 0) or 1)
        out = ad.build(symbol, a.avg, a.shares or a.lots * lot, cancel=a.cancel, stages=[ad.parse_stage(s) for s in a.stages],
                       targets=a.targets, filled=a.filled, added=a.added, budget=a.budget, equity=a.equity,
                       hit_rate=a.hit_rate, index_gate=a.gate)
        if a.save:
            out["saved"] = ad.save({"symbol": symbol, "avg": a.avg, "shares": out["position"]["shares"], "cancel": a.cancel,
                                    "stages": a.stages, "targets": a.targets, "filled": a.filled, "bar_date": out["bar"]["date"],
                                    "move": out["move"]})
    except Exception as e:  # noqa: BLE001 - a CLI prints the reason and exits non-zero
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


def cmd_coin(a: argparse.Namespace) -> int:
    """Coin analysis for one Binance or Bybit coin: the JSON behind the Brief's Coin analysis tab (free data, no AI)."""
    import warnings

    from lemma.research import coin

    warnings.simplefilter("ignore")
    try:
        path = coin.write(a.symbol if ":" in a.symbol else f"BINANCE:{a.symbol}")
    except Exception as e:  # noqa: BLE001 - a CLI prints the reason and exits non-zero
        print(f"error: {e}", file=sys.stderr)
        return 1
    out = json.loads(path.read_text(encoding="utf-8"))
    if not a.full and out.get("pack"):  # the bots read this: drop the long series, keep every figure a report cites
        out["pack"] = {k: out["pack"].get(k) for k in ("as_of", "price", "levels", "verdict", "scenarios", "notes")}
    print(json.dumps({"file": str(path), **out}, ensure_ascii=False, indent=1))
    return 0


def cmd_concepts(a: argparse.Namespace) -> int:
    """Strategies against the concept library: what each uses, and what the vault measured for it (no AI)."""
    from lemma.research import concepts

    if a.link:
        done = concepts.link_notes(datetime.now().strftime("%Y-%m-%d"))
        print(f"linked {len(done)} strategy notes" + (": " + ", ".join(done) if done else ""))
        return 0
    rows = concepts.audit()
    live = [r for r in rows if r["status"] not in ("rejected", "retired", "idea")]
    for r in rows:
        dead = r["status"] in ("rejected", "retired")
        for c in r["conflicts"]:  # a failed idea inside a strategy already retired is the record, not a problem
            if dead and a.check:
                continue
            print(f"[{'INFO' if dead else 'WARNING'}] {r['spec']} ({r['status']}, grade {r['grade']}): uses {c['name']}, "
                  f"measured as failing in {r['market']}: \"{c['quote']}\" (vault: {c['source']})")
        if not r["has_note"] and not dead:
            print(f"[WARNING] {r['spec']}: no vault note (spec_note)")
        if r["unlinked"] and not a.check:
            print(f"[INFO] {r['spec']}: note does not link {', '.join(r['unlinked'])} (python -m lemma concepts --link)")
    print(f"{len(rows)} strategies · {len(live)} live · {sum(bool(r['conflicts']) for r in live)} live with a failed concept · "
          f"{sum(bool(r['unlinked']) for r in rows)} notes missing concept links")
    return 0


def cmd_avgdown_review(a: argparse.Namespace) -> int:
    """Every plan saved with `avgdown --save`, replayed on the closed bars since (free data, no AI)."""
    import warnings

    from lemma.portfolio import average_down as ad

    warnings.simplefilter("ignore")
    print(json.dumps(ad.review(), ensure_ascii=False, indent=1))
    return 0


def cmd_pack(a: argparse.Namespace) -> int:
    import warnings

    from lemma.research import pack
    warnings.simplefilter("ignore")  # yfinance's pandas deprecation notes would bury the JSON a bot reads
    path = pack.write(a.symbol)
    out = pack.saved(a.symbol) or {}
    if not a.full:  # the 100 cost rows and chart copy are for the UI; the summary is what a bot needs
        out = {**out, "cost": {k: v for k, v in (out.get("cost") or {}).items() if k != "rows"} or None}
        out.pop("chart", None)
    print(json.dumps({"saved": str(path), **out}, indent=1, ensure_ascii=False))
    return 0


def cmd_hunt(a: argparse.Namespace) -> int:
    import warnings

    from lemma.core.jsonsafe import sanitize
    from lemma.screener import hunt
    warnings.simplefilter("ignore")  # yfinance notes would bury the JSON a bot reads
    markets = ("idx", "crypto") if a.market == "all" else (a.market,)
    out = hunt.run(markets, journal=not a.no_journal)
    print(json.dumps(sanitize(hunt.compact(out, a.limit)), indent=1, ensure_ascii=False))
    return 0


def cmd_hunt_decide(a: argparse.Namespace) -> int:
    from lemma.screener import hunt
    print(json.dumps(hunt.decide(a.run_id, a.symbol, a.call, a.reason), indent=1, ensure_ascii=False))
    return 0


def cmd_hunt_learn(a: argparse.Namespace) -> int:
    import warnings

    from lemma.core.jsonsafe import sanitize
    from lemma.screener import hunt, learn
    warnings.simplefilter("ignore")
    defaults = {k: float(v) for k, v in (hunt.config().get("confirmations") or {}).items()}
    print(json.dumps(sanitize(learn.learn(defaults)), indent=1, ensure_ascii=False))
    return 0


def cmd_strategy_archive(a: argparse.Namespace) -> int:
    """Move a strategy file to the Tester's archive (data/cache/strategy-trash/, restorable there). The Strategy Lab
    runs this in Replace mode once the new version validates, so the new -vN takes the old one's place."""
    from lemma.strategies import editor

    base = (ROOT / "strategies").resolve()
    p = (ROOT / a.spec).resolve()
    if p.suffix != ".yaml" or p.name.startswith("_") or not p.is_file() or not p.is_relative_to(base):
        print(f"error: {a.spec} is not a strategy file inside strategies/", file=sys.stderr)
        return 1
    print(json.dumps(editor.delete(p), indent=1))
    return 0


def cmd_grades(a: argparse.Namespace) -> int:
    from lemma.backtest import grade
    g = grade.strategy_grades()
    path = grade.write_note(g)
    print(json.dumps({"note": str(path), "grades": g if a.full else [
        {k: x.get(k) for k in ("spec", "name", "market", "grade", "score", "robust")} for x in g]}, indent=1, ensure_ascii=False))
    return 0


def cmd_brief(a: argparse.Namespace) -> int:
    import warnings

    from lemma.brief import build, daily
    warnings.simplefilter("ignore")  # yfinance's pandas deprecation notes would bury the output
    if a.update:
        out = daily.refresh(force=True)
        path = out["path"]
    else:
        path = str(build.write(a.date))
    b = build.saved(Path(path).stem) or {}
    ix = b.get("index") or {}
    print(json.dumps({
        "saved": path, "date": b.get("date"), "status": (b.get("status") or {}).get("note"),
        "ihsg": {k: ix.get(k) for k in ("close", "change_pct", "bias", "range_next")},
        "picks": {k: [{"ticker": p["ticker"], **{x: p["plan"][x] for x in ("entry", "stop", "target", "rr")},
                       "hold": p["hold"]} for p in v] for k, v in (b.get("picks") or {}).items()},
        "risk_map": b.get("risk_map"),
    }, indent=1, ensure_ascii=False))
    return 0


def cmd_brief_backtest(a: argparse.Namespace) -> int:
    import warnings

    from lemma.brief import backtest, build
    warnings.simplefilter("ignore")
    ctx = build.Context.load()
    if a.compare:
        rows = backtest.compare(ctx, {"intraday": list(build.SCORES), "swing": list(build.SCORES)})
        build.BRIEFS.mkdir(parents=True, exist_ok=True)
        (build.BRIEFS / "compare_is.json").write_text(json.dumps(rows, default=str), encoding="utf-8")
        print(json.dumps(rows, indent=1, ensure_ascii=False, default=str))
        return 0
    out = backtest.full(ctx)
    from lemma.brief import report
    cmp_path = build.BRIEFS / "compare_is.json"  # written by --compare, shown in the report when present
    log_path = ROOT / "scripts" / "research" / "idx_brief" / "RESEARCH_LOG.md"
    note = report.backtest_note(out, json.loads(cmp_path.read_text(encoding="utf-8")) if cmp_path.exists() else None,
                                log_path.read_text(encoding="utf-8") if log_path.exists() else "")
    print(json.dumps({"report": str(note), **{k: out[k] for k in ("data", "rules", "gates", "gates_passed", "picks")}},
                     indent=1, ensure_ascii=False, default=str))
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="lemma", description=__doc__,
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

    s = sub.add_parser("improve")
    s.add_argument("spec")
    s.add_argument("--symbol")
    s.add_argument("--tf")
    s.add_argument("--start")
    s.add_argument("--end")
    s.add_argument("--oos", type=float, default=0.3)
    s.add_argument("--folds", type=int, default=4)
    s.add_argument("--max-combos", type=int, default=48)
    s.add_argument("--min-trades", type=int, default=30)
    s.set_defaults(fn=cmd_improve)

    s = sub.add_parser("crypto-brief", help="no AI: is Bitcoin bull or bear, and are alts, and the next 4 hours (saves a crypto brief)")
    s.add_argument("--closed", action="store_true", help="closed candles only, as the daily brief does (rewrites today's)")
    s.set_defaults(fn=cmd_crypto_brief)

    s = sub.add_parser("breadth", help="no AI: rebuild the market-breadth table for the DSL function breadth(n)")
    s.add_argument("--market", choices=["idx"], default="idx")
    s.set_defaults(fn=cmd_breadth)

    s = sub.add_parser("pumps", help="no AI: the IDX stocks the pump rule flags most, or with --market crypto the live "
                                     "fast movers on USDT perps (input for the pump reviewer bot)")
    s.add_argument("--days", type=int, default=120)
    s.add_argument("--top", type=int, default=30)
    s.add_argument("--market", choices=["idx", "crypto"], default="idx")  # crypto: live movers on USDT perps
    s.add_argument("--venue", choices=["all", "binance", "bybit"], default="all")
    s.set_defaults(fn=cmd_pumps)

    s = sub.add_parser("batch", help="one strategy over many IDX or NASDAQ stocks (a universe or --symbols)")
    s.add_argument("spec")
    s.add_argument("--mode", choices=["swing", "intraday", "bagger"], default="swing")
    s.add_argument("--universe", default="lq45", help="idx_all or lq45 (IDX), ndx100 (NASDAQ)")
    s.add_argument("--filter", choices=["clean", "none"], default="clean",
                   help="clean: skip cheap, illiquid, suspended and pumped bars and reviewed pump-and-dumps (default)")
    s.add_argument("--symbols", nargs="*", help="IDX:BBRI IDX:TLKM or NASDAQ:AAPL … (one market, max 60); wins over --universe")
    s.add_argument("--start")
    s.add_argument("--end", help="YYYY-MM-DD, exclusive: a fixed window, cached on disk so reruns skip Yahoo")
    s.add_argument("--oos", type=float, default=0.3)
    s.add_argument("--oos-from", help="YYYY-MM-DD: every trade entered from this date is out of sample (wins over --oos)")
    s.set_defaults(fn=cmd_batch)

    s = sub.add_parser("demo")
    s.add_argument("--no-report", action="store_true")
    s.set_defaults(fn=cmd_demo)

    s = sub.add_parser("agent")
    s.add_argument("bot")
    s.add_argument("task")
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--model", choices=["sonnet", "opus", "haiku"], help="override the bot's and subagents' model for this run")
    s.set_defaults(fn=cmd_agent)

    s = sub.add_parser("news")
    s.add_argument("target", help="us | idx | crypto, or a symbol such as IDX:BBRI, NASDAQ:NVDA, BINANCE:BTCUSDT")
    s.add_argument("--hours", type=int, default=72)
    s.add_argument("--limit", type=int, default=30)
    s.set_defaults(fn=cmd_news)

    s = sub.add_parser("fundamentals")
    s.add_argument("symbol")
    s.set_defaults(fn=cmd_fundamentals)

    s = sub.add_parser("company-docs", help="the company's own website (IDX), or its latest 10-K and website (US): lines on "
                                            "revenue, profit, debt, risk... marked by word rules (no AI)")
    s.add_argument("symbol", help="IDX:BUMI or NASDAQ:AAPL")
    s.add_argument("--fresh", action="store_true", help="read again instead of the copy under 3 days old")
    s.set_defaults(fn=cmd_company_docs)

    s = sub.add_parser("sectors", help="IDX sector contribution to the market: weights, contributions, variance shares, breadth (no AI)")
    s.set_defaults(fn=cmd_sectors)
    s = sub.add_parser("range", help="next session's high-low range forecast (out of sample, no AI); with --equity, "
                                     "the position size under config/risk.yaml")
    s.add_argument("asset", help="NQ | NDX | ES | SPX | RTY | GC | CL | BTC | IHSG")
    s.add_argument("--equity", type=float, help="account equity; adds the size table")
    s.add_argument("--stop-pct", type=float, default=50.0, help="stop distance as %% of the forecast range (default 50)")
    s.add_argument("--contract", help="e.g. MNQ; default: the asset's first contract")
    s.add_argument("--risk-pct", type=float, help="risk per trade, at most the limit in config/risk.yaml (the default)")
    s.set_defaults(fn=cmd_range)

    s = sub.add_parser("recall", help="search every note, backtest, research file, memory and past chat (local, no AI)")
    s.add_argument("query", nargs="*", help='words, or a decision number such as D-206')
    s.add_argument("--kind", choices=["decision", "memory", "research", "note", "chat", "config", "backtest"])
    s.add_argument("--limit", type=int, default=6)
    s.add_argument("--show", type=int, metavar="ID", help="print one hit in full")
    s.add_argument("--start", action="store_true", help="rewrite vault/00-System/Start Here.md (make memory)")
    s.set_defaults(fn=cmd_recall)
    s = sub.add_parser("app", help="read any screen's data from the running API as JSON (GET only, no AI), "
                                   "e.g. /api/quant/models?asset=DXY")
    s.add_argument("path", help="an API path under /api/ (query string allowed)")
    s.add_argument("--limit", type=int, default=40_000, help="characters kept (default 40000)")
    s.set_defaults(fn=cmd_app)

    s = sub.add_parser("quant", help="Quant > Models reads as JSON (no AI): garch, pca, correlation, crossvenue")
    qs = s.add_subparsers(dest="tool", required=True)
    q = qs.add_parser("garch", help="GARCH/GJR volatility read for one asset")
    q.add_argument("asset", help="IHSG | BBCA | BBRI | TLKM | BTC | ETH | SPX | GOLD | EURUSD")
    q.add_argument("--horizon", type=int, default=21, help="days for the averaged vol (default 21)")
    q = qs.add_parser("pca", help="PCA of daily returns for a basket")
    q.add_argument("basket", help="idx | us | crypto | cross | curve")
    q.add_argument("--method", choices=["corr", "cov"], default="corr")
    q = qs.add_parser("correlation", help="Pearson correlation of returns across a symbol set")
    q.add_argument("preset", nargs="?", default="cross", help="cross (30 symbols, minute bars) | idx (daily)")
    q.add_argument("--tf", default="1m", help="1m | 5m | 15m (ignored for idx)")
    q.add_argument("--n", type=int, default=120, help="window: 60 | 120 | 250 bars")
    q.add_argument("--mode", choices=["live", "session"], default="live")
    qs.add_parser("crossvenue", help="Polymarket 'largest company' odds vs a market-cap Monte Carlo")
    s.set_defaults(fn=cmd_quant)

    s = sub.add_parser("stock", help="IDX stock analysis: verdict, session, performance, foreign flow, setups, company, "
                                     "ownership, financials, corporate actions (free data, no AI)")
    s.add_argument("symbol", help="IDX code, e.g. BBRI or IDX:BBRI")
    s.add_argument("--full", action="store_true", help="print every series (long)")
    s.set_defaults(fn=cmd_stock)
    s = sub.add_parser("avgdown", help="average-down maths for a losing long: break-even, staged adds in lots, loss at the "
                                       "cancel level, checks against config/risk.yaml and the move (no AI, advice only)")
    s.add_argument("symbol", help="IDX code or a full symbol, e.g. BBNI or NASDAQ:AAPL")
    s.add_argument("--avg", type=float, required=True, help="average price of the position as it stands")
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--lots", type=float, help="size in lots (IDX: 100 shares)")
    g.add_argument("--shares", type=float, help="size in shares or coins")
    s.add_argument("--cancel", type=float, help="a daily close under this level ends the plan")
    s.add_argument("--stages", nargs="*", default=[], metavar="PCT@LEVEL",
                   help="20@3000 = 20%% of the add budget on a close above 3000; 30@3200x2 = the next close must hold it; "
                        "20@3500-3720 = a retest of that zone; /3050 at the end raises the cancel level once the stage is bought")
    s.add_argument("--targets", nargs="*", type=float, default=[], help="prices where an add is sold")
    s.add_argument("--filled", type=int, default=0, help="stages already bought")
    s.add_argument("--added", type=float, default=0.0, help="money already added under this plan")
    s.add_argument("--budget", type=float, help="add budget, if lower than the first purchase value")
    s.add_argument("--equity", type=float, help="account equity; turns on the risk-per-trade and position-size checks")
    s.add_argument("--hit-rate", type=float, help="measured share of such adds that reach their target (0-1); adds expectancy and half Kelly")
    s.add_argument("--gate", type=float, help="IDX only: the composite must close at or above this level")
    s.add_argument("--save", action="store_true", help="keep the plan in data/portfolio/avgdown_plans.json for avgdown-review")
    s.set_defaults(fn=cmd_avgdown)
    sub.add_parser("avgdown-review", help="replay every plan saved with avgdown --save on the bars since (forward test, "
                                          "no AI)").set_defaults(fn=cmd_avgdown_review)
    s = sub.add_parser("coin", help="coin analysis: verdict, performance, funding, Bitcoin's trend, setups long and short, "
                                    "concepts, research pack (free data, no AI)")
    s.add_argument("symbol", help="Binance or Bybit pair, e.g. SOLUSDT or BYBIT:SOLUSDT.P")
    s.add_argument("--full", action="store_true", help="print every series (long)")
    s.set_defaults(fn=cmd_coin)
    s = sub.add_parser("concepts", help="strategies against the concept library: ideas used, ideas the vault measured as "
                                        "failing, notes missing links (no AI)")
    s.add_argument("--link", action="store_true", help="append a dated Concepts used section to strategy notes missing links")
    s.add_argument("--check", action="store_true", help="warnings only (make check)")
    s.set_defaults(fn=cmd_concepts)
    s = sub.add_parser("pack", help="research pack: price maths, cost distribution, flow, scenarios (free data, no AI)")
    s.add_argument("symbol", help="IDX:AYAM, NASDAQ:NVDA, BINANCE:BTCUSDT.P")
    s.add_argument("--full", action="store_true", help="include the cost-distribution rows")
    s.set_defaults(fn=cmd_pack)

    s = sub.add_parser("onchain", help="crypto on-chain data from free public sources: big moves, exchange flows, Hyperliquid "
                                       "top traders, stablecoin supply, Binance positioning (no AI)")
    s.add_argument("what", choices=["transfers", "flows", "smart", "stables", "crowd", "labels"],
                   help="labels = fetch the GraphSense label packs (make onchain-labels)")
    s.add_argument("--asset", help="BTC, ETH, USDT or USDC (transfers, flows); a coin such as SOL (smart, crowd)")
    s.add_argument("--hours", type=float, default=24, help="transfers and flows: how far back (only hours the feeds ran)")
    s.set_defaults(fn=cmd_onchain)

    s = sub.add_parser("lse", help="LSE Data (needs LSE_API_KEY): candles, options-chain, options-flow, series, calendar "
                                   "with key=value arguments, JSON out (no AI)")
    s.add_argument("args", nargs=argparse.REMAINDER, help="e.g. candles symbol=NASDAQ:AAPL timeframe=1d limit=50")
    s.set_defaults(fn=cmd_lse)

    s = sub.add_parser("brief", help="IDX end-of-day brief: IHSG recap, next-session range, picks (free data, no AI)")
    s.add_argument("--date", help="YYYY-MM-DD of a past session (default: the newest one in the cache)")
    s.add_argument("--update", action="store_true", help="fetch the newest bars first, then write the newest brief")
    s.set_defaults(fn=cmd_brief)

    s = sub.add_parser("horizons", help="where the markets may be in a day, a week, a month, 3 months, a year and 3 years (free data, no AI)")
    s.add_argument("group", nargs="?", default="idx", choices=["idx", "crypto", "world"])
    s.set_defaults(fn=cmd_horizons)

    s = sub.add_parser("week", help="this week in world markets: every market's week, cross-market signals, next week's "
                                    "calls with their measured record (free data, no AI)")
    s.add_argument("--date", help="the Friday (YYYY-MM-DD) of a saved week (default: the last finished week)")
    s.add_argument("--update", action="store_true", help="fetch the newest bars and rebuild the report")
    s.add_argument("--json", action="store_true", help="print the whole report as JSON")
    s.set_defaults(fn=cmd_week)

    s = sub.add_parser("brief-backtest", help="replay the brief day by day and score it (writes the scorecard)")
    s.add_argument("--compare", action="store_true", help="in-sample only: compare every ranking family")
    s.set_defaults(fn=cmd_brief_backtest)

    s = sub.add_parser("hunt", help="Screener hunt: scan, setups, plans, risk, gate (paper only, no AI)")
    s.add_argument("--market", choices=["idx", "crypto", "all"], default="all")
    s.add_argument("--limit", type=int, default=15, help="candidates in the printed summary (the run file has all)")
    s.add_argument("--no-journal", action="store_true", help="do not write journal lines (a dry look)")
    s.set_defaults(fn=cmd_hunt)

    s = sub.add_parser("hunt-decide", help="record the final call for one candidate (a take the gate refused is refused)")
    s.add_argument("run_id")
    s.add_argument("symbol")
    s.add_argument("call", choices=["take", "skip"])
    s.add_argument("--reason", required=True)
    s.set_defaults(fn=cmd_hunt_decide)

    sub.add_parser("hunt-learn", help="resolve past calls, update bounded weights, rewrite the lessons note").set_defaults(
        fn=cmd_hunt_learn)

    s = sub.add_parser("strategy-archive", help="move a strategy file to the Tester's archive (restorable); the old "
                                                "version in a Replace from the Build panel")
    s.add_argument("spec", help="strategies/<file>.yaml")
    s.set_defaults(fn=cmd_strategy_archive)

    s = sub.add_parser("grades", help="grade every strategy backtested on real data (A-F) and rewrite the vault note")
    s.add_argument("--full", action="store_true", help="include every result's grade and reasons")
    s.set_defaults(fn=cmd_grades)

    sub.add_parser("sync-claude").set_defaults(fn=cmd_sync_claude)
    sub.add_parser("doctor").set_defaults(fn=cmd_doctor)

    a = p.parse_args(argv)
    try:
        return a.fn(a)
    except Exception as e:
        if "--debug" in sys.argv:
            raise
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
