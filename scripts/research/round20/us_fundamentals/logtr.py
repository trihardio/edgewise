"""Append every tested line of a result file (as printed by lab.pr) to trials.csv: script, name, cagr, sharpe, dd, alpha, t."""
import re, sys; from pathlib import Path
H = Path(__file__).parent; o = H / "trials.csv"
if not o.exists(): o.write_text("script,name,cagr,sharpe,dd,alpha,t\n")
for a in sys.argv[1:]:
    tag = Path(a).stem; old = [x for x in o.read_text().splitlines() if not x.startswith(tag + ",")]; new = []; last = ""
    for l in Path(a).read_text().splitlines():
        m = re.match(r"\s*(.*?)\s+(-?[\d.]+)% sh\s+(-?[\d.]+|nan).*?dd\s+(\d+)(?:.*?alpha\s+(-?[\d.]+) t\s+(-?[\d.]+|nan))?", l)
        if m:
            nm = m[1].replace(",", ";"); last = nm if not l.startswith("  ") else last; new.append(",".join([tag, nm if not l.startswith("  ") else f"{last} / {nm}", m[2], m[3], m[4], m[5] or "", m[6] or ""]))
    o.write_text("\n".join(old + new) + "\n"); print(tag, len(new))
print("trials", len(o.read_text().splitlines()) - 1)
