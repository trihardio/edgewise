"""Round 14 W1: the per-version tables of the new families (bear cells with controls and the pass rule; bull and mixed
descriptive) from out/fam_results.json, out/rsl_trades.parquet and out/rsl_controls.json. Writes out/families.md and
out/rsl_results.json."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
from families import judge, per_episode  # noqa: E402


def rsl_results() -> dict:
    t = pd.read_parquet(C.OUT / "rsl_trades.parquet")
    ctrl = json.loads((C.OUT / "rsl_controls.json").read_text())
    n_drop = {"entry_up_locked": int(t["entry_up_locked"].sum()), "end_of_data": int((t["reason"] == "end_of_data").sum())}
    t = t[~t["entry_up_locked"] & (t["reason"] != "end_of_data")].copy()
    t["day_key"] = t["sig_day"]
    out = {"dropped": n_drop}
    for stem, g in t.groupby("strategy"):
        g1, g2 = g[g["k"] == 1.0], g[g["k"] == 2.0]
        cell = {}
        for per in ("design", "validation"):
            m1 = (g1["sig_day"] < C.SPLIT) if per == "design" else (g1["sig_day"] >= C.SPLIT)
            m2 = (g2["sig_day"] < C.SPLIT) if per == "design" else (g2["sig_day"] >= C.SPLIT)
            cell[per] = C.summary(g1[m1], None, g2[m2]["r"])
        cell["episodes"] = per_episode(g1)
        cell["ctrl"] = {p: {"a": ctrl[stem]["a"][p], "b": ctrl[stem]["b"][p]} for p in ("design", "validation")}
        cell["verdict"] = judge({"design": cell["design"], "validation": cell["validation"], "ctrl": cell["ctrl"],
                                 "episodes": cell["episodes"]})
        out[stem] = cell
    return out


def f(c: dict, key: str, fmt: str = "{:+.3f}") -> str:
    v = c.get(key)
    return "-" if v is None or (isinstance(v, float) and not np.isfinite(v)) else fmt.format(v)


def row(name: str, per: str, c: dict, ctrl: dict | None) -> str:
    if not c.get("trades"):
        return f"| {name} | {per} | 0 | | | | | | | | | |"
    a = b = "-"
    if ctrl:
        a, b = f(ctrl, "a"), f(ctrl, "b")
    return (f"| {name} | {per} | {c['trades']} / {c['days']} | {f(c, 'mean_r')} | {f(c, 'mean_r_2x')} | "
            f"{c['win_pct']:.0f}% ({f(c, 'be_win_pct', '{:.0f}')}%) | {f(c, 'pf', '{:.2f}')} | {f(c, 'boot_p5')} | "
            f"{f(c, 'wo_best5')} | {f(c, 'mean_net_pct', '{:+.2f}')}% | {a} / {b} |")


def main() -> None:
    fam = json.loads((C.OUT / "fam_results.json").read_text())
    rsl = rsl_results()
    (C.OUT / "rsl_results.json").write_text(json.dumps(rsl, indent=1, default=str))
    H = ("| version | period | trades / days | mean R | 2x | win (BE) | PF | p5 | w/o best 5% | net % | ctrl a / b |\n"
         "|---|---|---|---|---|---|---|---|---|---|---|")
    L = ["# New bear-regime families (round 14 W1, task 3)", "",
         "Bear cells: signal session labelled bear; design < 2018 <= validation. ctrl a = random bear days (baskets) or "
         "random bear bars of the same stock (RSL); ctrl b = same days, random other eligible stocks; for DIV, a = the "
         "10 most liquid on the same days. BE = break-even win rate.", "", "## Bear", "", H]
    verdicts = []
    for name, r in fam.items():
        b = r["bear"]
        for per in ("design", "validation"):
            L.append(row(name, per, b[per], r.get("ctrl", {}).get(per)))
        verdicts.append((name, r.get("verdict", {})))
    for name in ("rsl-m10-e1", "rsl-m10-e2", "rsl-m30-e1", "rsl-m30-e2"):
        r = rsl[name]
        for per in ("design", "validation"):
            L.append(row(name.upper(), per, r[per], r["ctrl"][per]))
        verdicts.append((name.upper(), r["verdict"]))
    L += ["", "## Pass rule (PREREG)", "", "| version | pass | fails |", "|---|---|---|"]
    L += [f"| {n} | {'PASS' if v.get('pass') else 'fail'} | {', '.join(v.get('fails', []))} |" for n, v in verdicts]
    L += ["", "## Bear by episode (trades, mean R 1x)", ""]
    for name, r in fam.items():
        L.append(f"- {name}: " + "; ".join(f"{e}: {v['trades']}, {v['mean_r']:+.3f}" for e, v in
                                          r["bear"].get("episodes", {}).items()))
    for name in ("rsl-m10-e1", "rsl-m10-e2", "rsl-m30-e1", "rsl-m30-e2"):
        L.append(f"- {name.upper()}: " + "; ".join(f"{e}: {v['trades']}, {v['mean_r']:+.3f}" for e, v in
                                                  rsl[name]["episodes"].items()))
    L += ["", "## Same triggers in bull and mixed regimes (descriptive, no controls)", "", H]
    for name, r in fam.items():
        for rg in ("bull", "mixed"):
            for per in ("design", "validation"):
                L.append(row(f"{name} {rg}", per, r[rg][per], None))
    (C.OUT / "families.md").write_text("\n".join(L))
    for n, v in verdicts:
        print(n, "PASS" if v.get("pass") else "fail", ", ".join(v.get("fails", [])))


if __name__ == "__main__":
    main()
