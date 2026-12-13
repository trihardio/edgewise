"""Regime / state tables of one parent run, and the design-chosen gates (written to out/gates-<FAM>.json)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import an, h, core

def main(fam, tag, intraday):
    d = an.load(fam, tag)
    t, ctr = an.r_cols(d, intraday)
    g = {"reg": an.choose(t, "lab"), "fast": an.choose(t, "fast"), "n": len(t)}
    if intraday:
        g["tod"] = an.choose(t, "hour", transform=lambda s: (np.asarray(s) // 6).astype(int))
    # vol gate: share of signals removed (trades with ATR% below 3x cost)
    t1 = t[~t["x2"]]
    rt = t1["symbol"].map(lambda s: h.RT_COST[h.tier(s)])
    removed = float((t1["sig_atrp"].fillna(-1) < 3 * rt).mean())
    g["vol_removed_share"] = round(removed, 4)
    out = [f"## {fam} parent {tag}", f"design/validation: {an.fmt(an.cell(t[t.split=='design']))} || {an.fmt(an.cell(t[t.split=='validation']))}",
           f"vol gate (ATR% >= 3 x round trip) removes {removed:.1%} of trades"]
    out += an.state_table(t, "lab")
    out += an.state_table(t, "fast", names={0.0: "off", 1.0: "ON"})
    if intraday:
        out += an.state_table(t, "hour", transform=lambda s: (np.asarray(s) // 6).astype(int), names={0: "00-06", 1: "06-12", 2: "12-18", 3: "18-24"})
    out.append(f"chosen on design: {json.dumps({k: v for k, v in g.items() if k in ('reg','fast','tod')})}")
    (h.OUT / f"gates-{fam}.json").write_text(json.dumps(g))
    (h.OUT / f"cells-{fam}-{tag}.md").write_text("\n".join(out))
    print("\n".join(out)[:3500])

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] == "1")
