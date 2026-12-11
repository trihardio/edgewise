"""Round 13 W4: design and validation tables for every M1-M4 cell, and the finalist choice under PREREG.md.

  .venv/bin/python -I scripts/research/crypto_round13/run.py
Holdout guard: plan rows entering on or after the holdout start are dropped before any trade is walked.
Writes data/results/research/crypto_round13/dv_cells.json, dv_cells.md, dv_finalists.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import families as F  # noqa: E402
from lib import OUT, SYMS, Bars, by_year, months_in, run_trades, stats, to_min, win  # noqa: E402

HOLD0 = to_min(win("holdout")[0])


def plan(fam: str, cell: dict, b: Bars, ctx: dict) -> pd.DataFrame:
    if fam == "M1":
        rows = F.m1_rows(b, ctx["ev_m"], cell, ctx["ev_kind"])
    elif fam == "M2":
        rows = F.m2_rows(b, ctx["weekends"], cell)
    elif fam == "M3":
        rows = F.m3_rows(b, ctx["days"], cell)
    else:
        rows = F.m4_rows(b, ctx["stamps"], cell)
    return pd.DataFrame(rows)


def trades_for(fam: str, cell: dict, bars: dict, ctx: dict, lo: int, hi: int) -> pd.DataFrame:
    out = []
    for s in SYMS:
        p = plan(fam, cell, bars[s], ctx)
        if p.empty:
            continue
        p = p[(p["m_entry"] >= lo) & (p["m_entry"] < hi)]
        assert (p["m_entry"] < HOLD0).all() or lo >= HOLD0, "holdout leak"
        if p.empty:
            continue
        t1 = run_trades(bars[s], p, 1.0)
        t2 = run_trades(bars[s], p, 2.0)
        if t1.empty:
            continue
        t1 = t1.merge(t2[["entry_time", "R"]].rename(columns={"R": "R2"}), on="entry_time", how="left")
        out.append(t1)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


def context(fams: list[str]) -> dict:
    ctx = {"weekends": F.weekends(), "days": F.nyse_days(), "stamps": F.stamps()}
    if "M1" in fams:
        ev = F.events()
        ctx.update(ev_m=ev["m"].tolist(), ev_kind=ev["kind"].tolist())
    return ctx


def cell_name(fam: str, c: dict) -> str:
    return fam + ":" + ",".join(f"{k}={v}" for k, v in c.items() if k not in ("sig", "trade"))


def main(fams: list[str]) -> None:
    bars = {s: Bars(s) for s in SYMS}
    ctx = context(fams)
    cells = {k: v for k, v in {"M1": F.M1_CELLS, "M2": F.M2_CELLS, "M3": F.M3_CELLS, "M4": F.M4_CELLS}.items() if k in fams}
    res: dict = json.loads((OUT / "dv_cells.json").read_text()) if (OUT / "dv_cells.json").exists() else {}
    for fam, cl in cells.items():
        for c in cl:
            name = cell_name(fam, c)
            res[name] = {"cell": c}
            for w in ("design", "validation"):
                a, z = win(w)
                t = trades_for(fam, c, bars, ctx, to_min(a), to_min(z))
                st = stats(t, months_in(w)) if not t.empty else {"n": 0}
                if not t.empty:
                    st["by_year"] = by_year(t)
                    t.to_parquet(OUT / "trades" / f"{w}-{name.replace(':', '_').replace(',', '_')}.parquet")
                res[name][w] = st
            d, v = res[name]["design"], res[name]["validation"]
            print(name, "design n", d.get("n"), "R", round(d.get("meanR", np.nan), 3), "| val n", v.get("n"),
                  "R", round(v.get("meanR", np.nan), 3), "R2", round(v.get("meanR2", np.nan), 3), "t",
                  round(v.get("t", np.nan), 2), flush=True)
    (OUT / "dv_cells.json").write_text(json.dumps(res, indent=1, default=str))

    # finalist choice, PREREG "Selection"
    fin = json.loads((OUT / "dv_finalists.json").read_text()) if (OUT / "dv_finalists.json").exists() else {}
    for fam in cells:
        ok = []
        for name, r in res.items():
            if not name.startswith(fam + ":"):
                continue
            d, v = r["design"], r["validation"]
            if v.get("n", 0) == 0:
                continue
            cond = v["meanR"] > 0 and v.get("meanR2", -1) > 0 and v["t"] >= 1.5
            if fam == "M3":
                cond = cond and v["meanR"] > d.get("meanR", -np.inf)
            else:
                cond = cond and d.get("n", 0) > 0 and d["meanR"] > 0
            if cond:
                ok.append((v["t"], name))
        fin[fam] = max(ok)[1] if ok else None
    (OUT / "dv_finalists.json").write_text(json.dumps(fin, indent=1))
    print("finalists", fin, flush=True)

    lines = ["| cell | design n | design R | design t | val n | val R | val R 2x | val t | val win / BE |", "|" + "---|" * 9]
    for name, r in res.items():
        d, v = r["design"], r["validation"]
        f = lambda x, k, p=3: "" if x.get("n", 0) == 0 else f"{x.get(k, np.nan):.{p}f}"  # noqa: E731
        lines.append(f"| {name} | {d.get('n', 0)} | {f(d, 'meanR')} | {f(d, 't', 2)} | {v.get('n', 0)} | {f(v, 'meanR')} | "
                     f"{f(v, 'meanR2')} | {f(v, 't', 2)} | {f(v, 'win', 2)} / {f(v, 'be_win', 2)} |")
    (OUT / "dv_cells.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    (OUT / "trades").mkdir(parents=True, exist_ok=True)
    main(sys.argv[1].split(",") if len(sys.argv) > 1 else ["M1", "M2", "M3", "M4"])
