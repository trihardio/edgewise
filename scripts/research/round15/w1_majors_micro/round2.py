"""Round 2 planning (PREREG.md, design only). `python round2.py steps` writes out/versions_round2a.json from the
round 1 design results; `python round2.py combos` writes out/versions_round2b.json from round 1 + round 2a."""
from __future__ import annotations

import json
import sys

import lib

STRICT = {"F1": 5, "F2": 2.5, "F3c": 2.5, "F3f": 2.5}


def load(name: str) -> list[dict]:
    p = lib.OUT / f"design_{name}.json"
    return json.loads(p.read_text()) if p.exists() else []


def candidates(r1: list[dict]) -> tuple[list[dict], bool]:
    ok = [r for r in r1 if r["s1"].get("n", 0) >= 30 and r["s1"].get("meanR", -1) > 0]
    if ok:
        return sorted(ok, key=lambda r: -r["s1"]["meanR"])[:4], True
    return sorted([r for r in r1 if r["s1"].get("n", 0) > 0], key=lambda r: -r["s1"]["meanR"])[:2], False


def steps() -> list[dict]:
    r1 = load("round1")
    cands, qualified = candidates(r1)
    out, i = [], 21
    for r in cands:
        c = r["v"]
        new = [("a_vol", {**c, "vol": True}), ("b_be3R", {**c, "be": True, "tR": 3.0})]
        if qualified:
            reg = r["cells"]["regime"]
            keep = sorted(k for k, x in reg.items() if x["n"] >= 10 and x["meanR"] > 0)
            if keep and len(keep) < len([k for k in reg if k != "na"]):
                new.append(("c_regime", {**c, "regimes": keep}))
            new.append(("d_strict", {**c, "z": STRICT[c["fam"]]}))
        for step, v in new:
            out.append({**v, "id": f"V{i:02d}", "parent": c["id"], "step": step})
            i += 1
    # DEVIATIONS.md 4: step (e) wide stop on the round 1 market versions whose 240-minute drift beat the baseline
    r1v = {r["v"]["id"]: r["v"] for r in r1}
    for pid in ("V04", "V10", "V13", "V17", "V19"):
        out.append({**r1v[pid], "S_atr": 1.5, "S_min": 0.006, "id": f"V{i:02d}", "parent": pid, "step": "e_wide"})
        i += 1
    return out


def combos() -> list[dict]:
    r1 = {r["v"]["id"]: r for r in load("round1")}
    r2 = load("round2a")
    cands, qualified = candidates(list(r1.values()))
    if not qualified:
        return []
    out, i = [], 21 + len(r2)
    for r in cands[:2]:
        p = r["s1"]
        good = [x for x in r2 if x["v"].get("parent") == r["v"]["id"]
                and x["s1"].get("meanR", -9) > p["meanR"] and x["s1"].get("boot5", -9) > p["boot5"]]
        good = sorted(good, key=lambda x: -x["s1"]["meanR"])
        sets = []
        if len(good) >= 2:
            sets.append(good)
        if len(good) >= 3:
            sets.append(good[:2])
        for s in sets:
            v = dict(r["v"])
            for g in s:
                gv = g["v"]
                for key in ("vol", "be", "tR", "regimes", "z", "S_atr", "S_min"):
                    if gv.get(key) != r["v"].get(key):
                        v[key] = gv[key]
            out.append({**v, "id": f"V{i:02d}", "parent": r["v"]["id"], "step": "+".join(g["v"]["step"] for g in s)})
            i += 1
    return out


if __name__ == "__main__":
    mode = sys.argv[1]
    vs = steps() if mode == "steps" else combos()
    name = "round2a" if mode == "steps" else "round2b"
    (lib.OUT / f"versions_{name}.json").write_text(json.dumps(vs, indent=1))
    for v in vs:
        print(v["id"], v["parent"], v["step"], v["fam"], v["side"], v["entry"])
