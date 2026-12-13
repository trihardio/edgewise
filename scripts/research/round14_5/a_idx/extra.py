"""Round 14.5 A: N1-40 added to the daily book at 0.25% risk (paper route), and path noise of the hourly books
(PREREG deviations 2 and 4). Writes out/extra.json, out/extra.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import book as B  # noqa: E402
import hourly as H  # noqa: E402
import noise as N  # noqa: E402

C = B.C


def n1(k: float) -> pd.DataFrame:
    t = pd.read_parquet(B.OUT / "n1_trades.parquet")
    t = t[(t["strategy"] == "n1-40") & (t["k"] == k) & (t["reason"] != "end_of_data") & ~t["entry_up_locked"]].copy()
    for c in ("sig_day", "entry_day", "exit_day"):
        t[c] = pd.to_datetime(t[c]).astype("datetime64[ns]")
    t["regime"] = t["sig_day"].map(B.LAB).fillna("none")
    t["e"] = (t["entry_day"] - C.DAY0).dt.days.astype(int)
    t["x"] = (t["exit_day"] - C.DAY0).dt.days.astype(int)
    t["sd"] = (t["sig_day"] - C.DAY0).dt.days.astype(int)
    t["ord"] = len(B.BOOK)
    t["mult"] = 0.25
    return t


def runs(t: pd.DataFrame) -> dict:
    out = {}
    for wn in ("design", "validation"):
        wt = B.windows(t)[wn]
        sym = B.account(wt.sort_values(["e", "sym", "ord"], kind="stable").reset_index(drop=True))
        rs = []
        for seed in range(N.SEEDS):
            x = wt.assign(_k=N.key(seed, wt)).sort_values(["e", "_k"], kind="stable").reset_index(drop=True)
            a = B.account(x)
            rs.append(a["ret"])
        out[wn] = {"symbol_order": (sym["ret"], sym["dd"]), "rets": rs}
    return out


def main() -> None:
    B.build_specs()
    res, L = {}, ["# N1-40 in the book at 0.25% risk; hourly path noise (round 14.5 A)", "",
                  "Daily: return % (symbol order, maxDD) and the 50-order median [5th-95th]; share of orders beating "
                  "the same book without N1.", "", "| book | k | design | validation | beats without N1 (design / val) |",
                  "|---|---|---|---|---|"]
    for v in ("BASE", "G2", "W1-BEAR-OFF"):
        for k in (1.0, 2.0):
            base = runs(B.book_trades(v, k))
            plus = runs(pd.concat([B.book_trades(v, k), n1(k)], ignore_index=True))
            res[f"{v}|{k:g}x"] = {"without": base, "with_n1": plus}
            cell = []
            for wn in ("design", "validation"):
                p = np.array(plus[wn]["rets"])
                cell.append(f"{plus[wn]['symbol_order'][0]:+.1f} (dd {plus[wn]['symbol_order'][1]:.1f}; without "
                            f"{base[wn]['symbol_order'][0]:+.1f}); med {np.median(p):+.0f} [{np.percentile(p, 5):+.0f}, "
                            f"{np.percentile(p, 95):+.0f}]")
            beats = [float((np.array(plus[w]["rets"]) > np.array(base[w]["rets"])).mean()) for w in ("design", "validation")]
            L.append(f"| {v} + N1-40 @0.25% | {k:g}x | {cell[0]} | {cell[1]} | {beats[0]:.2f} / {beats[1]:.2f} |")
    T = H.trades()
    L += ["", "## Hourly books: 50 random same-day orders (paired by trade), return % median [5th-95th], share beating BASE",
          "", "| window | version | 1x | 2x | beats BASE 1x / 2x |", "|---|---|---|---|---|"]
    for w in ("kaggle_2020_2023", "app_2024_2026"):
        base = {}
        for v in ("BASE", "H-OFF", "H-Q"):
            row = {}
            for k in (1.0, 2.0):
                t = T[(T["window"] == w) & (T["k"] == k)].copy()
                t["mult"] = [H.mult(v, s, rg) for s, rg in zip(t["strategy"], t["regime"], strict=True)]
                t["strategy"] = t["strategy"].astype(str)
                rs = []
                for seed in range(N.SEEDS):
                    x = t.assign(_k=N.key(seed, t)).sort_values(["e", "_k"], kind="stable").reset_index(drop=True)
                    rs.append(B.account(x)["ret"])
                row[k] = np.array(rs)
            if v == "BASE":
                base = row
            res[f"hourly|{w}|{v}"] = {f"{k:g}x": row[k].tolist() for k in row}
            f = lambda a: f"{np.median(a):+.1f} [{np.percentile(a, 5):+.1f}, {np.percentile(a, 95):+.1f}]"  # noqa: E731
            L.append(f"| {w} | {v} | {f(row[1.0])} | {f(row[2.0])} | {(row[1.0] > base[1.0]).mean():.2f} / "
                     f"{(row[2.0] > base[2.0]).mean():.2f} |")
    (B.OUT / "extra.json").write_text(json.dumps(res, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
    (B.OUT / "extra.md").write_text("\n".join(L))
    print("\n".join(L[4:]))


if __name__ == "__main__":
    main()
