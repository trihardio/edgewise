"""The ONE final read: X2 v0..v5, entries 2024-07-01 to the panel end. Refuses to run twice or with changed code."""
import hashlib, json, os, re
from datetime import datetime, timezone
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
import numpy as np, pandas as pd
import lib, passrun, validate, core, x2, check

H = lib.HERE
MARK = H / "out" / "FINAL_READ"

def better(a, b):     # PHASE2 "a pass counts": a = v5 demo row + n, b = v0
    up = a["ret_yr"] >= b["ret_yr"] + 0.05 * abs(b["ret_yr"]) and a["dd"] <= b["dd"]
    down = a["dd"] <= b["dd"] - 5 and a["ret_yr"] >= b["ret_yr"]
    return bool((up or down) and a["n"] >= 0.8 * b["n"])

def full_bars(sym):
    r = check.U.loc[sym]
    return x2.daily(lib.bars(r["exchange"], sym, "1h", r.get("last_traded_bar"), r.get("first_traded_bar")))

def main():
    txt = (H / "FREEZE.md").read_text()
    block = re.search(r"```json\n(.*?)\n```", txt, re.S).group(1)
    assert hashlib.sha256(block.encode()).hexdigest() in txt
    fz = json.loads(block)
    for f, h in fz["sha256"].items():
        assert hashlib.sha256((H / f).read_bytes()).hexdigest() == h, f"changed since freeze: {f}"
    assert not MARK.exists(), "the final read already happened"
    MARK.write_text(datetime.now(timezone.utc).isoformat())
    out, done, trades = {}, {}, {}
    for ver, spec in fz["versions"].items():
        key = json.dumps({k: v for k, v in spec.items() if k != "name"}, sort_keys=True)
        if key not in done:
            r, t = validate.evaluate("x2", spec, "validation")
            t.to_parquet(H / f"out/final_{ver}.parquet")
            done[key] = (ver, r, t)
        first, r, t = done[key]
        out[ver], trades[ver] = {"same_as": first if first != ver else None, "spec": spec, **r}, t
        d = r["demo"]["0.25%_1x"]
        print(ver, r["n"], r["stats"], "2x", r["stats_2x"]["meanR"], "demo.25", d["ret_yr"], d["dd"], flush=True)
    for ver in ("v0", "v5"):       # controls over 10 seeds
        rows = []
        for seed in range(1, 11):
            c = passrun.run_spec("x2", fz["versions"][ver], "validation", controls=seed)
            rows.append(c.groupby("ctl")["R"].mean())
        x = pd.DataFrame(rows)
        m = out[ver]["stats"]["meanR"]
        out[ver]["controls_10seeds"] = {n: {"mean": round(float(x[n].mean()), 4), "max": round(float(x[n].max()), 4),
                                            "seeds_beaten": int((x[n] < m).sum())} for n in x}
    design, td = validate.evaluate("x2", fz["versions"]["v5"], "design")
    out["v5_design"] = design
    out["paper_route"] = validate.paper_route(design, out["v5"])
    out["grade_b"] = validate.grade_b(design, out["v5"])
    a = {**out["v5"]["demo"]["0.25%_1x"], "n": out["v5"]["n"]}
    b = {**out["v0"]["demo"]["0.25%_1x"], "n": out["v0"]["n"]}
    out["v5_better_than_v0"] = better(a, b)
    check.day_bars = full_bars
    out["causality_mismatches_of_20"] = {v: check.causality(trades[v], x2.P(**fz["versions"][v].get("p", {})))
                                         for v in ("v0", "v5")}
    (H / "out/final.json").write_text(json.dumps(out, indent=1, default=str))
    print("better", out["v5_better_than_v0"])

if __name__ == "__main__":
    main()
