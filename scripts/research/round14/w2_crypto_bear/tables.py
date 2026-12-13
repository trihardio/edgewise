"""Family tables for report.md from out/fam_results.json (one row per version, design and validation)."""
from __future__ import annotations

import json

import common as C

r = json.loads((C.OUT / "fam_results.json").read_text())
L = []
for fam_ in ("F1", "F2", "F3", "F4"):
    L += [f"\n#### {fam_}\n", "| version | planned R:R | design: trades (days), win/BE %, mean R [2x], PF, b5 | design ctrl a / b pct "
          "| validation: trades (days), win/BE %, mean R [2x], PF, b5 | val ex best 3 coins + 10 days | val ctrl a pct | "
          "val episodes (trades, mean R) | trades/yr (val) | fails |", "|---|---|---|---|---|---|---|---|---|---|"]
    for k, v in r.items():
        if not k.startswith(fam_):
            continue
        d, x = v["design"], v.get("validation", {})
        side, dk, kk, H, xk = v["cfg"]
        rr = f"{kk}R, {H}d" if kk else f"exit rule {xk}, {H}d"
        fails = []
        if d.get("n"):
            if not (d["n"] >= 30 or d["days"] >= 20):
                fails.append("d:count")
            for ok, lab in ((d["mean"] > 0, "d:mean"), (d["b5"] > 0, "d:b5"), (d["pf"] >= 1.2, "d:PF"),
                            (d["mean2"] > 0, "d:2x"), (d["ctrl"]["a_beat"], "d:ctrl a"), (d["ctrl"]["b_beat"], "d:ctrl b")):
                if not ok:
                    fails.append(lab)
        for it, ok in (v.get("val_items") or {}).items():
            if not ok:
                fails.append("v:" + it)
        eps = "; ".join(f"{e} {n}/{m:+.2f}" for e, (n, m) in (x.get("eps") or {}).items())
        L.append(f"| {k} | {rr} | {C.fmt(d)} | {d['ctrl']['a_pct']} / {d['ctrl']['b_pct']} | {C.fmt(x)} | "
                 f"{x.get('ex3c10d')} | {(x.get('ctrl') or {}).get('a_pct')} | {eps} | {x.get('per_year')} | "
                 f"{', '.join(fails) or 'none'} |")
(C.OUT / "fam_tables.md").write_text("\n".join(L) + "\n")
print(sum(1 for v in r.values() if v["design_pass"]), "design passes of", len(r))
