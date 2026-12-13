"""US versions beside the unchanged rules: stats, by year, Monte Carlo, the demo account (US 100,000, 1% risk, lot 1).
Reads out/us_trades.pkl and out/us_cells.json. Writes out/us_final.json and out/us_final.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
from us_cells import RULES, SPLIT, YEARS, sub  # noqa: E402


def versions(cells: dict) -> dict[str, list[tuple[str, str, str]]]:
    """rule -> [(name, variant, gate)] from the PREREG choices."""
    out = {}
    for r in RULES:
        o = cells[r]
        v = [("unchanged", "U", "all")]
        gk = "+".join(o["gate"]["S"]) if o["gate"]["excluded"] else None
        ex = o["exit"]["chosen"] if o["exit"]["chosen"] != "U" else None
        if gk:
            v.append(("gate", "U", gk))
        if ex:
            v.append((f"exit {ex}", ex, "all"))
        if gk and ex:
            v.append((f"gate+exit {ex}", ex, gk))
        out[r] = v
    return out


def main() -> None:
    t = pd.read_pickle(C.OUT / "us_trades.pkl")
    ex = pd.read_pickle(C.OUT / "us_gap_extra.pkl")  # D7: gap drift time stops 60 (E3) and 90 (E4)
    t = pd.concat([t, ex[ex.variant == "E4"]], ignore_index=True)  # only the design pick is read (DEVIATIONS D7)
    t["sig_day"] = pd.to_datetime(t["sig_day"])
    cells = json.load(open(C.OUT / "us_cells.json"))["rules"]
    out = {}
    L = ["# US versions (design = signals before 2018, validation = 2018 on)", ""]
    vers = versions(cells)
    vers["gap-drift"].append(("exit E4 (D7)", "E4", "all"))
    for r, vs in vers.items():
        out[r] = {}
        L += [f"## {r}", "| version | period | trades | win (BE) | mean R [2x] | PF | mean % | p5 | w/o top5% sym | MC mean R p5/50/95 | MC maxDD@1% p5/50/95 | P(-5R first) | acct 1x ret/DD | acct 2x ret/DD |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for name, var, gate in vs:
            for per in ("design", "validation"):
                a1, a2 = sub(t, r, var, gate, per, 1.0), sub(t, r, var, gate, per, 2.0)
                s = C.summary(a1, YEARS[per], r2=a2["r"].to_numpy(float))
                s["mc"] = C.monte_carlo(a1)
                acc = {}
                for k, a in ((1, a1), (2, a2)):
                    b = a.assign(entry_time=pd.to_datetime(a["entry_time"], utc=True), exit_time=pd.to_datetime(a["exit_time"], utc=True))
                    res = C.account(b, 100_000, 1, "us")
                    acc[f"{k}x"] = res
                s["account"] = acc
                s["by_year"] = {int(y): {"n": int(len(g)), "mean_r": round(float(g.r.mean()), 3)} for y, g in a1.groupby(a1.sig_day.dt.year)}
                s["by_regime"] = {lab: {"n": int((a1.regime == lab).sum()), "mean_r": round(float(a1[a1.regime == lab].r.mean()), 3) if (a1.regime == lab).any() else None} for lab in ("bull", "mixed", "bear")}
                out[r][f"{name}|{per}"] = s
                mc = s["mc"]
                L.append(f"| {name} ({var}, {gate}) | {per} | {s['trades']} | {s['win']:.0%} ({s['be_win']:.0%}) | {s['mean_r']:+.3f} [{s.get('mean_r_2x', float('nan')):+.3f}] | "
                         f"{s['pf']} | {s['mean_pct']:+.2f} | {s['p5']:+.3f} | {s.get('mean_r_wo_top5pct_sym')} | {mc.get('mean_r')} | {mc.get('max_dd')} | "
                         f"{mc.get('p_minus5_before_plus5')} | {acc['1x'].get('return_pct')} / {acc['1x'].get('max_drawdown_pct')} | {acc['2x'].get('return_pct')} / {acc['2x'].get('max_drawdown_pct')} |")
        L.append("")
        # by year of validation for the first two rows
    json.dump(out, open(C.OUT / "us_final.json", "w"), indent=1, default=str)
    (C.OUT / "us_final.md").write_text("\n".join(L))
    print("ok")


if __name__ == "__main__":
    main()
