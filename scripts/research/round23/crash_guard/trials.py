"""Every version tried, one line each."""
import csv; from pathlib import Path
H = Path(__file__).resolve().parent; o = []
rd = lambda f: list(csv.DictReader(open(H / f, encoding="utf-8")))
for f, step, name, res in (("s1_exchange_rate.csv", "worth of a smaller crash loss", ("fc", "s"), "added"), ("r1_rules.csv", "weight rule", ("rule",), "add"), ("r2_states.csv", "smaller in a pre-crash state", ("state", "g"), "add"), ("p1_switches.csv", "net and keep", ("fc", "net", "keep"), "added"), ("p2_rules.csv", "account rule", ("tag", "fc"), "add"), ("p3_work.csv", "idle half at work", ("tag", "fc"), "add"), ("p4_size.csv", "size", ("crash", "fc", "keep"), "add"), ("e3_off_exchange.csv", "top-ups", ("L", "k", "lag", "since"), "liquidated"), ("e5_keep.csv", "all shorts lost", ("L", "k"), "worst_minute")):
    o += [(step, " ".join(str(r[n]) for n in name), res, r[res]) for r in rd(f)]
for r in rd("r3_joint.csv"): o += [("one trading hour", f"band {r['band']} cost {r['cost']} {k}", "yr", r[f"{k}_yr"]) for k in ("now", "both4", "joint")]
for f, step in (("e4_lost_shorts.csv", "after losing the shorts"), ("e4_stops.csv", "stops")): rs = rd(f); o += [(step, k, "mean end-of-day loss, 1x", round(sum(float(r[k] or 0) for r in rs) / len(rs), 2)) for k in rs[0] if k != "d"]
o += [("bitcoin puts", "10% under", "a year, % of crypto money", -5.1), ("bitcoin puts", "15% under", "a year, % of crypto money", -1.1)]
with open(H / "trials.csv", "w", newline="", encoding="utf-8") as f: w = csv.writer(f); w.writerow(("step", "version", "measure", "value")); w.writerows(o)
print(len(o))
