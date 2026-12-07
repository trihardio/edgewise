"""design_cells.json -> design_table.md (every A cell and every exit version, one row each)."""
import json

import lib  # noqa: F401
from lib import OUT

J = json.load(open(OUT / "design_cells.json"))
H = ("| kind | side | cell | exit | fills | days | coins | win% | BE win% | R/fill 1x | 2x | R/plan | PF | t(day) | +yrs | "
     "2020 | 2021 | 2022 | 2023 | 2024H1 | ctrl R/plan real-ctrl | anyday same coins | no top5% coins | no top5 days | fails |")


def fmt(r: dict) -> str:
    if r.get("fills", 0) < 2:
        return f"| {r['kind']} | {r['side']} | {r['cell']} | {r['exit']} | {r.get('fills', 0)} | | | | | | | | | | | | | | | | | | | | |"
    py = r["per_year"]
    yrs = " | ".join(f"{py[str(y)]:+.3f}" if str(y) in py else "" for y in (2020, 2021, 2022, 2023, 2024))
    ctrl = f"{r['ctrl_real_r_plan'] - r['ctrl_r_plan']:+.3f} (n {r['ctrl_plans']})" if "ctrl_r_plan" in r else "n/a"
    fails = ",".join(k for k, v in r["gate"].items() if k != "pass" and v is not True) or "PASS"
    return (f"| {r['kind']} | {r['side']} | {r['cell']} | {r['exit']} | {r['fills']} | {r['days']} | {r['coins']} | "
            f"{r['win_pct']:.1f} | {r['be_win_pct']:.1f} | {r['r_fill']:+.3f} | {r['r_fill_2x']:+.3f} | {r['r_plan']:+.3f} | "
            f"{r['pf']:.2f} | {r['t_day']:+.2f} | {r['pos_years']} | {yrs} | {ctrl} | "
            f"{r.get('anyday_same_coins_r_fill', float('nan')):+.3f} | {r['r_fill_no_top5pct_coins']:+.3f} | {r['r_fill_no_top5_days']:+.3f} | {fails} |")


lines = [f"# Design (plans made 2020-01 to 2024-06), made {J['made_utc']}", f"Best A cell: {J['best_cell']}", "",
         "## A cells (exit = protect, the bot's live exit)", H, "|" + "---|" * 25]
lines += [fmt(r) for r in J["a_cells"]]
lines += ["", "## Exit versions (hold = no rule; b1 1R full; b2 4-bar +0.5R check; b3 close past level; b4 BE at +0.5R; prot = B5)",
          H, "|" + "---|" * 25]
lines += [fmt(r) for r in J["exits"]]
(OUT / "design_table.md").write_text("\n".join(lines) + "\n")
print(len(J["a_cells"]), "A rows,", len(J["exits"]), "exit rows")
