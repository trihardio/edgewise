"""Markdown tables for report.md from out/*.json. Writes out/tables.md."""
import json

import bc

J = lambda f: json.loads((bc.OUT / f).read_text())  # noqa: E731
lag, ch, bk, rl, rd, se = J("lag.json"), J("choice.json"), J("book.json"), J("rules_limit.json"), J("rules_daily.json"), J("sens.json")
L = []
L.append("## A. Candidate labels and the choice (design = before 2022)\n")
L.append("| label | rule | design mean lag d | val tops / bottoms lag d | bear days % design / val | BTC 60d before entry, median % | bear runs BTC rose % | P1 design delta 1x / 2x (pp) | eligible | now bear since |")
L.append("|---|---|---|---|---|---|---|---|---|---|")
for r in lag["labels"]:
    c = ch["criterion"][r["label"]]
    L.append(f"| {r['label']} | {r['name']} | {r['design_mean_lag']} | {r['val_top_lag']} / {r['val_bottom_lag']} | "
             f"{r['bear_share_design']} / {r['bear_share_val']} | {round(r['median_pre60'], 1)} | {r['share_runs_btc_rose']} | "
             f"{c['d1']:+.2f} / {c['d2']:+.2f} | {'yes' if c['eligible'] else 'no'} | {r['first_day_of_current_state']} |")
L.append(f"\nChosen: **{ch['chosen']}**.\n")
P = bk["policies"]
L.append("## B. The live book by policy (100,000 demo; % of the demo; DD = max drawdown)\n")
L.append("| policy | window | total 1x | total 2x | vs P0 1x / 2x | DD 1x / 2x | swing % (fills, mean R) | LDS % (n, R) | DNS % (n, R) |")
L.append("|---|---|---|---|---|---|---|---|---|")
for nm, r in P.items():
    for w in ("design", "validation"):
        x, b = r[w], P["P0"][w]
        L.append(f"| {nm} | {w} | {x['pct_1x']:+.2f} | {x['pct_2x']:+.2f} | {x['pct_1x'] - b['pct_1x']:+.2f} / {x['pct_2x'] - b['pct_2x']:+.2f} | "
                 f"{x['dd_1x']} / {x['dd_2x']} | {x['swing_pct']:+.2f} ({x['swing_fills']}, {x['swing_meanR']}) | "
                 f"{x['lds_pct']:+.2f} ({int(x['lds_fills'])}, {x['lds_meanR']}) | {x['dns_pct']:+.2f} ({int(x['dns_fills'])}, {x['dns_meanR']}) |")
eps = [k for k in P["P0"] if k not in ("design", "validation", "by_state_val", "by_state_design", "no_refill")]
L.append("\n## C. Per validation episode, % of the demo 1x / 2x (signal days in the episode)\n")
L.append("| episode | " + " | ".join(P) + " |")
L.append("|---|" + "---|" * len(P))
for e in eps:
    L.append(f"| {e} | " + " | ".join(f"{P[n][e]['pct_1x']:+.2f} / {P[n][e]['pct_2x']:+.2f}" for n in P) + " |")
L.append("\n## D. Where each switch saves or costs: policy minus P0, pp 1x / 2x (days in state)\n")
L.append("| policy | window | " + " | ".join(["shared bull", "shared mixed", "shared bear", f"{bk['label_used']} bear", f"{bk['label_used']} not"]) + " |")
L.append("|---|---|---|---|---|---|---|")
for nm, r in P.items():
    if nm == "P0":
        continue
    for w, key in (("validation", "by_state_val"), ("design", "by_state_design")):
        s = r[key]
        cells = [s.get(k) for k in ("shared:bull", "shared:mixed", "shared:bear", "fast:bear", "fast:not")]
        L.append(f"| {nm} | {w} | " + " | ".join(f"{c[0]:+.2f} / {c[1]:+.2f} ({c[2]})" if c else "" for c in cells) + " |")
