"""design_results.json -> design_table.md (one row per version)."""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

d = json.loads((lib.OUT / "design_results.json").read_text())
L = ["| version | window | periods | coins/leg | Sharpe 1x | Sharpe 2x | t | max DD % | Sharpe ex top-10 coins | positive years | "
     "leg win % (break-even) | legs/yr | liquidations | price / funding / cost % | leak Sharpe | random pctile | verdict |",
     "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for n, r in d["versions"].items():
    lg, c = r["legs"], r.get("controls", {})
    yrs = " ".join(f"{y}:{v['ret_pct']:+.1f}" for y, v in r["years"].items())
    L.append(f"| {n} | {r['first']} to {r['last']} | {r['rebalances']} | {r['avg_coins_ranked']:.0f}/{r['avg_leg']:.1f} | "
             f"{r['sharpe_1x']:.2f} | {r['sharpe_2x']:.2f} | {r['t_1x']:.2f} | {r['max_dd_pct']:.1f} | "
             f"{r['sharpe_without_top10_coins']:.2f} | {yrs} | {lg['win_rate']*100:.1f} ({(lg['be_win_rate'] or 0)*100:.1f}) | "
             f"{lg['n'] / (((pd.Timestamp(r['last']) - pd.Timestamp(r['first'])).days + 7) / 365.25):.0f} | {r['liquidations']} | {r['sum_price_pct']:+.1f} / {r['sum_funding_pct']:+.1f} / {r['sum_cost_pct']:.1f} | "
             f"{r.get('leak_sharpe_1x', float('nan')):.2f} | {c.get('real_percentile_vs_random', float('nan')):.0f} | "
             f"{'PASS' if r['pass'] else 'fail: ' + ', '.join(k for k, v in r['gate'].items() if not v)} |")
e = d["H3b-flush-event"]
s = e.get("stats_1x", {})
if s.get("n"):
    c = e.get("controls", {})
    L += ["", "| H3b-flush-event | trades | entry days | coins | mean R 1x | mean R 2x | PF | win % (break-even) | t (day) | "
          "ex best 5 days sum R | ex best 10 coins sum R | trades/yr | control same day | control same coin | leak mean R | verdict |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
          f"| {e['window'][0]} to {e['window'][1]} | {s['n']} | {s['entry_days']} | {s['coins']} | {s['mean_R']:+.3f} | "
          f"{e['stats_2x']['mean_R']:+.3f} | {s['pf']:.2f} | {s['win_rate']*100:.1f} ({(s['be_win_rate'] or 0)*100:.1f}) | "
          f"{s['t_day_clustered']:.2f} | {s['without_best5_days_sum_R']:+.1f} | {s['without_best10_coins_sum_R']:+.1f} | "
          f"{s['trades_per_year']:.0f} | {c['same_day_other_coin']['mean_R']:+.3f} (t {c['same_day_other_coin']['welch_t_real_minus_control']:.2f}) | "
          f"{c['same_coin_random_day']['mean_R']:+.3f} (t {c['same_coin_random_day']['welch_t_real_minus_control']:.2f}) | "
          f"{e['leak'].get('mean_R', float('nan')):+.3f} | {'PASS' if e['pass'] else 'fail: ' + ', '.join(k for k, v in e['gate'].items() if not v)} |"]
h = d["H5_single_legs"]
L += ["", f"H5 single legs of {h['best']} (not counted): " + "; ".join(
    f"{k} Sharpe 1x {v['sharpe_1x']:.2f}, 2x {v['sharpe_2x']:.2f}, t {v['t_1x']:.2f}, total {v['total_pct_1x']:+.1f}%, max DD {v['max_dd_pct']:.1f}%"
    for k, v in h.items() if k != "best")]
(lib.OUT / "design_table.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
