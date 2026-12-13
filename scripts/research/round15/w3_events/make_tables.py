"""Markdown tables for report.md from the out/*.json files (no number typed by hand).
  .venv/bin/python -I scripts/research/round15/w3_events/make_tables.py
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"


def g(d, *ks, default="-"):
    for k in ks:
        if not isinstance(d, dict) or k not in d or d[k] is None:
            return default
        d = d[k]
    return d


def main():
    L = []
    A = json.loads((OUT / "partA_result.json").read_text())
    L.append(f"### Part A: Delisting Notice Short entry timing ({A['events']} events with every cell; R = net / 2 ATR)\n")
    L.append("| Cell | Design n | Design R 1x / 2x | Valid. n / days | Win % (BE) | Valid. R 1x / 2x | PF 1x | Boot 5th 1x | "
             "2023 / 2024 / 2025 / 2026 (1x) | Bull / mixed / bear (valid., 1x) | Stops |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for c in ("A-H", "A-R", "A-B", "A-L1", "A-L2", "A-L5", "A-L15", "A-L30", "A-L60"):
        x1, x2 = A["cells"][f"{c}|1x"], A["cells"][f"{c}|2x"]
        v1, v2, d1, d2 = x1["validation"], x2["validation"], x1["design"], x2["design"]
        yr = " / ".join(str(x1["by_year"].get(y, "-")) for y in ("2023", "2024", "2025", "2026"))
        rg = " / ".join(str(g(x1, "by_regime_val", r, default=["-", "-"])[1]) for r in ("bull", "mixed", "bear"))
        L.append(f"| {c} | {d1['n']} | {d1['mean']} / {d2['mean']} | {v1['n']} / {v1['days']} | {v1['win']} ({v1['be_win']}) | "
                 f"{v1['mean']} / {v2['mean']} | {v1['pf']} | {v1['boot5']} | {yr} | {rg} | {x1['stops']} |")
    L.append("\nPaired differences (mean R difference per event, day-clustered bootstrap 5th percentile):\n")
    L.append("| Pair | Cost | Design n, diff, 5th | Validation n, diff, 5th |")
    L.append("|---|---|---|---|")
    P = A["paired"]
    for pr in ("A-L1-A-B", "A-L2-A-B", "A-L1-A-H", "A-R-A-H", "A-B-A-H"):
        for k in ("1x", "2x"):
            L.append(f"| {pr} | {k} | {P.get(f'{pr}|{k}|design')} | {P.get(f'{pr}|{k}|validation')} |")
    M = json.loads((OUT / "partA_mc_demo.json").read_text())
    L.append("\n### Part A: Monte Carlo (validation, 5,000 day-clustered draws) and demo account (100,000 USDT)\n")
    L.append("| Cell | Cost | Mean R 5/50/95 | Total R 5/50/95 | Max DD % at 0.25% (5/50/95) | Max DD % at 1% (5/50/95) | "
             "P(-5R before +5R) | Demo 0.25%: final / max DD | Demo 1%: final / max DD / taken | Shuffled 1% | No best 3 coins | No best 10 days |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for key, d in M.items():
        c, k = key.split("|")
        mc = d["mc"]
        L.append(f"| {c} | {k} | {mc['mean_R']} | {mc['total_R']} | {mc['maxdd_pct_0.25']} | {mc['maxdd_pct_1']} | "
                 f"{mc['p_minus5_before_plus5']} | {d['demo_0.25']['final_pct']}% / {d['demo_0.25']['max_dd_pct']}% | "
                 f"{d['demo_1.0']['final_pct']}% / {d['demo_1.0']['max_dd_pct']}% / {d['demo_1.0']['taken']} | "
                 f"{d['demo_1.0_shuffled']['final_pct']}% / {d['demo_1.0_shuffled']['max_dd_pct']}% | "
                 f"{d['without_best3_coins']} | {d['without_best10_days']} |")
    B = {**json.loads((OUT / "partB_round1.json").read_text()), **json.loads((OUT / "partB_round2.json").read_text())}
    L.append("\n### Part B: every version (R = net / stop distance; unfilled limit / stop orders count as 0R)\n")
    L.append("| Version | Design n / days | Win % (BE) | Design R 1x / 2x | PF 1x | Boot 5th 1x | Valid. n / days | Valid. R 1x / 2x | "
             "PF 1x | By year (n, R 1x) | Regime, design (n, R) | Regime, valid. (n, R) | 2023-24 / 2025-26 R 1x (secondary) | Fill |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    order = [f"V{i}" for i in range(1, 16)] + [f"R2-{i}" for i in range(1, 7)]
    for v in order:
        x1, x2 = B.get(f"{v}|1x"), B.get(f"{v}|2x")
        if not x1:
            continue
        d1, d2, v1, v2 = x1["design"], x2["design"], x1["validation"], x2["validation"]
        yr = "; ".join(f"{y}: {n}, {r}" for y, (n, r) in x1["by_year"].items())
        rd = "; ".join(f"{r}: {n}, {m}" for r, (n, m) in x1["regime_design"].items()) or "-"
        rv = "; ".join(f"{r}: {n}, {m}" for r, (n, m) in x1["regime_validation"].items()) or "-"
        sec = f"{g(x1, 'secondary_2023_24', 'mean')} / {g(x1, 'secondary_2025_26', 'mean')}" if v in {f"V{i}" for i in range(7, 16)} else "-"
        L.append(f"| {v} | {g(d1, 'n', default=0)} / {g(d1, 'days', default=0)} | {g(d1, 'win')} ({g(d1, 'be_win')}) / "
                 f"{g(v1, 'win')} ({g(v1, 'be_win')}) | {g(d1, 'mean')} / {g(d2, 'mean')} | {g(d1, 'pf')} | {g(d1, 'boot5')} | "
                 f"{g(v1, 'n', default=0)} / {g(v1, 'days', default=0)} | {g(v1, 'mean')} / {g(v2, 'mean')} | {g(v1, 'pf')} | {yr} | "
                 f"{rd} | {rv} | {sec} | {x1['fill_rate']} |")
    cf = OUT / "controls.json"
    if cf.exists():
        C = json.loads(cf.read_text())
        L.append("\n### Controls ((a) random same coin, same minute of day, same regime, 5 draws; (b) shifted 1-7 days, 3 draws)\n")
        L.append("| Version / cost / control | Events | Event mean R | Control mean R (draws) | Margin | Margin boot 5th |")
        L.append("|---|---|---|---|---|---|")
        for key, d in C.items():
            L.append(f"| {key} | {d['events']} | {d['event_mean']} | {d['control_mean']} ({d['draws']}) | {d['margin']} | {d['margin_boot5']} |")
    (OUT / "tables.md").write_text("\n".join(L) + "\n")
    print("lines", len(L))


if __name__ == "__main__":
    main()
