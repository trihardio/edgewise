"""Validation and Monte Carlo tables (markdown) from out/validation.json -> out/val_table.md."""
import json

import lib
from tables import desc, f

res = json.loads((lib.OUT / "validation.json").read_text())
L = ["| Read | Version | Trades | Win | BE win | Mean R 1x | Mean R 2x | PF | Boot 5th | Net %/tr | Trades/yr | BTC R | ETH R "
     "| No top-10 days | 2023 | 2024 | 2025 | 2026 | Bull | Mixed | Bear | Fast bear | Ctrl a mean / p95 | Ctrl b mean / p95 | Validation verdict |",
     "|" + "---|" * 25]
for r in res:
    s, s2, c = r["s1"], r["s2"], r["cells"]
    y = lambda k: f"{c['year'][str(k)]['meanR']:+.3f} ({c['year'][str(k)]['n']})" if str(k) in c["year"] else "-"
    g = lambda d, k: f"{d[k]['meanR']:+.3f} ({d[k]['n']})" if k in d else "-"
    fails = [k for k, x in r["check"].items() if k not in ("PASS", "years") and not x]
    L.append(f"| {r['v']['id']} | {desc(r['v'])} | {s['n']} | {s['win']:.3f} | {s['be_win']:.3f} | {f(s['meanR'])} | "
             f"{f(s2['meanR'])} | {s['pf']:.2f} | {f(s['boot5'])} | {s['net_pct']:+.3f} | {s['per_year']:.0f} | "
             f"{f(s['by_sym']['BTC'])} | {f(s['by_sym']['ETH'])} | {f(s['noTop10d'])} | {y(2023)} | {y(2024)} | {y(2025)} | "
             f"{y(2026)} | {g(c['regime'], 'bull')} | {g(c['regime'], 'mixed')} | {g(c['regime'], 'bear')} | "
             f"{g(c['fast'], '1.0')} | {r['ctrl_a_mean_p95'][0]:+.3f} / {r['ctrl_a_mean_p95'][1]:+.3f} | "
             f"{r['ctrl_b_mean_p95'][0]:+.3f} / {r['ctrl_b_mean_p95'][1]:+.3f} | "
             f"{'PASS' if r['check']['PASS'] else 'fail: ' + ', '.join(fails)} |")
L += ["", "| Read | Split | Mean R 5/50/95 | Total R 5/50/95 | Max DD at 0.25% 5/50/95 | Max DD at 1% 5/50/95 | P(-5R before +5R) |",
      "|---|---|---|---|---|---|---|"]
for r in res:
    for k in ("mc_design", "mc_validation"):
        m = r[k]
        L.append(f"| {r['v']['id']} | {k[3:]} | {m['meanR_5_50_95']} | {m['totalR_5_50_95']} | {m['maxDD_pct_0.25_5_50_95']} | "
                 f"{m['maxDD_pct_1_5_50_95']} | {m['P(-5R before +5R)']:.3f} |")
L += ["", "| Read | Split | Costs | Risk | Trades | Skipped by limits | Total % | Max DD % | Same-day shuffle DD p5 | Trades/yr "
      "| 15% halt hit | Trades needing > 3x leverage |", "|" + "---|" * 12]
for r in res:
    for k, d in r["demo"].items():
        sp, kk, rk = k.split("_")
        L.append(f"| {r['v']['id']} | {sp} | {kk[1:]}x | {rk[4:]}% | {d['trades']} | {d['skipped_by_limits']} | {d['total_pct']:+.2f} | "
                 f"{d['max_dd_pct']:.2f} | {d.get('max_dd_pct_sameday_shuffle_p5_worst', '-')} | {d['trades_per_year']} | "
                 f"{d['drawdown_halt_15pct_hit'] or 'no'} | {d['share_trades_leverage_gt_3x']:.1%} |")
(lib.OUT / "val_table.md").write_text("\n".join(L) + "\n")
print(len(L))
