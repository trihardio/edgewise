"""Append a pass's results block to PASSES.md: python passlog.py <x1|x2> <k>"""
import json
import sys

import lib

s, k = sys.argv[1], int(sys.argv[2])
r = json.loads((lib.HERE / "out" / "passes" / f"p{k}_{s}.json").read_text())
f = lambda d: (f"{d['ret_yr']:+.3f}%/yr, dd {d['dd']:.2f}%, {d['n_yr']} tr/yr, {d['meanR']:+.4f}R"  # noqa: E731
               + (", HALTED" if d.get("halted") else "") + f" (no-halt {d.get('ret_yr_nohalt', float('nan')):+.2f}%/yr)")
L = [f"", f"### X{s[1]} pass {k} results (run {r['time']})", f"Parent {r['parent']}: choose {f(r['parent_choose'])}; check {f(r['parent_check'])}."]
for c in r["candidates"]:
    L.append(f"- {c['name']}: choose {f(c['choose'])}; meets the choose rule: {c['qualifies'] or 'no'}")
if r.get("pick"):
    L.append(f"Pick {r['pick']} (qualified on {r['qualified_on']}); check {f(r['pick_check'])}; same way on check: "
             f"{r['check_same_way']}; check trades kept: {r['check_trades_ok']}. **Pass {k} counted: {r['counted']}.**")
else:
    L.append(f"No candidate met the choose rule; best candidate {r['best']}. **Pass {k}: no change found** (not run on check).")
with open(lib.HERE / "PASSES.md", "a", encoding="utf-8") as fh:
    fh.write("\n".join(L) + "\n")
print("\n".join(L[-2:])[:600])
