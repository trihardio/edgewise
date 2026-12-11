import json
import w1_common as w
m = json.load(open(w.OUT / "metrics.json"))
ms = json.load(open(w.OUT / "metrics_scaled.json"))
L = []
def row(s, a):
    d = a.get("demo", {})
    return (f"| {s} | {a['n']} | {a['per_year']} | {a['win_pct']} | {a['be_win_pct']} | {a['mean_r']:+.3f} | {a['mean_pct']:+.2f} | {a['hit3_pct']} | "
            f"{a['pf']} | {d.get('return_pct'):+.1f} / {d.get('max_drawdown_pct')} | {a['boot_p5']:+.3f} | {a['no_best5_mean_r']:+.3f} | {a.get('x2_mean_r'):+.3f} |")
hdr = ("| strategy | trades | /yr | win% | BE win% | mean R | net %/trade | >=+3% net | PF | demo ret / maxDD % | boot p5 R | no best 5% stocks R | 2x cost R |\n"
       "|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for win in ("replay", "design"):
    for u, nm in (("A", "point-in-time top 60"), ("B", "all stocks >= Rp 5 bn floor")):
        L.append(f"\n### {win} window {m[win]['measure_start']}..{m[win]['end']} ({m[win]['years']} y), universe {u}: {nm}\n{hdr}")
        for s, d in m[win]["strat"].items():
            a = d[u]
            if a.get("n"):
                L.append(row(s, a) + (f" {a['verdict']}" if "verdict" in a else ""))
L.append("\n### by entry year, universe A: n / mean R / win%")
for win in ("replay", "design"):
    for s, d in m[win]["strat"].items():
        a = d["A"]
        L.append(f"- {win} {s}: " + "; ".join(f"{y}: {v['n']}/{v['mean_r']:+.2f}/{v['win_pct']:.0f}%" for y, v in a["by_year"].items()))
L.append("\n### cleaning counts (universe A, 1x): jump-span dropped / ARA entry dropped / exits shifted off an ARB-locked bar (net R change)")
for win in ("replay", "design"):
    L.append(f"- {win}: " + "; ".join(f"{s[:12]} {d['A']['clean']['jump_span']}/{d['A']['clean']['lock_entry']}/{d['A']['clean']['exit_shifted']} ({d['A']['clean']['shift_cost_r']:+.1f}R)" for s, d in m[win]['strat'].items()))
L.append("\n### clock diagnostic (NOT a verdict): replay A with every bar window rescaled by 6/7")
for s, d in ms["replay"]["strat"].items():
    a = d["A"]; b = m["replay"]["strat"][s]["A"]
    L.append(f"- {s}: frozen n {b['n']} R {b['mean_r']:+.3f} PF {b['pf']} | scaled n {a['n']} R {a['mean_r']:+.3f} PF {a['pf']} p5 {a['boot_p5']:+.3f} 2x {a['x2_mean_r']:+.3f} -> {a['verdict']}")
open(w.HERE / "tables.md", "w").write("\n".join(L))
print(len("\n".join(L)))
