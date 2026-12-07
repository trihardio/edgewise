"""Descriptive table asked for in the brief, whatever the outcome: win rate, break-even win rate and R a fill of every A
cell (protect exit) by calendar year, design years AND 2024-07 to 2026-11.

Runs only after verdicts.json is written (the design verdicts are frozen first, with a UTC timestamp); nothing here can
change a verdict. The 2024-07+ part is a partial re-read of a window D-157 already read in aggregate by side and year.
"""
import json

import lib  # noqa: F401
import numpy as np
import pandas as pd
from cells import KINDS, SIDES, load, masks
from lib import OUT

assert (OUT / "verdicts.json").exists()
COLS = [("2020", 2020), ("2021", 2021), ("2022", 2022), ("2023", 2023), ("2024H1", "24a"), ("2024H2", "24b"),
        ("2025", 2025), ("2026", 2026)]


def cell(f: pd.DataFrame) -> str:
    if len(f) < 20:
        return f"n{len(f)}"
    r = f["prot_r1"].to_numpy(float)
    w, lo = r[r > 0], r[r <= 0]
    be = 100 * abs(lo.mean()) / (w.mean() + abs(lo.mean())) if len(w) and len(lo) else float("nan")
    return f"{len(r)}: {100 * len(w) / len(r):.0f}/{be:.0f}% {r.mean():+.2f}"


out = ["# A cells by year (protect exit). Each entry: fills: win% / break-even win% R a fill (1x costs). n<20 = too few.",
       "Design = 2020 to 2024H1 (plans before 2024-07-01). 2024H2 to 2026 = re-read after the verdicts were frozen.", ""]
res = {}
for kind in KINDS:
    d = pd.concat([load(kind, "design"), load(kind, "holdout")], ignore_index=True)
    d["yk"] = np.where(d["year"] == 2024, np.where(d["t_dec"] < lib.CUT, "24a", "24b"), d["year"].astype(str))
    for side in SIDES:
        ds = d[d["side"] == side]
        out += [f"## {kind} {side}", "| cell | " + " | ".join(c for c, _ in COLS) + " | design all | 2024-07 on all |",
                "|" + "---|" * (len(COLS) + 3)]
        for name, m in masks(ds, side).items():
            f = ds[m & ds["filled"]]
            row = [cell(f[f["yk"] == str(k)]) for _, k in COLS]
            dz, hz = f[f["t_dec"] < lib.CUT], f[f["t_dec"] >= lib.CUT]
            out.append(f"| {name} | " + " | ".join(row) + f" | {cell(dz)} | {cell(hz)} |")
            res[f"{kind}|{side}|{name}"] = {"design_r": float(dz["prot_r1"].mean()) if len(dz) else None, "design_n": len(dz),
                                             "hold_r": float(hz["prot_r1"].mean()) if len(hz) else None, "hold_n": len(hz)}
        out.append("")
(OUT / "a_cells_by_year.md").write_text("\n".join(out))
(OUT / "a_cells_by_year.json").write_text(json.dumps(res, indent=1))
print("written", len(res), "cells")
