"""Apply the PREREG design selection rules to design/new.json and design/parents.json; write finalists.json."""
from __future__ import annotations

import json

import pandas as pd

import families as F
from data import OUT

D = OUT / "design"


def pf_ab(name: str) -> float:
    r = pd.concat([pd.read_csv(D / f"rows_{name}_{w}.csv") for w in ("A", "B")])
    f = r[r["filled"]]
    neg = -f.loc[f["R"] <= 0, "R"].sum()
    return float(f.loc[f["R"] > 0, "R"].sum() / neg) if neg > 0 else float("inf")


def demo(s: dict) -> float:
    return float((s.get("demo") or {}).get("return_pct", float("nan")))


def dd(s: dict) -> float:
    return float((s.get("demo") or {}).get("max_drawdown_pct", float("nan")))


if __name__ == "__main__":
    new = json.loads((D / "new.json").read_text())
    table, ok = [], []
    for name in F.VERSIONS:
        a, b = new.get(f"{name}_A", {}), new.get(f"{name}_B", {})
        checks = {}
        for w, s in (("A", a), ("B", b)):
            c = s.get("controls") or {}
            m = s.get("meanR_signal", float("nan"))
            checks[f"meanR>0_{w}"] = m > 0
            checks[f"demo>0_{w}"] = demo(s) > 0
            checks[f"beats_controls_{w}"] = bool(c) and m > c["same_stock_mean"] and m > c["same_time_mean"]
        pf = pf_ab(name) if a.get("fills") or b.get("fills") else float("nan")
        checks["pf_AB>=1.2"] = pf >= 1.2
        row = {"version": name, "fam": F.VERSIONS[name]["fam"], "pf_AB": round(pf, 3),
               "demo_A": demo(a), "demo_B": demo(b), "dd_A": dd(a), "dd_B": dd(b),
               "wr_A": a.get("win_rate"), "wr_B": b.get("win_rate"), "pass": all(checks.values()),
               "failed": [k for k, v in checks.items() if not v]}
        table.append(row)
        if row["pass"]:
            ok.append(row)
    best = {}
    for r in sorted(ok, key=lambda r: (-(r["demo_A"] + r["demo_B"]), -(r["dd_A"] + r["dd_B"]), -((r["wr_A"] or 0) + (r["wr_B"] or 0)))):
        best.setdefault(r["fam"], r)
    fin_new = [r["version"] for r in list(best.values())[:3]]

    par = json.loads((D / "parents.json").read_text())
    ch_rows, ch_ok = [], []
    for k in par:
        if "|" not in k:
            continue
        name, var, w = k.split("|")
        if var == "P" or w != "A":
            continue
        row = {"change": f"{name}|{var}"}
        good = True
        for ww in ("A", "B"):
            p, c = par.get(f"{name}|P|{ww}", {}), par.get(f"{name}|{var}|{ww}", {})
            pr, cr = demo(p), demo(c)
            pt, ct = p.get("trades_yr", 0) or 0, c.get("trades_yr", 0) or 0
            row.update({f"parent_demo_{ww}": pr, f"child_demo_{ww}": cr, f"parent_tpy_{ww}": pt, f"child_tpy_{ww}": ct})
            good &= (cr > pr) and (ct >= 2 / 3 * pt) and pt > 0
        row["pass"] = bool(good)
        row["gain"] = (row["child_demo_A"] - row["parent_demo_A"]) + (row["child_demo_B"] - row["parent_demo_B"])
        ch_rows.append(row)
        if good:
            ch_ok.append(row)
    fin_ch = [r["change"] for r in sorted(ch_ok, key=lambda r: -r["gain"])[:3]]
    out = {"new": fin_new, "changes": fin_ch, "new_table": table, "change_table": ch_rows,
           "rule": "PREREG.md design selection", "written_before_holdout": True}
    (OUT / "finalists.json").write_text(json.dumps(out, indent=1, default=str))
    print("new finalists", fin_new, "changes", fin_ch)
    for r in table:
        print(r["version"], r["pass"], r["pf_AB"], r["demo_A"], r["demo_B"], r["failed"])
    for r in ch_rows:
        print(r["change"], r["pass"], round(r["gain"], 2), r["parent_demo_A"], r["child_demo_A"], r["parent_demo_B"], r["child_demo_B"],
              r["parent_tpy_A"], r["child_tpy_A"], r["parent_tpy_B"], r["child_tpy_B"])
