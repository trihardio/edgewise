"""F3: the Forced-Flow Book's levers (sizing, regime exposure) chosen on each part's DESIGN trades only, scored on the
round 15 book window 2024-07-01..2026-10-31 with the round 15 book code (5% open-risk cap, median of 50 same-time
orders, weekly block bootstrap 5,000). Parts as round15/lead_book/book.py loads them."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "research" / "round15" / "lead_book"))
import book  # noqa: E402

CUR = dict(book.RISK)


def all_parts() -> pd.DataFrame:
    sb = ROOT / "data/results/research/crypto_round11/sizing_book"
    a = []
    for p in ("design", "holdout"):
        x = pd.read_csv(sb / f"lds_{p}.csv")
        a.append(pd.DataFrame({"part": "LDS", "entry": pd.to_datetime(x.entry_time, utc=True),
                               "exit": pd.to_datetime(x.exit_time, utc=True), "r1": x.r, "r2": x.r_2x, "per": p}))
    dns = pd.read_csv(ROOT / "scripts/research/round15/w3_events/out/partA_trades.csv")
    dns = dns[dns.cell == "A-H"]
    one, two = dns[dns.k == 1.0], dns[dns.k == 2.0]
    m = one.merge(two[["sym", "t", "R"]], on=["sym", "t"], suffixes=("", "_2x"))
    e = pd.to_datetime(m.entry_time, utc=True)
    a.append(pd.DataFrame({"part": "DNS", "entry": e, "exit": pd.to_datetime(m.exit_time, utc=True), "r1": m.R,
                           "r2": m.R_2x, "per": np.where(e < pd.Timestamp("2023-01-01", tz="UTC"), "design", "val")}))
    v = pd.read_csv(ROOT / "scripts/research/round14/w3_options/out/fin_trades_V36.csv")
    m2 = pd.read_csv(ROOT / "scripts/research/round14/w3_options/out/m_trades.csv.gz")
    m2 = m2[(m2.combo == "IC|0.3|0.1|7|hold") & (m2.variant == "x2")][["coin", "entry", "R"]]
    v = v.merge(m2.rename(columns={"R": "R_x2"}), on=["coin", "entry"], how="left")
    assert v["R_x2"].notna().all(), "every V36 trade needs its x2 twin (deviation 8)"
    a.append(pd.DataFrame({"part": "V36", "entry": pd.to_datetime(v["entry"], utc=True),
                           "exit": pd.to_datetime(v["exit"], utc=True), "r1": v.R, "r2": v.R_x2, "per": v["period"]}))
    t = pd.concat(a, ignore_index=True)
    reg = pd.read_csv(ROOT / "scripts/research/round14/regimes_crypto.csv")
    reg.index = pd.to_datetime(reg.pop("time"), utc=True)
    day = t.entry.dt.floor("D") - pd.Timedelta(days=1)
    t["regime"] = reg["regime"].reindex(day).to_numpy()
    return t


def score(t: pd.DataFrame, risk: dict, off: set[tuple[str, str]] | None = None) -> dict:
    w = t[(t.exit >= book.START) & (t.exit < book.END)].copy()
    if off:
        w = w[[(p, r) not in off for p, r in zip(w.part, w.regime)]]
    w = w.sort_values("exit").reset_index(drop=True)
    book.RISK.clear()
    book.RISK.update(risk)
    runs = [book.capped(w, s) for s in range(50)]
    tot = [book.curve(x, "r1")[0] for x in runs]
    x = runs[int(np.argsort(tot)[len(tot) // 2])]
    res = {"risk": risk, "off": sorted(off or []), "trades": len(x), "of": len(w)}
    for col in ("r1", "r2"):
        a, b = book.curve(x, col)
        res[col] = {"total_pct": round(100 * a, 1), "maxdd_pct": round(100 * b, 1), "mc": book.bootstrap(x, col),
                    "years": {str(y): round(100 * book.curve(g, col)[0], 1) for y, g in x.groupby(x.exit.dt.year)}}
    book.RISK.clear()
    book.RISK.update(CUR)
    return res


def main() -> None:
    t = all_parts()
    d = t[t.per == "design"]
    des = d.groupby("part")["r1"].agg(["count", "mean", "std"])
    des["var"] = des["std"] ** 2
    out = {"design": des.round(4).to_dict("index")}
    # V31 quarter Kelly, clipped; parts with < 30 design trades keep their current size
    k31 = {}
    for p, r in des.iterrows():
        k31[p] = CUR[p] if r["count"] < 30 else float(np.clip(0.25 * r["mean"] / r["var"], 0.0025, 0.01))
    # V32 equal risk contribution: 1/std, average equal to the current average, clipped
    inv = {p: 1 / des.loc[p, "std"] for p in des.index}
    sc = np.mean(list(CUR.values())) / np.mean(list(inv.values()))
    k32 = {p: float(np.clip(inv[p] * sc, 0.0025, 0.01)) for p in inv}
    # V33 regime exposure: off where the design mean < 0 with >= 10 design trades in that regime
    cell = d.groupby(["part", "regime"])["r1"].agg(["count", "mean"])
    out["design_cells"] = {f"{a}|{b}": [int(r["count"]), round(float(r["mean"]), 3)] for (a, b), r in cell.iterrows()}
    off = {(a, b) for (a, b), r in cell.iterrows() if r["count"] >= 10 and r["mean"] < 0}
    out["current"] = score(t, CUR)
    out["V31"] = score(t, k31)
    out["V32"] = score(t, k32)
    out["V33"] = score(t, CUR, off)
    (HERE / "out" / "f3_book.json").write_text(json.dumps(out, indent=1, default=str))
    for k in ("current", "V31", "V32", "V33"):
        r = out[k]
        print(k, {p: round(100 * v, 2) for p, v in r["risk"].items()}, "off", r["off"], "trades", r["trades"], "/", r["of"],
              "| 1x", r["r1"]["total_pct"], "dd", r["r1"]["maxdd_pct"], "mc5", r["r1"]["mc"]["total_pct_5_50_95"][0],
              "| 2x", r["r2"]["total_pct"], "dd", r["r2"]["maxdd_pct"])
    print("design", json.dumps(out["design"]))
    print("cells", json.dumps(out["design_cells"]))


if __name__ == "__main__":
    main()
