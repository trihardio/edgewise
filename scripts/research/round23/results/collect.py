"""Collects the labs' claims and the reviews from the workflow journals into all_final.json and ../survivors.json.

    .venv/bin/python scripts/research/round23/results/collect.py <journal.jsonl> [...]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
labs, verdicts, names = [], {}, {}
for path in sys.argv[1:]:
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row.get("type") == "started":
            names[row["agentId"]] = row.get("label", "").removeprefix("lab:")
        got = row.get("result")
        if isinstance(got, str):
            try:
                got = json.loads(got)
            except ValueError:
                continue
        if isinstance(got, dict) and "survivors" in got:
            labs.append({"lab": names.get(row["agentId"], "?"), **got})
        elif isinstance(got, dict) and "verdicts" in got:
            verdicts.update({v["name"]: v for v in got["verdicts"]})

out = []
for lab in labs:
    for s in lab["survivors"]:
        s["review"] = verdicts.pop(s["name"], None)
        r = s["review"] or {}
        out.append({"name": s["name"], "kind": s["kind"], "tier": s["tier"], "verdict": r.get("verdict", "WAITING"),
                    "cagr": r.get("rebuilt_cagr_pct"), "sharpe": r.get("rebuilt_sharpe"), "max_dd": r.get("rebuilt_max_dd_pct"),
                    "adds": r.get("rebuilt_adds") or s["adds"], "returns_csv": r.get("corrected_returns_csv") or s["returns_csv"], "code": s["code"]})
root = str(HERE.parents[3]) + "/"


def save(path: Path, data: object) -> None:
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False).replace(root, ""), encoding="utf-8")


save(HERE / "all_final.json", labs)
save(HERE.parent / "survivors.json", out)
print(f"{len(labs)} labs, {sum(x['trials'] for x in labs):,.0f} versions, {len(out)} claims, waiting: {[o['name'] for o in out if o['verdict'] == 'WAITING']}")
if verdicts:
    print("verdicts whose name matches no claim:", list(verdicts))

# The lists people read, straight from the labs' answers.
for key, title in (("dead", "ideas dropped by the labs, with the number that ended each"), ("faults", "faults found by the labs"), ("next", "leads the labs left")):
    count = sum(len(x.get(key) or []) for x in labs)
    text = f"# Round 23: {count} {title}\n\nTaken from the labs' answers (`all_final.json`), unedited.\n"
    for x in labs:
        text += f"\n## {x['lab']}\n" + "".join(f"- {str(i).strip()}\n" for i in x.get(key) or [])
    (HERE / f"{ {'dead': 'dropped'}.get(key, key)}.md").write_text(text.replace(root, ""), encoding="utf-8")
    print(key, count)
