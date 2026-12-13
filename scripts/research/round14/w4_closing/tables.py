"""Step 6: report tables from the DESIGN results only (design.json + design-period trades). Writes tables.md."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import core, controls

d = json.load(open(core.HERE / "design.json"))
r2 = json.load(open(core.HERE / "r2x.json"))
CELLS = list(d)
t = pd.read_parquet(core.WORK / "trades.parquet")
t = t[(t["date"] <= core.DESIGN_END) & (t["cell"] != "DROP_corp")]
controls.load_shared()
t["regime"] = [controls.regime_of(x) for x in t["date"]]
t["year"] = t["date"].dt.year
L = []
L.append("### Table 1: every version, design period (strict set: the full order fits the volume gate; entry C is not gated)\n")
L.append("| Version | Trades | Per year | Fill rate | Win % | Break-even % | Mean R | p05 | PF | Net % | Gross % | Share >= +3% | Planned R:R | Demo DD 1% risk | Time exits locked |")
L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for c in CELLS:
    m = d[c]["metrics"]
    L.append(f"| {c} | {m['n']} | {m['per_month'] * 12:.0f} | {m['fill_rate']:.0%} | {m['win']:.1%} | {m['be_win']:.1%} | {m['meanR']:+.3f} | {m['p05']:+.3f} | {m['pf']:.2f} | {m['net_pct']:+.2f} | {m['gross_pct']:+.2f} | {m['share3']:.1%} | {m['rr_plan']:.2f} | {m['dd100']:.0%} | {m['locked_time_exit']} |")
L.append("\n### Table 2: costs, controls and robustness, design period\n")
L.append("| Version | Mean R at 2x (this prereg) | Mean R at 2x (round-13 style) | PF at 2x | Net % at 2x | Mean R w/o best 5% symbols | All signals (ungated) mean R, n | Control (a) mean / p95 | Control (b) mean / p95 | Gates failed |")
L.append("|---|---|---|---|---|---|---|---|---|---|")
for c in CELLS:
    m, k = d[c]["metrics"], d[c]["controls"]
    fail = ", ".join(x for x, v in d[c]["gates"].items() if not v) or "none"
    L.append(f"| {c} | {m['meanR2x']:+.3f} | {r2[c]['meanR_2x_r13style']:+.3f} | {m['pf2x']:.2f} | {m['net_pct2x']:+.2f} | {m['meanR_no_best5']:+.3f} | {d[c]['all_signals_meanR']:+.3f}, {d[c]['all_signals_n']} | {k['a_mean']:+.3f} / {k['a_p95']:+.3f} | {k['b_mean']:+.3f} / {k['b_p95']:+.3f} | {fail} |")
L.append("\n### Table 3: by year and by regime label of the signal day (strict set, mean R and trades; design period only)\n")
L.append("| Version | 2021 (Nov-Dec) | 2022 (Jan-Jun) | bull | mixed | bear |")
L.append("|---|---|---|---|---|---|")
for c in CELLS:
    s = t[(t["cell"] == c) & (t["gate"])]
    f = lambda x: f"{x.R.mean():+.2f} ({len(x)})" if len(x) else "none"
    L.append(f"| {c} | {f(s[s.year == 2021])} | {f(s[s.year == 2022])} | {f(s[s.regime == 'bull'])} | {f(s[s.regime == 'mixed'])} | {f(s[s.regime == 'bear'])} |")
# drops: signal days with a markdown >= 1.5% whose first bar at or after 15:00 is not the 15:00 bar
dd = pd.read_parquet(core.WORK / "days.parquet")
U = core.universe(dd)
dd = dd[pd.Series([(r.date in U.get(r.code, {})) for r in dd.itertuples()], index=dd.index) & dd.last_c.notna() & dd.cprint.notna() & (dd.date <= core.DESIGN_END)]
md = 100 * (dd.last_c - dd.cprint) / dd.last_c
dr = dd[(md >= 1.5)]
L.append(f"\nDesign-period U-days with a markdown of at least 1.5% to a print that is not in the 15:00 bar (dropped, no auction bar): {int((dr.cp_mod != 900).sum())} of {len(dr)}.")
open(core.HERE / "tables.md", "w").write("\n".join(L) + "\n")
print(len(L), "lines;", L[-1][:200])
