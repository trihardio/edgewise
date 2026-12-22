"""Writes out/tables.md from out/eval_design.json and out/eval_valid.json (S1 v0 = v1..v5; S2 v0, v1 = v2..v5)."""
import json
import base as B
D = json.loads((B.OUT / "eval_design.json").read_text())
V = json.loads((B.OUT / "eval_valid.json").read_text())
L = []
def blk(name, x):
    s, s2, mc, c, dm = x["s"], x["s2x"], x["mc"], x["controls"], x["demo"]
    L.append(f"| {name} | {s['n']} / {x['days']} / {x['n_yr']} | {s['win']:.3f} / {s['be_win']:.3f} | {s['mean_r']:+.4f} / {s2['mean_r']:+.4f} / {x['gross']:+.4f} | {s['pf']:.3f} / {s2['pf']:.3f} | "
             f"{c['random']:+.4f} / {c['shift']:+.4f} | {x['wo'].get('wo_best_inst', float('nan')):+.4f} / {x['wo']['wo_best10_days']:+.4f} | "
             f"{mc['mean_r'][0]:+.3f} / {mc['mean_r'][1]:+.3f} / {mc['mean_r'][2]:+.3f} | {mc['dd_0_25'][2]:.1f} / {mc['dd_1'][2]:.1f} | "
             + " | ".join(f"{dm[k]['ret_yr']:+.2f} / {dm[k]['max_dd_pct']:.1f}{' H' if dm[k]['halted'] else ''}" for k in ("0.25%_1x", "0.25%_2x", "1.0%_1x", "1.0%_2x")) + " |")
L.append("| version / split | trades / days / a year | win / BE win | mean R 1x / 2x / gross | PF 1x / 2x | control random / shift | w/o best inst / best 10 days | boot mean R 5/50/95 | MC dd95 0.25% / 1% | demo 0.25% 1x %/yr / dd | 0.25% 2x | 1% 1x | 1% 2x |")
L.append("|" + "---|" * 14)
for k in ("S1_v0", "S2_v0", "S2_v1"):
    blk(k + " design", D[k]); blk(k + " VALID", V[k])
L.append("\n(H = halted by the 15% drawdown rule; return a year from the demo end equity, design 6.0 years, validation 2023-01-01..last bar)\n")
for k in ("S1_v0", "S2_v0", "S2_v1"):
    for sp, X in (("design", D), ("VALID", V)):
        x = X[k]
        y1 = {r['entry_t']: (r['n'], r['mean_r']) for r in x['years']}
        y2 = {r['entry_t']: r['mean_r'] for r in x['years_2x']}
        L.append(f"- {k} {sp} years (n, 1x, 2x): " + "; ".join(f"{y} {v[0]} {v[1]:+.3f} {y2.get(y, float('nan')):+.3f}" for y, v in y1.items()))
        L.append(f"  regimes (n, 1x | 2x): " + "; ".join(f"{r} {v[0]} {v[1]:+.3f} | {x['regime_2x'].get(r, [0, float('nan')])[1]:+.3f}" for r, v in x['regime'].items()))
        L.append(f"  by instrument: " + "; ".join(f"{i} {v['n']} {v['mean_r']:+.4f} PF {v['pf']:.3f}" for i, v in x['by_inst'].items()))
for k in ("S1_v0", "S2_v0", "S2_v1"):
    tb = lambda d: {kk: v in (True, "True") for kk, v in d.items()}  # noqa: E731  (json stores numpy bools as text)
    pr, g = tb(V[k]["paper_route"]), tb(V[k]["grade_b"])
    L.append(f"\n**{k} paper route ({sum(v for kk, v in pr.items() if kk != 'paper_route_pass')}/13):** " + ", ".join(f"{kk} {'yes' if v else 'NO'}" for kk, v in pr.items()))
    L.append(f"**{k} grade-B gates (validation, dd at 1% risk):** " + ", ".join(f"{kk} {'yes' if v else 'NO'}" for kk, v in g.items()) + f"; valid max dd at 1% {V[k]['s']['max_dd_pct']}%, MC dd95 {V[k]['mc']['dd_1'][2]}%")
(B.OUT / "tables.md").write_text("\n".join(L) + "\n")
print("ok")
