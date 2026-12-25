"""The lab's pass and drop rules (paper_gap_2/pass_drop.csv) as config/paper_rules.yaml, for lemma.forwardtest.paper_rules. Run it again whenever
the lab writes a new table: .venv/bin/python scripts/research/round23/wire_pass_drop.py"""

from __future__ import annotations

import csv
import re
from datetime import date
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MEASURE = re.compile(r"account result(?: minus (?P<beta>[\d.]+) x (?P<market>SPY|\^JKSE|\^TWII|BTC-USD))?(?P<bills> and bills on the rest| minus bills)?")
NEED = re.compile(r"needs (\d+) (?:closed )?(trades|weekends)")
HEAD = """# When a paper account has passed, and when it is dropped (round 23), written before the results. Read by src/lemma/forwardtest/paper_rules.py.
# Made by scripts/research/round23/wire_pass_drop.py from the lab's table: change the table, not this file.
# planned_pct: % a year to plan on, above the account's market. fall_pct: a fall from its top that ends it at once. checks: on that day a result at or
# under ends_pct ends it, one at or over keeps_pct keeps it, and in between it stays on paper. luck_passes_pct: how many of 100 accounts without an
# edge pass as well. years_alone: how long this account alone needs to prove its planned return (999: more than a lifetime).
"""


def entry(r: dict[str, str]) -> dict[str, object]:
    m = MEASURE.fullmatch(r["measure"])
    if not m:
        raise SystemExit(f"{r['account']}: cannot read the measure '{r['measure']}'")
    days = [date.fromisoformat(d) for d in re.findall(r"\d{4}-\d\d-\d\d", r["date_of_check"])]
    checks = [{"day": d.isoformat(), "ends_pct": float(r[f"ends_{d:%d%b%y}".lower()]), "keeps_pct": float(r[f"keeps_{d:%d%b%y}".lower()])} for d in days]
    if not checks or [c["day"] for c in checks] != sorted(c["day"] for c in checks) or any(c["ends_pct"] > c["keeps_pct"] for c in checks):
        raise SystemExit(f"{r['account']}: no check dates, or lines the wrong way round")
    out: dict[str, object] = {"ledger": r["ledger"], "planned_pct": float(r["planned_return_pct_a_year"]), "fall_pct": float(r["ends_at_once_fall_pct"])}
    if m["market"]:
        out |= {"market": m["market"], "beta": float(m["beta"])}
    out |= {"less_bills": bool(m["bills"]), "checks": checks, "needs": {k: int(n) for n, k in NEED.findall(r["note"])}}
    if "needs" in r["note"] and not out["needs"]:
        out["note"] = r["note"]  # a condition that cannot be counted, shown as the lab wrote it
    return out | {"luck_passes_pct": float(r["no_edge_passes_pct"]), "years_alone": float(r["years_alone_to_know"])}


def main() -> None:
    with (HERE / "paper_gap_2" / "pass_drop.csv").open(encoding="utf-8", newline="") as f:
        got = {r["account"]: entry(r) for r in csv.DictReader(f)}
    unknown = set(got) - set(yaml.safe_load((ROOT / "config" / "paper_books.yaml").read_text(encoding="utf-8")))
    if unknown:
        raise SystemExit(f"not in config/paper_books.yaml: {sorted(unknown)}")
    path = ROOT / "config" / "paper_rules.yaml"
    path.write_text(HEAD + yaml.safe_dump({"accounts": got}, sort_keys=False, allow_unicode=True, width=150), encoding="utf-8")
    print(path.name, len(got), "accounts,", sum(bool(e["needs"]) for e in got.values()), "need a count of trades or weekends")


if __name__ == "__main__":
    main()
