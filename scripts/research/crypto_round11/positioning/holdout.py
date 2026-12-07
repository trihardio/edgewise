"""Crypto round 11, positioning: the one holdout look (2024-07-01 to 2026-10-31) per frozen version.

  holdout.py freeze <id> "<reason>"   writes frozen-<id>.json (rule, pass rule, reason) and appends looks.json
  holdout.py look <id>                refuses without a frozen file or after an earlier look; writes holdout-<id>.json
Pass rule (protocol default): the design gate numbers on the holdout window, plus t >= 2.5.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import run_design as rd  # noqa: E402
import sanity  # noqa: E402

LOOKS = lib.OUT / "looks.json"
H_START = "2024-07-01"


def freeze(vid: str, reason: str) -> None:
    f = lib.OUT / f"frozen-{vid}.json"
    assert not f.exists(), "already frozen"
    spec = dict(rd.BASKETS[vid]) if vid in rd.BASKETS else "H3b-flush-event (predeclared.md)"
    design = json.loads((lib.OUT / "design_results.json").read_text())
    drow = design["versions"].get(vid) or design.get(vid)
    rule = {"id": vid, "spec": spec, "design_start_used": drow["spec"]["start"] if isinstance(drow.get("spec"), dict) else None,
            "holdout_window": [H_START, "2026-10-31"],
            "pass_rule": {"sharpe_1x_ge_1": True, "sharpe_2x_ge_0.5": True, "dd_ge_-25": True, "without_top10_ge_0.5": True,
                          "pos_years_ge_60pct (years with >= 13 weeks / 91 days)": True, "t_1x_ge_2.5": True},
            "reason": reason, "design_pass": drow.get("pass"),
            "predeclared_sha256": hashlib.sha256((lib.OUT / "predeclared.md").read_bytes()).hexdigest(),
            "code_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                            for p in sorted(Path(__file__).resolve().parent.glob("*.py"))},
            "frozen_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    f.write_text(json.dumps(rule, indent=1))
    L = json.loads(LOOKS.read_text())
    L["looks"].append({"id": vid, "frozen_file": f.name, "frozen_at": rule["frozen_at"], "reason": reason, "looked": False})
    LOOKS.write_text(json.dumps(L, indent=1))
    print("frozen", f)


def look(vid: str) -> None:
    f = lib.OUT / f"frozen-{vid}.json"
    assert f.exists(), "freeze first"
    L = json.loads(LOOKS.read_text())
    ent = [x for x in L["looks"] if x["id"] == vid]
    assert ent and not any(x["looked"] for x in ent), "one look only"
    fr = json.loads(f.read_text())
    D = lib.data(lib.FULL_END)
    A = lib.binance_features(D, lib.FULL_END) | lib.bybit_features(D, lib.FULL_END)
    S = rd.Sig(D, A)
    v = dict(rd.BASKETS[vid])
    v["start"] = H_START
    r = rd.evaluate(D, S, vid, v, end=lib.FULL_END)
    r.pop("_W"), r.pop("_reb")
    r["gate"]["t_1x_ge_2.5"] = r["t_1x"] >= 2.5
    r["pass"] = all(r["gate"].values())
    r["frozen_file"] = f.name
    r["looked_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    (lib.OUT / f"holdout-{vid}.json").write_text(json.dumps(r, indent=1, default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x)))
    for x in L["looks"]:
        if x["id"] == vid:
            x["looked"] = True
            x["looked_at"] = r["looked_at"]
            x["result_file"] = f"holdout-{vid}.json"
    LOOKS.write_text(json.dumps(L, indent=1))
    sanity.run(lib.CUT, lib.FULL_END, "holdout")
    print(vid, "S1", round(r["sharpe_1x"], 3), "S2", round(r["sharpe_2x"], 3), "t", round(r["t_1x"], 2), "dd", round(r["max_dd_pct"], 1),
          "ex10", round(r["sharpe_without_top10_coins"], 2), "years", {y: v["ret_pct"] for y, v in r["years"].items()},
          "pass", r["pass"], "gate", r["gate"])


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        freeze(sys.argv[2], sys.argv[3])
    else:
        look(sys.argv[2])
