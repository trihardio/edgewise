"""Design verdicts (entries before 2024-07-01) for every pre-declared version, from run.py's trades and features.py's
listing panel. Writes design_results.json and design_table.md. The gate is the one in predeclared.md.

  .venv/bin/python -I scripts/research/crypto_round11/listing_structure/verdict.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run  # noqa: E402
import stats as S  # noqa: E402

OUT = run.OUT
D0 = pd.Timestamp("2020-01-01", tz="UTC")
TRAIN_END, VAL_START = pd.Timestamp("2022-07-01", tz="UTC"), pd.Timestamp("2022-08-01", tz="UTC")
YEARS = {"design": (run.DESIGN_CUT - D0).days / 365.25, "train": (TRAIN_END - D0).days / 365.25,
         "val": (run.DESIGN_CUT - VAL_START).days / 365.25}
FILTERS = {  # id -> (covered mask, kept mask) on the parent's trades joined to the listing panel
    "V02": lambda x: (x["fl_pct"].notna(), x["fl_pct"] >= 0.40),
    "V03": lambda x: (pd.Series(True, index=x.index), x["ltype"] == "airdrop"),
    "V04": lambda x: (pd.Series(True, index=x.index), x["ltype"].isin(["airdrop", "primary_other"])),
    "V05": lambda x: (x["float0"].notna(), x["float0"] < 0.20),
    "V06": lambda x: (x["fdv0"].notna(), x["fdv0"] >= 1e9)}
NAMES = {"V01": "parent (reproduction)", "V02": "day-0 front-loading top 60%", "V03": "airdrop listings only",
         "V04": "primary listings only", "V05": "float at listing < 20% (DefiLlama subset)",
         "V06": "FDV at listing >= $1B (DefiLlama subset)", "V07": "funding guard 0.274%/24h",
         "V08": "no target/partial/BE, 5-day stop, 60d", "V09": "no target/partial/BE, 10-day stop, 60d",
         "V10": "no target/partial/BE, 10-day stop, 90d"}


def windows(t: pd.DataFrame) -> dict[str, pd.DataFrame]:
    e = t["entry_time"]
    return {"design": t, "train": t[e < TRAIN_END], "val": t[e >= VAL_START]}


def join_listings(t: pd.DataFrame, part: str) -> pd.DataFrame:
    L = pd.read_parquet(OUT / f"listings_{part}.parquet").dropna(subset=["perp"])
    L = L.sort_values("first").drop_duplicates("perp", keep="first").set_index("perp")
    cols = ["pair", "first", "fl", "fl_pct", "qv0", "qv0_pct", "ltype", "float0", "fdv0"]
    x = t.join(L[cols], on="symbol")
    assert x["first"].notna().all(), x[x["first"].isna()]["symbol"].unique()
    x["age_at_entry"] = (x["entry_time"].dt.normalize() - x["first"]).dt.days
    return x


def block(t1: pd.DataFrame, t2: pd.DataFrame) -> dict:
    w1, w2 = windows(t1), windows(t2)
    return {w: S.summary(w1[w], w2[w], YEARS[w]) for w in YEARS}


def main() -> None:
    t = S.add_r(pd.read_parquet(OUT / "trades-design-parent-V07-V08-V09-V10-leak.parquet"))
    assert t["entry_time"].max() < run.DESIGN_CUT
    main_ = t[t["kind"] == "main"]
    m1, m2 = main_[~main_["x2"]], main_[main_["x2"]]
    pools = {(j, k): t[(t["job"] == j) & (t["kind"] == k)] for j in ("parent", "V08", "V09", "V10")
             for k in ("ctrl_young", "ctrl_any")}
    p1 = join_listings(m1[m1["job"] == "parent"].copy(), "design")
    p2 = join_listings(m2[m2["job"] == "parent"].copy(), "design")
    par = block(p1, p2)
    res: dict = {"years": YEARS, "versions": {}}

    def controls(v1: pd.DataFrame, job: str) -> dict:
        return {"young_pool": S.random_checks(v1, pools[(job, "ctrl_young")]),
                "any_age_pool": S.random_checks(v1, pools[(job, "ctrl_any")])}

    par_total = par["design"]["total_r_per_year"]
    res["versions"]["V01"] = {"name": NAMES["V01"], **par, "controls": controls(p1, "parent")}
    # reproduction of round 10 (asserted, trade for trade, in report: see repro below)
    r10 = pd.read_parquet(run.r10.OUT / "trades-LDS.parquet", filters=[("job", "==", "parent"), ("kind", "==", "main")])
    r10 = r10.astype({"symbol": str}).sort_values(["x2", "symbol", "entry_time"]).reset_index(drop=True)
    mine = main_[main_["job"] == "parent"].sort_values(["x2", "symbol", "entry_time"]).reset_index(drop=True)
    same = (len(r10) == len(mine) and (r10["symbol"].values == mine["symbol"].values).all()
            and (r10["entry_time"].values == mine["entry_time"].values).all()
            and float(np.abs(r10["r"].values - mine["r"].values).max()) == 0.0
            and float(np.abs(r10["fund_r"].fillna(0).values - mine["fund_r"].fillna(0).values).max()) == 0.0)
    assert same, "parent does not reproduce round 10"
    res["versions"]["V01"]["reproduces_round10_trade_for_trade"] = True

    for vid, f in FILTERS.items():
        cov1, keep1 = f(p1)
        cov2, keep2 = f(p2)
        k1, d1 = p1[cov1 & keep1], p1[cov1 & ~keep1]
        diff, tdiff = S.kept_vs_dropped(p1.loc[cov1, "R"], keep1[cov1], p1.loc[cov1, "entry_time"])
        r = {"name": NAMES[vid], **block(k1, p2[cov2 & keep2])}
        r["covered_trades"] = int(cov1.sum())
        r["dropped"] = {"trades": int(len(d1)), "avg_r": round(float(d1["R"].mean()), 4) if len(d1) else None,
                        "sum_r": round(float(d1["R"].sum()), 2)}
        r["paired"] = {"kind": "kept minus dropped, day-clustered", "diff": round(diff, 4), "t": round(tdiff, 2)}
        for w in ("train", "val"):
            ww = windows(p1[cov1])[w]
            c, kk = f(ww)
            dw, tw = S.kept_vs_dropped(ww["R"], kk, ww["entry_time"])
            r["paired"][w] = {"diff": round(dw, 4), "t": round(tw, 2)}
        total_up = bool(len(d1) and d1["R"].mean() < 0)
        r["total_r_year_vs_parent"] = round(r["design"]["total_r_per_year"] - par_total, 2) if r["design"].get(
            "trades") else None
        r["controls"] = controls(k1, "parent") if len(k1) else None
        r["gate"] = S.gate(r["design"], tdiff, total_up)
        res["versions"][vid] = r

    for vid in ("V07", "V08", "V09", "V10"):
        v1 = m1[m1["job"] == vid]
        v2 = m2[m2["job"] == vid]
        r = {"name": NAMES[vid], **block(v1, v2)}
        md, mt, n = S.per_listing(v1, p1)
        r["paired"] = {"kind": "per listing summed R, version minus parent", "diff_per_listing": round(md, 4),
                       "t": round(mt, 2), "listings": n}
        for w in ("train", "val"):
            a, b = windows(v1)[w], windows(p1)[w]
            mdw, mtw, nw = S.per_listing(a, b)
            r["paired"][w] = {"diff_per_listing": round(mdw, 4), "t": round(mtw, 2), "listings": nw}
        r["total_r_year_vs_parent"] = round(r["design"]["total_r_per_year"] - par_total, 2)
        r["controls"] = controls(v1, "parent" if vid == "V07" else vid)
        r["gate"] = S.gate(r["design"], mt, r["total_r_year_vs_parent"] > 0)
        res["versions"][vid] = r

    leak = m1[m1["job"] == "leak"]
    res["leak_check"] = {"honest_avg_r": par["design"]["avg_r"], "honest_trades": par["design"]["trades"],
                         "leak_avg_r": round(float(leak["R"].mean()), 4), "leak_trades": int(len(leak)),
                         "leak_minus_honest": round(float(leak["R"].mean()) - par["design"]["avg_r"], 4),
                         "leak_scores_higher": bool(leak["R"].mean() > par["design"]["avg_r"])}
    assert res["leak_check"]["leak_scores_higher"], res["leak_check"]
    (OUT / "design_results.json").write_text(json.dumps(res, indent=1, default=str))

    rows = ["| id | version | trades (days, coins) | avg R 1x / 2x | win % (break-even) | PF | day t | trades/yr | total R/yr (vs parent) | paired diff, t | verdict |",
            "|---|---|---|---|---|---|---|---|---|---|---|"]
    for vid, r in res["versions"].items():
        s = r["design"]
        if not s.get("trades"):
            rows.append(f"| {vid} | {r['name']} | 0 | | | | | | | | no trades |")
            continue
        pr = r.get("paired") or {}
        pd_ = pr.get("diff", pr.get("diff_per_listing"))
        g = r.get("gate")
        verdict = "reproduces round 10" if vid == "V01" else ("PASS" if g and g["pass"] else "fail: " + ", ".join(
            k for k, v in g.items() if k != "pass" and not v))
        vs = r.get("total_r_year_vs_parent")
        rows.append(f"| {vid} | {r['name']} | {s['trades']} ({s['entry_days']}, {s['coins']}) | {s['avg_r']:+.3f} / "
                    f"{s['avg_r_2x']:+.3f} | {s['win_pct']} ({s['be_win_pct']}) | {s['pf']} | {s['t_day']} | "
                    f"{s['per_year']} | {s['total_r_per_year']:+.2f}{'' if vs is None else f' ({vs:+.2f})'} | "
                    f"{'' if pd_ is None else f'{pd_:+.3f}, t {pr.get(chr(116))}'} | {verdict} |")
    (OUT / "design_table.md").write_text("\n".join(rows) + "\n")
    print("\n".join(rows))
    print("leak", res["leak_check"])


if __name__ == "__main__":
    main()
