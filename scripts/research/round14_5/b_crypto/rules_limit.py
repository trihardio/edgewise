"""Task 4, N1-N2 and the descriptive limit-plan cells: swing / intraday limit plans by side x chosen-label state x split.

N1 swing limit shorts on fast-bear days, N2 intraday limit shorts on fast-bear days (reference). Per fill, protect exit,
1x and 2x. Control (a): the same plans (every plan of the rule, filled or not) entered at market (D-157 M arm, protect exit):
beaten when the rule's mean R per fill is above the 95th percentile of the control's day-clustered bootstrap mean. Control (b): N/A (the rule is every plan in
the regime). Pass rule: PREREG (round 14 paper route). Writes out/rules_limit.json, out/limit_cells.md.
"""
from __future__ import annotations

import glob
import json
import sys

import numpy as np
import pandas as pd

import bc
import book
import pools

sys.path.insert(0, str(bc.W2))
import common as C  # noqa: E402  (W2's cell statistics)

D157 = bc.RES / "crypto_round7" / "limits_hist"


def m_arm(kind: str) -> pd.DataFrame:
    k = 24 if kind == "intraday" else 1
    parts = []
    for f in glob.glob(str(D157 / f"work1_{kind}_k{k}" / "*.parquet")):
        try:
            parts.append(pd.read_parquet(f, columns=["coin", "side", "t_dec", "M_prot_r"]))
        except Exception:  # noqa: BLE001  (an empty file has no columns)
            continue
    m = pd.concat(parts, ignore_index=True).rename(columns={"M_prot_r": "m1"})
    if kind == "swing":
        n = pd.read_parquet(bc.OUT / "plans_ext.parquet", columns=["coin", "side", "t_dec", "M_prot_r"]).rename(columns={"M_prot_r": "m1"})
        m = pd.concat([m[m["t_dec"] < int(pools.START.timestamp())], n], ignore_index=True)
    return m.drop_duplicates(["coin", "side", "t_dec"])


def boot95(x: np.ndarray, day: np.ndarray) -> float:
    return C.boot_days(x, day)[1]


def judge(t: pd.DataFrame, eps, allp: pd.DataFrame) -> dict:
    """t: the rule's fills; allp: every plan of the rule (filled or not), whose market arm is control (a). The market
    arm of the filled plans alone is biased low (a limit fills after the price moved against a market entry)."""
    res = {}
    for sp, (a, b) in (("design", book.DES), ("validation", book.VAL)):
        x = t[(t["day"] >= a) & (t["day"] <= b)]
        c = C.cell(x.rename(columns={"r1": "r", "r2": "r2"}))
        if c.get("n", 0):
            mm = allp[(allp["day"] >= a) & (allp["day"] <= b)].dropna(subset=["m1"])
            c["per_plan_limit"] = round(float(allp.loc[(allp["day"] >= a) & (allp["day"] <= b), "r1"].mean()), 3)
            c["ctrl_a_mean"] = round(float(mm["m1"].mean()), 3)
            c["ctrl_a_p95"] = round(boot95(mm["m1"].to_numpy(float), mm["day"].to_numpy()), 3)
            c["ctrl_a_beat"] = bool(c["mean"] > c["ctrl_a_p95"])
            c["eps"] = {e: [int(((x["day"] >= ea) & (x["day"] <= eb)).sum()),
                            round(float(x.loc[(x["day"] >= ea) & (x["day"] <= eb), "r1"].mean()), 3)]
                        for e, ea, eb in eps if ((x["day"] >= ea) & (x["day"] <= eb)).any()}
        res[sp] = c
    d, v = res["design"], res["validation"]
    res["design_pass"] = bool(d.get("n", 0) >= 30 and d["mean"] > 0 and d["b5"] > 0 and d["pf"] >= 1.2 and d["mean2"] > 0
                              and d["ctrl_a_beat"]) if d.get("n", 0) else False
    if v.get("n", 0):
        em = [m for _, m in v["eps"].values()]
        res["val_items"] = {"count": v["n"] >= 30, "mean": v["mean"] > 0, "x2": v["mean2"] > 0, "pf": v["pf"] >= 1.1,
                            "ex3c10d": (v.get("ex3c10d") or -1) > 0, "ctrl_a": v["ctrl_a_beat"],
                            "episodes": sum(m > 0 for m in em) >= len(em) / 2 if em else False}
        res["val_pass"] = all(res["val_items"].values())
    return res


def main() -> None:
    P = pools.build()
    F = json.loads((bc.OUT / "choice.json").read_text())["chosen"] or "L1"
    fast = book.LAB[F].astype(bool)
    eps = book.fast_episodes(fast)
    out, md = {}, ["| kind | side | state | design: fills (days) win/BE% mean [2x] PF b5 | validation | val ex best 3 coins + 10 days |",
                   "|---|---|---|---|---|---|"]
    for kind in ("swing", "intraday"):
        p = P[kind]
        p = p.merge(m_arm(kind), on=["coin", "side", "t_dec"], how="left")
        p["st"] = np.where(fast.reindex(p["day"]).fillna(False).to_numpy(bool), "fast-bear", "not")
        allp = p[(p["side"] == "short") & (p["st"] == "fast-bear")]
        p = p[p["filled"]]
        for side in ("long", "short"):
            for st in ("fast-bear", "not"):
                x = p[(p["side"] == side) & (p["st"] == st)].rename(columns={"r1": "r"})
                d = C.cell(x[(x["day"] >= book.DES[0]) & (x["day"] <= book.DES[1])])
                v = C.cell(x[(x["day"] >= book.VAL[0]) & (x["day"] <= book.VAL[1])])
                md.append(f"| {kind} | {side} | {st} | {C.fmt(d)} | {C.fmt(v)} | {v.get('ex3c10d', '')} |")
        rule = p[(p["side"] == "short") & (p["st"] == "fast-bear")]
        out["N1" if kind == "swing" else "N2"] = judge(rule, eps, allp)
        print(kind, {k: out["N1" if kind == "swing" else "N2"].get(k) for k in ("design_pass", "val_pass", "val_items")}, flush=True)
    (bc.OUT / "rules_limit.json").write_text(json.dumps({"label": F, "results": out}, indent=1, default=str))
    (bc.OUT / "limit_cells.md").write_text(f"Label {F}. Cell: fills (signal days): win / break-even win % mean R [2x] PF b5.\n\n" + "\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
