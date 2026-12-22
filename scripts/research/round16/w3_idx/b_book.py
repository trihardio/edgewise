"""Part B book (PREREG.md): G2 against B1-B3 on the 7 daily rules. Demo Rp 100 m, 1% risk, risk.yaml limits, lots,
one position a stock, median of 200 same-day orders, 1x and 2x; the extra (turn-on, non-bull) trades' R; the choice on
design; then the validation read of every version, with the bear episodes.

  .venv/bin/python scripts/research/round16/w3_idx/b_book.py
Writes out/b_book.md, out/b_book.json.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import w3common as K

SPLIT, BREADTH0 = pd.Timestamp("2018-01-01"), pd.Timestamp("2008-03-18")


def load() -> pd.DataFrame:
    t = pd.read_parquet(K.OUT / "b_trades.parquet")
    t = t[~t["entry_up_locked"] & (t["reason"] != "end_of_data")].copy()
    for c in ("sig_day", "entry_day", "exit_day"):
        t[c] = pd.to_datetime(t[c]).astype("datetime64[ns]")
    t["regime"] = t["sig_day"].map(K.idx_regimes()["regime"]).fillna("none")
    t["stop_frac"] = (t["entry"] - t["stop"]) / t["entry"]
    t["risk"] = 0.01
    return t


def main() -> None:
    t = load()
    eps = pd.read_csv(K.ROOT / "scripts/research/round14/episodes.csv")
    eps = eps[(eps.market == "idx") & (eps.regime == "bear") & (pd.to_datetime(eps["first"]) >= SPLIT)]
    res, lines = {}, ["# Part B: regime-turn labels on the live daily book (7 rules)", "",
                      "| version | window | ret 1x / 2x | maxDD 1x / 2x | taken | all trades mean R 1x [2x] | extra trades n, mean R 1x [2x], win | adopt |",
                      "|---|---|---|---|---|---|---|---|"]
    windows = {"design": lambda x: x[x["sig_day"] < SPLIT], "design_b": lambda x: x[(x["sig_day"] >= BREADTH0) & (x["sig_day"] < SPLIT)],
               "validation": lambda x: x[x["sig_day"] >= SPLIT]}
    for _, e in eps.iterrows():
        windows[f"ep {e['first']}"] = (lambda a, b: lambda x: x[(x["sig_day"] >= a) & (x["sig_day"] <= b)])(pd.Timestamp(e["first"]), pd.Timestamp(e["last"]))
    for wn, f in windows.items():
        for v in ("G2", "B1", "B2", "B3"):
            r = {}
            for k in (1.0, 2.0):
                x = f(t[(t["version"] == v) & (t["k"] == k)])
                r[k] = K.demo(x, draws=200 if not wn.startswith("ep") else 50) | {"n": len(x), "mean": float(x["r"].mean()) if len(x) else np.nan}
                ex = x[x["regime"] != "bull"]
                r[f"ex{k}"] = {"n": len(ex), "mean": float(ex["r"].mean()) if len(ex) else np.nan,
                               "win": float((ex["r"] > 0).mean()) if len(ex) else np.nan}
            res[f"{v}|{wn}"] = r
    for wn in windows:
        g = res[f"G2|{wn}"]
        for v in ("G2", "B1", "B2", "B3"):
            r = res[f"{v}|{wn}"]
            adopt = ""
            if wn == ("design_b" if v == "B2" else "design") and v != "G2":
                gg = res[f"G2|{wn}"]
                ok = (r[1.0]["ret"] > gg[1.0]["ret"] and r[2.0]["ret"] > gg[2.0]["ret"]
                      and r[1.0]["dd"] >= gg[1.0]["dd"] - 1 and r["ex2.0"]["n"] > 0 and r["ex2.0"]["mean"] > 0)
                adopt = "ADOPT" if ok else "no"
                res[f"{v}|adopt"] = adopt
            lines.append(f"| {v} | {wn} | {r[1.0].get('ret')} / {r[2.0].get('ret')} | {r[1.0].get('dd')} / {r[2.0].get('dd')} | {r[1.0].get('taken')} | "
                         f"{r[1.0]['mean']:+.3f} [{r[2.0]['mean']:+.3f}] | {r['ex1.0']['n']}, {r['ex1.0']['mean']:+.3f} "
                         f"[{r['ex2.0']['mean']:+.3f}], {r['ex1.0']['win']:.0%} | {adopt} |")
        del g
    (K.OUT / "b_book.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (K.OUT / "b_book.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    print("\n".join(lines[:3] + [x for x in lines if "| design" in x or "| validation |" in x]))


if __name__ == "__main__":
    main()
