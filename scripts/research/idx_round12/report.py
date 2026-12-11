"""IDX round 12: build the vault backtest report from the result files (no number is typed by hand).

  .venv/bin/python scripts/research/idx_round12/report.py
Writes vault/40-Backtests/2026-12-10 IDX round 12 meta-labeling, exits and new families.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect import OUT, ROOT

DEST = ROOT / "vault" / "40-Backtests" / "2026-12-10 IDX round 12 meta-labeling, exits and new families.md"
SHORT = {"idx-52w-high-hold-v10": "52w v10", "idx-52w-high-hold-alt-v4": "52w Alt v4", "idx-calm-uptrend-v5": "Calm v5",
         "idx-elliott-wave3-swing-v11": "Elliott W3 v11", "idx-near-high-squeeze-release-momentum": "Squeeze",
         "idx-turtle-breakout-sweep": "Turtle"}


def j(name: str) -> dict:
    p = OUT / name
    return json.loads(p.read_text()) if p.exists() else {}


def s(d: dict) -> str:
    return f"{d['n']} | {d['win']} | {d['be_win']} | {d['exp']:+.3f} | {d['sum']:+.0f} | {d['pf']}"


def main() -> None:
    m, x, e, eh, t = j("meta_wf.json"), j("xsbook.json"), j("ear_design.json"), j("ear_holdout.json"), j("ticks.json")
    out = ["---", "type: backtest", "date: 2026-12-10", "market: idx", "status: done",
           "verdict: no version passed its pre-registered rule", "tags: [backtest, idx, round-12, meta-labeling, exits]",
           "source: claude", "updated: 2026-12-10", "---", "",
           "# IDX round 12: meta-labeling, managed exits and two new families (2026-12-10)", "",
           ("Tables for [[2026-12-10 IDX strategies round 12]]. Rules fixed before any result: "
           "`scripts/research/idx_round12/PREREG.md`. Bars: Yahoo daily, 2009-01-01 to 2026-11-27, today's All IDX "
           "listing (838 stocks, 830 with bars), the real engine, IDX fees 0.15% buy and 0.25% sell, 10 bps slippage a "
           "side, 100-share lots. Every number below is read from `data/results/research/idx_round12/*.json` by "
           "`scripts/research/idx_round12/report.py`."), ""]
    # meta
    out += ["## 1. Meta-labeling walk-forward (pass rule P1-P7)", "",
            (f"Samples: {m['samples']} plain trades of the six strategies (closed by the end of data); out-of-sample "
            f"(signals 2013-2026): {m['oos']}; share of winners {m['positives']}. One run."), "",
            "| Test year | Training trades | Test trades | Penalty chosen | Threshold |", "|---|---|---|---|---|"]
    out += [f"| {f['year']} | {f['train']} | {f['test']} | {f['lambda']:g} | {f['tau']} |" for f in m["folds"]]
    out += ["", "| Set | Trades | Win % | Break-even win % | Avg R | Total R | PF |", "|---|---|---|---|---|---|---|",
            f"| All out-of-sample trades | {s(m['all'])} |", f"| Taken by the model ({100 * m['share']:.1f}%) | {s(m['taken'])} |",
            "", (f"Expectancy difference, month-block bootstrap (2,000): 5th percentile {m['bootstrap_diff']['p05']:+.4f}R, "
            f"median {m['bootstrap_diff']['median']:+.4f}R, 95th {m['bootstrap_diff']['p95']:+.4f}R. Brier "
            f"{m['brier']} against {m['brier_base']} for the training base rate."), "",
            "| Period | All: trades, win %, avg R | Taken: trades, win %, avg R | Difference |", "|---|---|---|---|"]
    for k, v in m["periods"].items():
        out.append(f"| {k} | {v['all']['n']}, {v['all']['win']}, {v['all']['exp']:+.3f} | {v['taken']['n']}, "
                   f"{v['taken']['win']}, {v['taken']['exp']:+.3f} | {v['diff']:+.3f} |")
    out += ["", ("| Strategy | All: trades/yr, win % (BE), avg R, demo % (DD) | Taken: trades/yr, win % (BE), avg R, demo % (DD) "
            "| Gates all / taken |"), "|---|---|---|---|"]
    for k, v in m["strategies"].items():
        a, b = v["all"], v["taken"]
        out.append(f"| {SHORT[k]} | {a['per_year']}, {a['win']} ({a['be_win']}), {a['exp']:+.3f}, {v['demo_all']['ret']} "
                   f"({v['demo_all']['dd']}) | {b['per_year']}, {b['win']} ({b['be_win']}), {b['exp']:+.3f}, "
                   f"{v['demo_taken']['ret']} ({v['demo_taken']['dd']}) | {v['gates_all']['pass']} / {v['gates_taken']['pass']} |")
    out += ["", "Keep-share curve (shown, never chosen from):", "",
            "| Keep | Share | Trades | Win % | Avg R | Total R |", "|---|---|---|---|---|---|"]
    out += [f"| {q} | {v['share']} | {v['n']} | {v['win']} | {v['exp']:+.3f} | {v['sum']:+.0f} |" for q, v in m["keep_curve"].items()]
    out += ["", "Calibration (deciles of p): " + "; ".join(f"{c['predicted']:.3f} -> {c['observed']:.3f}" for c in m["calibration"]),
            "", "| Rule | Result |", "|---|---|"]
    out += [f"| {k} | {'pass' if v else 'FAIL'} |" for k, v in m["pass"].items()]
    out += ["", f"**Verdict: {m['verdict']}.** No model file is written (`config/metalabel/idx.json` absent), nothing wired.", ""]
    # exits
    ed = (OUT / "exits_design.md").read_text() if (OUT / "exits_design.md").exists() else ""
    out += ["## 2. Managed exits, design set (entries 2018-2026), round 6 selection rule", "",
            "No version was kept, so no holdout look was taken.", ed]
    # ticks
    out += ["## 3. One IDX tick of slippage a side instead of 10 bps (plain versions)", "",
            ("| Strategy, entries | Trades | 10 bps: avg R, win %, PF, demo %, gates | 1 tick: avg R, win %, PF, demo %, pooled DD %, gates "
            "| Median tick |"), "|---|---|---|---|---|"]
    for k, v in t.items():
        b, tk = v["bps"], v["tick"]
        name = k.replace("idx-", "")
        out.append(f"| {name} | {b['n']} | {b['exp']:+.3f}, {b['win']}, {b['pf']}, {b['demo']}, {b['gates']} | {tk['exp']:+.3f}, "
                   f"{tk['win']}, {tk['pf']}, {tk['demo']}, {tk['dd']}, {tk['gates']} | {v['median_tick_bps']} bps |")
    out += ["", ("Gates here: 100 trades, PF 1.3, +0.15R, the 1%-a-trade pooled drawdown within 25%, positive at 2x costs, "
            "Monte Carlo DD95 within 35% (no OOS/IS split: these are whole windows)."), ""]
    # N1
    if x:
        out += ["## 4. N1: weekly cross-sectional book ranked by a learned score (2012-2026, one run)", "",
                ("| Book | CAGR % | Benchmark CAGR % | Sharpe | Max DD % | Excess 2012-2018 | Excess 2019-2026 | Trades | Trade win % "
                "| Avg trade % | Weeks in cash | Pass |"), "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for k in ("B1", "B2"):
            b = x[k]
            out.append(f"| {k} | {b['cagr']} | {b['bench_cagr']} | {b['sharpe']} | {b['max_dd']} | {b['excess_2012_2018']} | "
                       f"{b['excess_2019_2026']} | {b['trades']} | {b['trade_win']} | {b['trade_avg_pct']} | {b['in_cash_weeks']} | {b['pass']} |")
        out += ["", "B1 by year (%): " + ", ".join(f"{y} {v}" for y, v in x["B1"]["by_year"].items()),
                "", "B2 by year (%): " + ", ".join(f"{y} {v}" for y, v in x["B2"]["by_year"].items()), ""]
    # N2
    if e:
        out += ["## 5. N2: drift after the earnings-announcement return (idx.id filing dates)", "",
                (f"Design events (d1 2019-07-01 to 2023-12-31, Rp 1 bn a day): {e['events']}; EAR quantiles "
                f"{e['ear_quantiles']}; median days from filing to d1 {e['median_gap_days']}."), "",
                "| Cell (EAR / hold) | Trades | a year | Win % (BE) | Avg R | Avg R, 1 tick | PF | Avg % | Demo % (DD) | Control avg % | Pass |",
                "|---|---|---|---|---|---|---|---|---|---|---|"]
        for k, v in e["cells"].items():
            a, c = v["trades"], v["control"]
            out.append(f"| {k} | {a['n']} | {a.get('per_year')} | {a.get('win')} ({a.get('be_win')}) | {a.get('exp', 0):+.3f} | "
                       f"{a.get('exp_tick', 0):+.3f} | {a.get('pf')} | {a.get('avg_pct')} | {a.get('demo')} ({a.get('demo_dd')}) | "
                       f"{c.get('avg_pct')} | {v['pass']} |")
        out += ["", f"Best design cell: {e.get('best')}."]
        if eh:
            k = next(iter(eh["cells"]))
            a = eh["cells"][k]["trades"]
            out += ["", (f"Holdout (2024-01-01 to 2026-11-27), one look at {k}: {a['n']} trades, win {a.get('win')}% "
                    f"(break-even {a.get('be_win')}%), {a.get('exp', 0):+.3f}R ({a.get('exp_tick', 0):+.3f}R with 1 tick), "
                    f"PF {a.get('pf')}, demo {a.get('demo')}%; control avg {eh['cells'][k]['control'].get('avg_pct')}%. "
                    f"Pass: {eh['pass']}.")]
        out.append("")
    # anatomy
    an = (OUT / "anatomy.md").read_text() if (OUT / "anatomy.md").exists() else ""
    out += ["## 6. Trade anatomy of the six plain strategies (descriptive)", "", an]
    DEST.write_text("\n".join(out) + "\n")
    print(f"wrote {DEST.relative_to(ROOT)} ({len(out)} lines)")


if __name__ == "__main__":
    main()
