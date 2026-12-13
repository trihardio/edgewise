"""Hourly: the 8 versions beside the unchanged rules: stats, bear episodes, Monte Carlo, the book account.
Writes out/hourly_versions.json and out/hourly_versions.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
from hourly_cells import RULES, YEARS  # noqa: E402

EPI = {"K": [("2019-09-17", "2020-11-04"), ("2022-12-07", "2023-07-18")],
       "A": [("2025-01-03", "2025-07-11"), ("2026-04-07", "2026-12-11")]}


def trades_of(t: pd.DataFrame, rule: str, w: str, gate: str, k: float) -> pd.DataFrame:
    if gate == "OFF":
        return t.iloc[0:0]
    return t[(t.strat == rule) & (t.window == w) & (t.gate == gate) & (t.k == k)]


def episode_cells(a: pd.DataFrame, w: str) -> list:
    out = []
    for lo, hi in EPI[w]:
        x = a[(a.sig_day >= lo) & (a.sig_day <= hi)]
        out.append({"episode": f"{lo}..{hi}", "trades": len(x), "mean_r": round(float(x.r.mean()), 3) if len(x) else None})
    return out


def book(t: pd.DataFrame, gates: dict[str, str], w: str, k: float) -> dict:
    parts = []
    for r in RULES:
        a = trades_of(t, r, w, gates[r], k)
        if len(a):
            parts.append(a)
    if not parts:
        return {"taken": 0, "return_pct": 0.0, "max_drawdown_pct": 0.0}
    b = pd.concat(parts, ignore_index=True).rename(columns={"strat": "strategy"})
    b = C.one_position_a_stock(b, RULES)
    res = C.account(b, 100_000_000, 100, "idx")
    res["rule_trades"] = len(b)
    res["mean_r"] = round(float(b.r.mean()), 3)
    return res


def main() -> None:
    t = pd.read_parquet(C.OUT / "hourly_trades.parquet")
    sel = json.load(open(C.OUT / "hourly_cells.json"))["selection"]
    gates_v = {r: sel[r]["gate"] for r in RULES}
    gates_u = {r: "all" for r in RULES}
    out = {"selection": sel, "rules": {}, "books": {}}
    for r in RULES:
        res = {}
        for w in ("K", "A"):
            for name, gate in (("unchanged", "all"), ("version", gates_v[r])):
                a1, a2 = trades_of(t, r, w, gate, 1.0), trades_of(t, r, w, gate, 2.0)
                s = C.summary(a1, YEARS[w], r2=a2["r"].to_numpy(float)) if len(a1) else {"trades": 0}
                s["episodes_bear"] = episode_cells(a1, w) if len(a1) else []
                s["mc"] = C.monte_carlo(a1) if len(a1) >= 2 else {}
                res[f"{w}_{name}"] = s
        out["rules"][r] = res
    for w in ("K", "A"):
        for k in (1.0, 2.0):
            out["books"][f"{w}_{int(k)}x"] = {"unchanged": book(t, gates_u, w, k), "gated": book(t, gates_v, w, k)}
    json.dump(out, open(C.OUT / "hourly_versions.json", "w"), indent=1, default=str)
    L = ["# Hourly versions beside the unchanged rules (1x unless said)", ""]
    for r in RULES:
        L.append(f"## {r}: gate {sel[r]['gate']}  {sel[r]['yaml_rule'] or ''}")
        L.append("| window | which | trades | /yr | win (BE) | mean R [2x] | PF | mean % | p5 | MC mean R p5/50/95 | MC maxDD@1% p5/50/95 | P(-5R first) |")
        L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
        for w in ("K", "A"):
            for name in ("unchanged", "version"):
                s = out["rules"][r][f"{w}_{name}"]
                if not s.get("trades"):
                    L.append(f"| {w} | {name} | 0 | | | | | | | | | |")
                    continue
                mc = s["mc"]
                L.append(f"| {w} | {name} | {s['trades']} | {s['per_year']} | {s['win']:.0%} ({s['be_win']:.0%}) | "
                         f"{s['mean_r']:+.3f} [{s.get('mean_r_2x', float('nan')):+.3f}] | {s['pf']} | {s['mean_pct']:+.2f} | "
                         f"{s['p5']:+.3f} | {mc.get('mean_r')} | {mc.get('max_dd')} | {mc.get('p_minus5_before_plus5')} |")
        L.append("")
    L += ["## The 8-rule book on the demo account (Rp 100 m, 1% risk, config/risk.yaml, one position a stock, 50 orders, median)",
          "| window / costs | version | rule trades | taken | return % | maxDD % | mean R | return p5..p95 |", "|---|---|---|---|---|---|---|---|"]
    for key, v in out["books"].items():
        for name in ("unchanged", "gated"):
            b = v[name]
            L.append(f"| {key} | {name} | {b.get('rule_trades', 0)} | {b.get('taken')} | {b.get('return_pct')} | {b.get('max_drawdown_pct')} | "
                     f"{b.get('mean_r')} | {b.get('return_p5')}..{b.get('return_p95')} |")
    (C.OUT / "hourly_versions.md").write_text("\n".join(L))
    print("ok")


if __name__ == "__main__":
    main()
