"""Compact table of a results JSON (design.json or holdout.json): one line per cell and window."""
import json, sys
from pathlib import Path
OUT = Path(__file__).resolve().parents[4] / "data/results/research/idx_round13/w3_events"
r = json.load(open(OUT / sys.argv[1]))
cells = [c for c in r if not sys.argv[2:] or any(c.startswith(p) for p in sys.argv[2:])]
lines = []
for c in cells:
    e = r[c]
    for w in ("design", "validation", "pooled", "holdout"):
        x = e.get(w)
        if not x:
            continue
        if not x.get("trades"):
            lines.append(f"{c} {w[:3]} 0"); continue
        a, b = x["ctrl_a_same_sym"]["mean_r"], x["ctrl_b_same_day"]["mean_r"]
        lines.append(f"{c} {w[:3]} n{x['trades']} d{x['days']} R{x['mean_r']:+.3f} w{x['win_pct']}/{x['breakeven_win_pct']} "
                     f"pf{x['pf']} p5{x['boot_p5_r']:+.3f} 2x{x['mean_r_2x']:+.3f} wb{x['without_best5pct_syms']:+.3f} "
                     f"a{a if a is None else f'{a:+.3f}'} b{b if b is None else f'{b:+.3f}'} net{x['mean_net_pct']:+.2f} h{x['hit_3pct']}")
txt = "\n".join(lines)
(OUT / (sys.argv[1].replace(".json", "_table.txt"))).write_text(txt) if not sys.argv[2:] else None
print(txt)
