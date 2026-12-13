"""Validation-window demo (100,000 at the start of the validation window), parent beside the changed version."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import an, h

PAIRS = [("CR", "p0", "P0", "C0 parent", False), ("CR", "c1", "C1", "C1 bear+mixed", False), ("CR", "c2", "C2", "C2 mixed", False),
         ("DON1", "p0", "P0", "D0", False), ("DON3", "p0", "P0", "E0", False), ("SQZ", "p0", "P0", "Q0", False),
         ("ICT", "p0", "P0", "I0 parent", True), ("ICT", "i3", "I3", "I3 vol 3x", True), ("ICT", "i6", "I6", "I6 vol 20x", True)]
out = {}
lines = ["| version | window | paper rule 1% 1x / 2x | paper rule 0.25% 1x / 2x | risk.yaml limits 1% 1x / 2x | limits 0.25% 1x / 2x | trades taken (limits 1%) |", "|---|---|---|---|---|---|---|"]
for fam, tag, ver, label, intr in PAIRS:
    t, _ = an.r_cols(an.load(fam, tag, ver), intr)
    for sp in ("validation",):
        s = t[t["split"] == sp]
        r = an.demo_row(s, seeds=3 if len(s) > 50000 else 9)
        out[f"{label}|{sp}"] = r
        f = lambda k: f"{r[k]['final_pct']:+.1f}% (DD {r[k]['max_dd_pct']:.1f})"  # noqa: E731
        lines.append(f"| {label} | {sp} | {f('P 1.0% 1x')} / {f('P 1.0% 2x')} | {f('P 0.25% 1x')} / {f('P 0.25% 2x')} | {f('L 1.0% 1x')} / {f('L 1.0% 2x')} | {f('L 0.25% 1x')} / {f('L 0.25% 2x')} | {r['L 1.0% 1x']['taken']} of {r['L 1.0% 1x']['taken'] + r['L 1.0% 1x']['skipped']} |")
(h.OUT / "demo_validation.md").write_text("\n".join(lines))
(h.OUT / "demo_validation.json").write_text(json.dumps(out))
print("\n".join(lines)[:3800])
