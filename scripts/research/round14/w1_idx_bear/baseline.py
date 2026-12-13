"""Round 14 W1 task 4: demo account per bear episode (batch.demo_account: Rp 100 m, 1% risk, config/risk.yaml limits),
started fresh at each episode with the trades signalled inside it, against cash (0%) and IHSG held over the episode.
Books: the best version of each new family by bear validation mean R (no version passed, PREREG task 4), and the two
forward-testing rules (52-Week v10, Alt v4) for reference. Writes out/baseline.json and out/baseline.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402

from edgewise.backtest import batch  # noqa: E402


def demo(df: pd.DataFrame) -> dict | None:
    if df.empty:
        return None
    ts = [{"entry_time": C.dnum(e), "exit_time": C.dnum(x), "symbol": s, "entry": float(en), "stop": float(st),
           "pct": float(p)} for e, x, s, en, st, p in df[["entry_day", "exit_day", "sym", "entry", "stop", "pct"]]
          .itertuples(index=False)]
    d = batch.demo_account(ts, 100_000_000, C.LOT, "idx")
    return None if d is None else {k: d[k] for k in ("return_pct", "max_drawdown_pct", "taken", "skipped")}


def books() -> dict[str, pd.DataFrame]:
    fam = pd.read_parquet(C.OUT / "fam_trades.parquet")
    fam = fam[(fam["regime"] == "bear")]
    res = json.loads((C.OUT / "fam_results.json").read_text())
    out = {}
    for f in ("CAP", "THR", "FX", "DIV"):
        vs = {v: r["bear"]["validation"].get("mean_r", -9) for v, r in res.items() if r["family"] == f}
        best = max(vs, key=vs.get)
        out[f"{best} (best {f}, not passed)"] = fam[fam["version"] == best]
    rsl = pd.read_parquet(C.OUT / "rsl_trades.parquet")
    rsl = rsl[(rsl["k"] == 1.0) & (rsl["reason"] != "end_of_data") & ~rsl["entry_up_locked"]]
    vv = {v: g[g["sig_day"] >= C.SPLIT]["r"].mean() for v, g in rsl.groupby("strategy")}
    best = max(vv, key=vv.get)
    out[f"{best} (best RSL, not passed)"] = rsl[rsl["strategy"] == best]
    dt = pd.read_parquet(C.OUT / "daily_trades.parquet")
    dt = dt[(dt["k"] == 1.0) & (dt["reason"] != "end_of_data") & ~dt["entry_up_locked"]]
    dt = dt[dt["sig_day"].map(C.regimes()["regime"]) == "bear"]
    for stem in ("idx-52w-high-hold-v10", "idx-52w-high-hold-alt-v4"):
        out[f"{stem} (forward-testing, bear trades)"] = dt[dt["strategy"] == stem]
    for k, df in out.items():
        df = df.copy()
        for c in ("entry_day", "exit_day", "sig_day"):
            df[c] = pd.to_datetime(df[c])
        out[k] = df
    return out


def main() -> None:
    ep = C.episodes()
    res, L = {}, ["# Demo account per bear episode (round 14 W1, task 4)", "",
                  "Rp 100 m fresh at each episode, 1% risk a trade, config/risk.yaml limits (batch.demo_account), trades "
                  "signalled inside the episode (exits may fall after it). Cash = 0%. IHSG = first to last close of the "
                  "episode.", ""]
    bk = books()
    head = "| episode | IHSG % | cash % | " + " | ".join(bk) + " |"
    L += [head, "|" + "---|" * (3 + len(bk))]
    for _, e in ep.iterrows():
        name = f"{e['first'].date()}..{e['last'].date()}"
        row = {"ihsg_pct": float(e["change_pct"])}
        cells = []
        for k, df in bk.items():
            x = df[(df["sig_day"] >= e["first"]) & (df["sig_day"] <= e["last"])]
            d = demo(x)
            row[k] = d
            cells.append("-" if d is None else f"{d['return_pct']:+.1f} (dd {d['max_drawdown_pct']:.1f}, n {d['taken']})")
        res[name] = row
        L.append(f"| {name} | {e['change_pct']:+.1f} | 0.0 | " + " | ".join(cells) + " |")
    (C.OUT / "baseline.json").write_text(json.dumps(res, indent=1, default=str))
    (C.OUT / "baseline.md").write_text("\n".join(L))
    print("\n".join(L[-len(ep) - 2:]))


if __name__ == "__main__":
    main()
