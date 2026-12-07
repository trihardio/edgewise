"""Design table of round 10 / limit_plans: every A cell (protect exit = the bot's live exit, B5), then the B exits on the
plain plans and on the best A cell. Reads only walk_<kind>_design (plans made before 2024-07-01, asserted).

Pre-declared (written before any design number was printed):
- A1 btc: long only on btc_up, short only on btc_dn (regime.py); A1 brd: long when breadth > 0.60, short when < 0.40.
- A2 ob = order block, sr = support (long) / resistance (short), fvg = fair value gap. A3 c6 = all six chart checks.
- Cells per kind and side: plain, btc, brd, ob, sr, fvg, c6, {btc,brd} x {ob,sr,fvg}, {btc,brd} x c6,
  {btc,brd} x {ob,sr,fvg} x c6 = 21; x 2 sides x 2 kinds = 84 A versions.
- Best A cell = the highest mean R a fill at 1x among non-plain A cells with >= 300 fills on >= 150 days.
- Exits B1-B4 (no protect) and B5 (protect) on each plain kind x side and on the best A cell.
- Gate: fills >= 300, days >= 150, mean R a fill >= 0.10 at 1x and > 0 at 2x, day-clustered t >= 3.0, positive mean R
  a fill in >= 4 of 2020, 2021, 2022, 2023, 2024 (to June), and real R a plan > the D-157 random-limit control's R a
  plan on the same plans (control exists for protect only; an exit version passing everything else gets its own run).
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from math import ceil, sqrt

import lib  # noqa: F401
import numpy as np
import pandas as pd
from lib import CUT, D157, EXITS, OUT

SIDES, KINDS = ("long", "short"), ("intraday", "swing")
YEARS = (2020, 2021, 2022, 2023, 2024)
SPAN = {"design": (CUT - pd.Timestamp("2020-01-01", tz="UTC").timestamp()) / (365.25 * 86400)}


def load(kind: str, part: str) -> pd.DataFrame:
    files = sorted((OUT / f"walk_{kind}_{part}").glob("*.parquet"))
    d = pd.concat([x for f in files if len(x := pd.read_parquet(f))], ignore_index=True)
    if part == "design":
        assert (d["t_dec"] < CUT).all() and len(files) == 571, len(files)
    reg = pd.read_parquet(OUT / "regime_daily.parquet")[["close_ts", "btc_up", "btc_dn", "breadth"]]
    d = d.sort_values("t_dec")
    d = pd.merge_asof(d, reg.sort_values("close_ts"), left_on="t_dec", right_on="close_ts", direction="backward")
    assert (d["close_ts"] <= d["t_dec"]).all()
    k = 24 if kind == "intraday" else 1
    c = pd.read_parquet(D157 / f"ctrl2_{kind}_k{k}_plans.parquet")[["coin", "side", "t_open", "c2_prot_r", "c2_prot_fill"]]
    c["t_open"] = c["t_open"].astype("int64")
    d = d.merge(c, on=["coin", "side", "t_open"], how="left")
    d["day"] = (d["fill_ts"] // 86400)
    return d


def masks(d: pd.DataFrame, side: str) -> dict[str, pd.Series]:
    up = side == "long"
    a1 = {"btc": d["btc_up"] if up else d["btc_dn"],
          "brd": (d["breadth"] > 0.6) if up else (d["breadth"] < 0.4)}
    a2 = {"ob": d["level"] == "order block", "sr": d["level"] == ("support" if up else "resistance"),
          "fvg": d["level"] == "fair value gap"}
    c6 = d["met"] == 6
    m = {"plain": pd.Series(True, index=d.index), **a1, **a2, "c6": c6}
    for x, mx in a1.items():
        for y, my in a2.items():
            m[f"{x}&{y}"] = mx & my
        m[f"{x}&c6"] = mx & c6
        for y, my in a2.items():
            m[f"{x}&{y}&c6"] = mx & my & c6
    assert len(m) == 21
    return {k: v.fillna(False).astype(bool) for k, v in m.items()}


def stats(p: pd.DataFrame, e: str, plain: pd.DataFrame | None = None) -> dict:
    """p: plans of one cell (one kind and side). e: exit version."""
    f = p[p["filled"]]
    out = {"plans": len(p), "fills": len(f)}
    if len(f) < 2:
        return out
    r1, r2 = f[f"{e}_r1"].to_numpy(float), f[f"{e}_r2"].to_numpy(float)
    win, loss = r1[r1 > 0], r1[r1 <= 0]
    aw, al = (win.mean() if len(win) else 0.0), (loss.mean() if len(loss) else 0.0)
    g = pd.Series(r1).groupby(f["day"].to_numpy()).mean()
    t = g.mean() / (g.std(ddof=1) / sqrt(len(g))) if len(g) > 2 and g.std(ddof=1) > 0 else float("nan")
    yr = pd.Series(r1).groupby(f["year"].to_numpy()).mean()
    bycoin = pd.Series(r1).groupby(f["coin"].to_numpy()).sum().sort_values(ascending=False)
    drop_c = set(bycoin.index[: max(1, ceil(0.05 * len(bycoin)))])
    byday = pd.Series(r1).groupby(f["day"].to_numpy()).sum().sort_values(ascending=False)
    drop_d = set(byday.index[:5])
    hold = (f[f"{e}_x"] - f["fill_ts"]) / 3600
    out |= {"days": int(f["day"].nunique()), "coins": int(f["coin"].nunique()), "fill_pct": 100 * len(f) / len(p),
            "win_pct": 100 * len(win) / len(r1), "be_win_pct": 100 * abs(al) / (aw + abs(al)) if aw + abs(al) > 0 else float("nan"),
            "avg_win_r": aw, "avg_loss_r": al, "r_fill": r1.mean(), "r_fill_2x": r2.mean(), "r_plan": r1.sum() / len(p),
            "pf": win.sum() / abs(loss.sum()) if loss.sum() < 0 else float("inf"), "t_day": t,
            "per_year": {int(k): round(float(v), 4) for k, v in yr.items()},
            "n_year": {int(k): int(v) for k, v in f.groupby("year").size().items()},
            "pos_years": int(sum(yr.get(y, -1) > 0 for y in YEARS)),
            "r_fill_no_top5pct_coins": float(r1[~f["coin"].isin(drop_c).to_numpy()].mean()),
            "r_fill_no_top5_days": float(r1[~f["day"].isin(drop_d).to_numpy()].mean()),
            "fills_per_year": len(f) / SPAN["design"], "median_hold_h": float(hold.median()),
            "avg_win_pct_price": float((win * (f["dist"] / f["fp"]).to_numpy()[r1 > 0]).mean() * 100) if len(win) else float("nan")}
    if e == "prot":
        c = p[p["c2_prot_r"].notna()]
        if len(c):
            real = np.where(c["filled"], c["prot_r1"].fillna(0.0), 0.0)
            out |= {"ctrl_plans": len(c), "ctrl_real_r_plan": float(real.mean()), "ctrl_r_plan": float(c["c2_prot_r"].mean()),
                    "ctrl_r_fill": float(c["c2_prot_r"].sum() / c["c2_prot_fill"].sum()) if c["c2_prot_fill"].sum() else float("nan")}
            out["beats_ctrl"] = bool(out["ctrl_real_r_plan"] > out["ctrl_r_plan"])
    if plain is not None:  # "any day, same coins": the plain plans of this cell's coins
        q = plain[plain["filled"] & plain["coin"].isin(set(f["coin"]))]
        out["anyday_same_coins_r_fill"] = float(q[f"{e}_r1"].mean())
    return out


def gate(s: dict) -> dict:
    g = {"fills": s.get("fills", 0) >= 300, "days": s.get("days", 0) >= 150, "r1": s.get("r_fill", -9) >= 0.10,
         "r2": s.get("r_fill_2x", -9) > 0, "t": s.get("t_day", -9) >= 3.0, "years": s.get("pos_years", 0) >= 4,
         "ctrl": s.get("beats_ctrl")}
    g = {k: (None if v is None else bool(v)) for k, v in g.items()}  # numpy bools are not `True`
    g["pass"] = all(v is True for v in g.values())
    return g


def main(part: str = "design") -> None:
    assert part == "design"
    rows, best = [], None
    data = {k: load(k, part) for k in KINDS}
    for kind in KINDS:
        d = data[kind]
        for side in SIDES:
            ds = d[d["side"] == side]
            ms = masks(ds, side)
            for cell, m in ms.items():
                s = stats(ds[m], "prot", ds)
                rows.append({"kind": kind, "side": side, "cell": cell, "exit": "prot", **s, "gate": gate(s)})
                if cell != "plain" and s.get("fills", 0) >= 300 and s.get("days", 0) >= 150:
                    if best is None or s["r_fill"] > best[3]:
                        best = (kind, side, cell, s["r_fill"])
    exits = []
    for kind in KINDS:
        for side in SIDES:
            ds = data[kind][data[kind]["side"] == side]
            ms = masks(ds, side)
            todo = [("plain", ms["plain"])] + ([(best[2], ms[best[2]])] if best and best[:2] == (kind, side) else [])
            for cell, m in todo:
                for e in EXITS:
                    s = stats(ds[m], e)
                    exits.append({"kind": kind, "side": side, "cell": cell, "exit": e, **s, "gate": gate(s)})
    stamp = datetime.now(timezone.utc).isoformat()
    json.dump({"made_utc": stamp, "best_cell": best, "a_cells": rows, "exits": exits},
              open(OUT / "design_cells.json", "w"), indent=1, default=float)
    print("best", best, "| A passes", sum(r["gate"]["pass"] for r in rows), "of", len(rows),
          "| exit passes", sum(r["gate"]["pass"] for r in exits), "of", len(exits))


if __name__ == "__main__":
    main(*sys.argv[1:])
