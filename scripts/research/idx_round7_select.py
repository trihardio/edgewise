"""IDX round 7: apply the pre-declared design-set keep rules to idx_round7_specs/design.json (protocol: vault note
2026-12-05 IDX strategies round 7, trade anatomy). Prints every variant with the rule numbers it fails."""
from __future__ import annotations

import json
from pathlib import Path

S = json.loads((Path(__file__).resolve().parent / "idx_round7_specs" / "design.json").read_text())


def fails(v: dict, p: dict, tag: str) -> list[str]:
    out = []
    robust = p["p05"] > 0 and p["no_top"] > 0
    if tag[0] == "D":  # a new line beside the parent
        if v["trades"] < 100: out.append("trades<100")
        if v["win"] < p["win"] + 10: out.append("win<P+10")
        if (v["demo"] or 0) <= 0: out.append("demo<=0")
    else:              # a replacement
        if (v["demo"] or -1e9) < p["demo"]: out.append("1 demo")
        if v["per_year"] < 0.6 * p["per_year"] or v["trades"] < 100: out.append("3 trades")
    if abs(v["demo_dd"] or 99) > 1.25 * abs(p["demo_dd"]): out.append("2 drawdown")
    if v["exp_r"] < 0.15 or v["pf"] < 1.3: out.append("4 gates")
    if robust and not (v["p05"] > 0 and v["no_top"] > 0): out.append("5 few stocks")
    return out


if __name__ == "__main__":
    for stem in dict.fromkeys(k.split("|")[0] for k in S):
        p = S[f"{stem}|P"]
        print(f"\n{stem}: P n {p['trades']} win {p['win']}% exp {p['exp_r']:+.3f} demo {p['demo']:.0f}% dd {p['demo_dd']}% {p['per_year']}/yr p05 {p['p05']:+.2f} noTop {p['no_top']:+.2f}")
        for k, v in S.items():
            s, tag = k.split("|")
            if s != stem or tag in ("P", "V0") or not v.get("trades"):
                continue
            f = fails(v, p, tag)
            print(f"  {tag:4} n {v['trades']:4} win {v['win']:4}% exp {v['exp_r']:+.3f} pf {v['pf']} demo {v['demo']:7.0f}% dd {v['demo_dd']:6}% {v['per_year']:5}/yr  {'KEPT' if not f else 'no: ' + ', '.join(f)}")
