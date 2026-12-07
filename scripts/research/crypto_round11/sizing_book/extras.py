"""Runs added AFTER the pre-declared results were read (labelled so in the report; not used by the pre-declared rule):
  1. the book at the sizes the paper bot uses today (LDS up to 1%, DNS up to 0.5%) and at LDS 1% + DNS 0.25%;
  2. DNS alone at 0.25% (no pre-declared size passed for DNS);
  3. a second way to halve the edge: every winning trade's path times k (losers unchanged), k set so the mean halves,
     because a constant shift makes every DNS loser bigger, which is not the only way that edge could fade.

  .venv/bin/python -I scripts/research/crypto_round11/sizing_book/extras.py     # adds "after_the_results" to results.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze as A  # noqa: E402
import lib  # noqa: E402


def win_k(tr, half: float = 0.5) -> dict:
    out = {}
    for rule, g in tr.groupby("rule"):
        w, lo = g.loc[g["r"] > 0, "r"].sum(), g.loc[g["r"] <= 0, "r"].sum()
        out[rule] = float((half * (w + lo) - lo) / w)
    return out


def run(tr, a, b, sizes: dict) -> dict:
    days = A.grid(tr, a, b)
    acc = lib.stats(lib.account(tr, days, 0.0, size_by_rule=sizes))
    f = {k: v / 100 for k, v in sizes.items()}
    means = tr.groupby("rule")["r"].mean().to_dict()
    mc = {}
    for label, k in (("edge", 1.0), ("edge_half", 0.5), ("edge_zero", 0.0)):
        mc[label] = A.mc_figures(A.mc_block(A.bundles(tr, a, b, f, True, {r: -(1 - k) * m for r, m in means.items()})))
    kw = win_k(tr)
    mc["edge_half_by_shrinking_winners"] = A.mc_figures(A.mc_block(A.bundles(tr, a, b, f, True, {}, scale_wins=kw)))
    mc["winner_scale_k"] = {r: round(v, 3) for r, v in kw.items()}
    return {"sizes_pct": sizes, "account": acc, "mc_block": mc}


def main() -> None:
    T = A.load()
    S = A.samples(T)
    out = {}
    for name in ("Book holdout", "Book design"):
        tr, a, b = S[name]
        out[name] = {"current bot sizes (LDS 1%, DNS 0.5%)": run(tr, a, b, {"LDS": 1.0, "DNS": 0.5}),
                     "LDS 1%, DNS 0.25%": run(tr, a, b, {"LDS": 1.0, "DNS": 0.25})}
    for name in ("DNS holdout", "DNS design"):
        tr, a, b = S[name]
        out[name] = {"DNS 0.25%": run(tr, a, b, {"DNS": 0.25}), "DNS 0.5%": run(tr, a, b, {"DNS": 0.5})}
    for name in ("LDS holdout", "LDS design"):
        tr, a, b = S[name]
        out[name] = {"LDS 1%": run(tr, a, b, {"LDS": 1.0}), "LDS 1.5%": run(tr, a, b, {"LDS": 1.5})}
    res = json.loads((lib.OUT / "results.json").read_text())
    res["after_the_results"] = out
    (lib.OUT / "results.json").write_text(json.dumps(res, indent=1, default=str))
    for n, v in out.items():
        for c, x in v.items():
            m = x["mc_block"]
            print(f"{n[:12]:12} {c[:34]:34} acc cagr {x['account']['cagr_pct']:6.1f} dd {x['account']['max_dd_pct']:6.1f} | "
                  f"edge yr {m['edge']['yearly_median_pct']:6.1f} dd95 {m['edge']['dd95_pct']:5.1f} | half yr {m['edge_half']['yearly_median_pct']:5.1f} "
                  f"dd95 {m['edge_half']['dd95_pct']:5.1f} p25 {m['edge_half']['p_dd25_pct']:5.1f} | halfW dd95 {m['edge_half_by_shrinking_winners']['dd95_pct']:5.1f} "
                  f"| zero dd95 {m['edge_zero']['dd95_pct']:5.1f}")


if __name__ == "__main__":
    np.seterr(all="raise")
    main()
