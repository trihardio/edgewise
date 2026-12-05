"""Stage 4 driver: validation checks (checks.full) on every training survivor, plus each idea's best training version
even when it failed the training bar (reported, never picked).

Best training version of an idea: the highest training t among versions with >= 30 training trades; if none has 30,
the highest t among versions with >= 10. Finalists: versions passing every check; at most 2, the highest validation t
first, the second from a different idea or event kind when one passes (fixed before validation ran).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checks as K  # noqa: E402
import lib  # noqa: E402
import search as S  # noqa: E402


def main() -> None:
    V = [json.loads(x) for x in open(lib.OUT / "versions.jsonl")]
    flow = [r for r in V if "-plain-" not in r["id"]]
    surv = [r for r in flow if r.get("pass_train")]
    ctx = S.Ctx()
    out = lib.OUT / "validation.jsonl"
    prev = {r["id"]: r for r in map(json.loads, open(out))} if out.exists() else {}   # resume: finished records kept
    done = {i: r for i, r in prev.items()}
    kept = []
    for r in ([] if prev else surv):   # 2x training bar again with the fixed cost stress (receipts no longer doubled): can only fall
        T2 = S.trades(ctx, r["v"], cm=2.0)
        r2 = float(T2.loc[T2["set"] == "train", "r"].mean())
        if r2 > 0:
            kept.append(r)
        else:
            lib.log({"id": r["id"], "train_r_2x_fixed": r2, "role": "dropped_2x_recheck"}, "versions_recheck.jsonl")
    if not prev:
        print("survivors", len(surv), "after the 2x recheck", len(kept))
        surv = kept
    for r in surv:
        if r["id"] in done:
            continue
        res = K.full(ctx, r["v"])
        done[r["id"]] = res
        lib.log({"id": r["id"], "v": r["v"], "role": "survivor", **res}, out.name)
    best = {}
    for idea in S.CELLS["ideas"]:
        rows = [r for r in flow if r["v"]["idea"] == idea and r["train"].get("t") == r["train"].get("t")
                and r["train"].get("t") is not None]
        for nmin in (30, 10):
            pool = [r for r in rows if r["train"]["n"] >= nmin]
            if pool:
                b = max(pool, key=lambda r: r["train"]["t"])
                best[idea] = b
                if b["id"] not in done:
                    res = K.full(ctx, b["v"])
                    done[b["id"]] = res
                    lib.log({"id": b["id"], "v": b["v"], "role": "best_train", "nmin": nmin, **res}, out.name)
                break
    passed = sorted((i for i, r in done.items() if r.get("pass")), key=lambda i: -done[i]["val"]["t"])
    fin = passed[:1]
    for i in passed[1:]:
        v0 = next(r["v"] for r in V if r["id"] == fin[0])
        v1 = next(r["v"] for r in V if r["id"] == i)
        if (v1["idea"], v1["kind"]) != (v0["idea"], v0["kind"]):
            fin.append(i)
            break
    if len(fin) == 1 and len(passed) > 1:
        fin.append(passed[1])
    summary = {"survivors": len(surv), "validated": len(done), "passed_all": passed, "finalists": fin,
               "best_train": {k: v["id"] for k, v in best.items()}}
    (lib.OUT / "val_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary)[:2000])
    for i, r in done.items():
        vv = r.get("val", {})
        print(i, "val n", vv.get("n"), "r", round(vv.get("r", float("nan")), 3), "t", round(vv.get("t") or 0, 2),
              "fails", [k for k, ok in (r.get("checks") or {}).items() if not ok])


if __name__ == "__main__":
    main()
