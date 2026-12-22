"""The ONE validation read, after FREEZE.md: v0..v5 of X1 and X2 on validation (X1 2023-01-01 on, X2 2024-07-01 on),
every coin. Refuses a second run (out/VALIDATION_READ marks the first). Also the final versions on design (paper-route
design items). Writes out/valid_<s>.json, out/valid_<s>_tables.md, per_coin_X1.csv / per_coin_X2.csv,
ref_trades_X1.csv / ref_trades_X2.csv, out/valid_trades/*.parquet.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from datetime import datetime, timezone

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import core  # noqa: E402
import lib  # noqa: E402
import passrun  # noqa: E402

OUT = lib.HERE / "out"
VT = OUT / "valid_trades"
MARK = OUT / "VALIDATION_READ"


def frozen() -> dict:
    txt = (lib.HERE / "FREEZE.md").read_text()
    block = re.search(r"```json\n(.*?)\n```", txt, re.S).group(1)
    h = re.search(r"sha256 of the JSON block: `([0-9a-f]{64})`", txt).group(1)
    assert hashlib.sha256(block.encode()).hexdigest() == h, "FREEZE.md JSON block hash mismatch"
    return json.loads(block)


def wmean(t: pd.DataFrame) -> float:
    w = t["w"].to_numpy(float) if "w" in t else np.ones(len(t))
    return round(float((t["R"] * w).mean()), 4)


def years_table(t: pd.DataFrame, t2: pd.DataFrame) -> list[dict]:
    out = []
    for y, g in t.groupby("year"):
        g2 = t2[t2["year"] == y]
        out.append({"year": int(y), "n": len(g), "meanR": round(float(g.R.mean()), 4), "wmeanR": wmean(g),
                    "meanR_2x": round(float(g2.R.mean()), 4) if len(g2) else None,
                    "win": round(float((g.R > 0).mean()), 4)})
    return out


def demo_block(s: str, t: pd.DataFrame, t2: pd.DataFrame, sl: str) -> dict:
    out = {}
    for risk in (0.25, 1.0):
        for k, tt in (("1x", t), ("2x", t2)):
            a = lib.score(tt, s, sl, risk=risk)
            b = lib.score(tt, s, sl, risk=risk, halt=False)
            out[f"{risk}%_{k}"] = {"ret_yr": a["ret_yr"], "dd": a["dd"], "halted": a["halted"], "taken": a["taken"],
                                   "total_pct": a["total_pct"], "nohalt_ret_yr": b["ret_yr"], "nohalt_dd": b["dd"]}
    return out


def spikes_touched(t: pd.DataFrame) -> int:
    sp = pd.read_csv(lib.P2D / "spikes.csv", parse_dates=["time"])
    n = 0
    for sym, g in sp.groupby("symbol"):
        tt = t[t["sym"] == sym]
        if tt.empty:
            continue
        for ts in g["time"]:
            n += int(((pd.to_datetime(tt["time"], utc=True) <= ts) & (pd.to_datetime(tt["exit_time"], utc=True) > ts)).sum())
    return n


def evaluate(s: str, spec: dict, sl: str) -> tuple[dict, pd.DataFrame]:
    t = passrun.run_spec(s, spec, sl)
    t2 = passrun.run_spec(s, spec, sl, k=2.0)
    c = passrun.run_spec(s, spec, sl, controls=1)
    st, st2 = lib.stats(t), lib.stats(t2)
    ctl = {n: {"n": int((c.ctl == n).sum()), "meanR": round(float(c.loc[c.ctl == n, "R"].mean()), 4)}
           for n in ("ctl_random", "ctl_shift", "ctl_month")} if not c.empty else {}
    if s == "x1" and not c.empty:
        for n in ctl:
            ctl[n]["net_pct"] = round(float(c.loc[c.ctl == n, "net"].mean() * 100), 4)
    reg = {k: {"n": len(g), "meanR": round(float(g.R.mean()), 4), "wmeanR": wmean(g)} for k, g in t.groupby("regime")}
    tier = {k: {"n": len(g), "meanR": round(float(g.R.mean()), 4)} for k, g in t.groupby("tier")}
    exch = {str(k): {"n": len(g), "meanR": round(float(g.R.mean()), 4), "coins": int(g.sym.nunique())}
            for k, g in t.groupby("bybit_only")}
    res = {"stats": st, "n": len(t), "n_yr": round(len(t) / lib.YEARS[s][sl if sl != "validation" else "validation"], 1),
           "wmeanR": wmean(t), "stats_2x": st2, "net_pct": round(float(t["net"].mean() * 100), 4) if "net" in t else None,
           "controls": ctl, "mc": lib.boot_day(t), "drop_best": lib.drop_best(t), "years": years_table(t, t2),
           "regimes": reg, "tiers": tier, "bybit_only": exch, "demo": demo_block(s, t, t2, sl),
           "coins_traded": int(t.sym.nunique()), "dead_coins_traded": int(t.loc[t["dead"] == True, "sym"].nunique()),  # noqa: E712
           "spike_trades": spikes_touched(t)}
    return res, t


def paper_route(d: dict, v: dict) -> dict:
    yrs = [y for y in v["years"] if y["year"] != 2026 or y["n"] >= 10]
    pos = sum(y["meanR"] > 0 for y in yrs)
    dc, vc = d["controls"], v["controls"]
    return {
        "d_trades>=30": d["n"] >= 30,
        "d_mean>0_and_boot5>0": d["stats"]["meanR"] > 0 and d["mc"]["mean_r"][0] > 0,
        "d_pf>=1.2": d["stats"]["pf"] >= 1.2,
        "d_2x>0": d["stats_2x"]["meanR"] > 0,
        "d_beats_both_controls": all(d["stats"]["meanR"] > dc[k]["meanR"] for k in ("ctl_random", "ctl_shift")) if dc else False,
        "v_trades>=30": v["n"] >= 30,
        "v_mean>0": v["stats"]["meanR"] > 0,
        "v_2x>0": v["stats_2x"]["meanR"] > 0,
        "v_pf>=1.1": v["stats"]["pf"] >= 1.1,
        "v_no_best3_coins>0": v["drop_best"]["no_best3_coins"] > 0,
        "v_no_best10_days>0": v["drop_best"]["no_best10_days"] > 0,
        "v_beats_random_control": v["stats"]["meanR"] > vc.get("ctl_random", {}).get("meanR", np.inf),
        f"v_positive_years>=3 ({pos} of {len(yrs)})": pos >= 3,
    }


def grade_b(d: dict, v: dict) -> dict:
    g = {"trades>=100": v["n"] >= 100, "pf>=1.3": v["stats"]["pf"] >= 1.3,
         "dd_at_1%<=25": v["demo"]["1.0%_1x"]["nohalt_dd"] <= 25,
         "meanR>=0.15": v["stats"]["meanR"] >= 0.15,
         "oos/is>=0.5": (v["stats"]["meanR"] / d["stats"]["meanR"] >= 0.5) if d["stats"]["meanR"] > 0 else False,
         "2x>0": v["stats_2x"]["meanR"] > 0, "mc_dd95_at_1%<=35": v["mc"]["dd_pct_1"][2] <= 35}
    g["all"] = all(g.values())
    return g


def main() -> None:
    fz = frozen()
    assert not MARK.exists(), "the validation read already happened"
    st = json.loads(passrun.STATE.read_text())
    for s in ("x1", "x2"):
        assert fz[s]["v5"] == st[s]["current"], f"FREEZE.md v5 of {s} differs from state.json"
    MARK.write_text(datetime.now(timezone.utc).isoformat())
    VT.mkdir(exist_ok=True)
    for s in ("x1", "x2"):
        out, done = {}, {}
        for ver, spec in fz[s].items():
            key = json.dumps(spec, sort_keys=True)
            if key not in done:
                r, t = evaluate(s, spec, "validation")
                t.to_parquet(VT / f"{s}_{ver}.parquet")
                done[key] = (ver, r, t)
            first, r, t = done[key]
            out[ver] = {"spec": spec, "same_as": first if first != ver else None, **r}
        fin = fz[s]["v5"]
        d, td = evaluate(s, fin, "design")
        td.to_parquet(VT / f"{s}_v5_design.parquet")
        v5 = out["v5"]
        out["v5_design"] = d
        out["paper_route"] = paper_route(d, v5)
        out["grade_b"] = grade_b(d, v5)
        tv = done[json.dumps(fin, sort_keys=True)][2]
        both = pd.concat([td.assign(window="design"), tv.assign(window="validation")], ignore_index=True)
        pc = core.per_coin(both, core.coins(), s)
        pc.to_csv(lib.HERE / f"per_coin_{s.upper()}.csv", index=False)
        cols = [c for c in ("sym", "exchange", "window", "slice", "time", "exit_time", "side", "entry", "exit", "S", "R",
                            "w", "why", "net", "gross", "fund", "fund_R", "age", "sig_day", "tier", "regime") if c in both]
        both[cols].to_csv(lib.HERE / f"ref_trades_{s.upper()}.csv", index=False)
        (OUT / f"valid_{s}.json").write_text(json.dumps(out, indent=1, default=str))
        for ver in fz[s]:
            o = out[ver]
            print(s, ver, o["n"], o["stats"]["meanR"], o["wmeanR"], "2x", o["stats_2x"]["meanR"], "pf", o["stats"]["pf"],
                  "demo.25", o["demo"]["0.25%_1x"]["ret_yr"], o["demo"]["0.25%_1x"]["dd"], flush=True)


if __name__ == "__main__":
    main()