L.append("\nNo-refill sensitivity (switched-off slots not traded): " + "; ".join(
    f"{n}: design {P[n]['no_refill']['design']['pct_1x']:+.2f}, validation {P[n]['no_refill']['validation']['pct_1x']:+.2f} / "
    f"{P[n]['no_refill']['validation']['pct_2x']:+.2f}" for n in ("P1f", "P3f")) + f" (P0: {P['P0']['design']['pct_1x']:+.2f}, "
    f"{P['P0']['validation']['pct_1x']:+.2f} / {P['P0']['validation']['pct_2x']:+.2f}).\n")
L.append("Deviation 1, L3 cut sensitivity under P1 (pp vs P0, 1x / 2x; DD 1x / 2x): " + "; ".join(
    f"cut {k}: design {v['design'][0]:+.2f} / {v['design'][1]:+.2f}, validation {v['validation'][0]:+.2f} / {v['validation'][1]:+.2f} "
    f"(DD {v['validation'][2]} / {v['validation'][3]})" for k, v in se["cuts"].items()) + ".\n")
L.append("## E. Every label under P1 and P3 (descriptive; only the chosen label is a choice)\n")
L.append("| policy label | design delta 1x | validation delta 1x | validation delta 2x | validation DD 1x |")
L.append("|---|---|---|---|---|")
for k, v in bk["all_labels"].items():
    L.append(f"| {k} | {v['design_delta_1x']:+.2f} | {v['val_delta_1x']:+.2f} | {v['val_delta_2x']:+.2f} | {v['val_dd_1x']} |")
L.append("\n## F. New rules gated by the chosen label (paper-route pass rule)\n")
L.append("| version | rule (parent) | design n (days) mean [2x] PF b5 | design pass | validation n (days) mean [2x] PF, ex best 3 coins+10 days | failed validation items | live fast episode |")
L.append("|---|---|---|---|---|---|---|")
names = {"N1": "swing limit shorts, fast-bear (bear-only short limit plans)", "N2": "intraday limit shorts, fast-bear (same)",
         "N3": "F1.1 rally-fade short, fast-bear (W2 F1)", "N4": "F1.7 bounce fade, fast-bear (W2 F1)",
         "N5": "F4.1 20d breakdown short, fast-bear (W2 F4)", "N6": "F4.3 55d breakdown short, fast-bear (W2 F4)",
         "N7": "F4.1, fast-bear and not shared-bear (W2 F4)", "N8": "F1.1, fast-bear and not shared-bear (W2 F1)"}
allr = {**rl["results"], **rd["results"]}
for k in sorted(allr):
    x = allr[k]
    d, v = x["design"], x["validation"]
    fd = lambda c: f"{c['n']} ({c['days']}) {c['mean']:+.3f} [{c['mean2']:+.3f}] {c['pf']} b5 {c['b5']:+.3f}" if c.get("n") else "0"  # noqa: E731
    fails = [i for i, ok in (x.get("val_items") or {}).items() if not ok]
    live = x.get("live_dec") or dict(zip(("n", "mean"), v.get("eps", {}).get("2026-11-13..2026-12-11", ["", ""])))
    L.append(f"| {k} | {names[k]} | {fd(d)} | {x['design_pass']} | {fd(v)}, {v.get('ex3c10d')} | {', '.join(fails) or 'none'} | "
             f"{live.get('n', '')} tr {live.get('mean', '')} |")
L.append("\n## G. Descriptive: LDS and DNS by the chosen label (trades, mean R 1x, 2x)\n")
L.append(f"LDS {se['lds']}; DNS {se['dns']}.\n")
L.append(f"Live shared-bear week (signals 2026-12-04..11) swing plans: {se['live_swing']}; whole {bk['label_used']} episode from 2026-11-13: {se['fast_episode_swing']}.\n")
(bc.OUT / "tables.md").write_text("\n".join(L) + "\n")
print(len(L), "lines")
