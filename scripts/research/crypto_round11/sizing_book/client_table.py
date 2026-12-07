"""Two client figures the block Monte Carlo summary did not keep: the chance of a losing quarter (13-week stretch) and
the chance of sitting 25% below the starting balance at any close. Same paths as analyze.py / extras.py (same seed and
calls), so the other columns of the client table match results.json. Adds results.json["client_table"].

  .venv/bin/python -I scripts/research/crypto_round11/sizing_book/client_table.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze as A  # noqa: E402
import lib  # noqa: E402


def quarter_figures(eq: np.ndarray) -> dict:
    q = eq[:, ::91]                                   # closes at day 0, 91, 182, ... (13-week quarters)
    lose = q[:, 1:] < q[:, :-1]
    return {**A.mc_figures(eq), "p_losing_quarter_pct": round(float(100 * lose.mean()), 1),
            "p_any_losing_quarter_in_2y_pct": round(float(100 * lose.any(axis=1).mean()), 1)}


def selftest() -> None:
    eq = np.array([np.linspace(1, 2, 729), np.r_[np.linspace(1, 0.7, 92), np.linspace(0.7, 1.5, 637)]])
    f = quarter_figures(eq)
    assert f["p_losing_quarter_pct"] == round(100 * 1 / 16, 1) and f["p_any_losing_quarter_in_2y_pct"] == 50.0, f
    assert f["p_touch_75pct_of_start"] == 50.0, f


def main() -> None:
    selftest()
    T = A.load()
    S = A.samples(T)
    out = {}
    tr, a, b = S["LDS holdout"]
    m = tr.groupby("rule")["r"].mean().to_dict()
    for label, k in (("edge", 1.0), ("edge_half", 0.5)):
        shift = {r: -(1 - k) * v for r, v in m.items()}
        out.setdefault("LDS holdout", {})[label] = {str(f): quarter_figures(A.mc_block(A.bundles(tr, a, b, f / 100, True, shift)))
                                                    for f in lib.SIZES}
    tr, a, b = S["Book holdout"]
    m = tr.groupby("rule")["r"].mean().to_dict()
    for name, sz in (("current bot sizes (LDS 1%, DNS 0.5%)", {"LDS": 0.01, "DNS": 0.005}), ("LDS 1%, DNS 0.25%", {"LDS": 0.01, "DNS": 0.0025})):
        for label, k in (("edge", 1.0), ("edge_half", 0.5)):
            shift = {r: -(1 - k) * v for r, v in m.items()}
            out.setdefault(name, {})[label] = quarter_figures(A.mc_block(A.bundles(tr, a, b, sz, True, shift)))
    res = json.loads((lib.OUT / "results.json").read_text())
    for f in lib.SIZES:                                # same paths as analyze.py: the shared columns must agree
        for label in ("edge", "edge_half"):
            old, new = res["samples"]["LDS holdout"]["mc_block"][label][str(f)], out["LDS holdout"][label][str(f)]
            assert old["dd95_pct"] == new["dd95_pct"] and old["yearly_median_pct"] == new["yearly_median_pct"], (f, label)
    for name in ("current bot sizes (LDS 1%, DNS 0.5%)", "LDS 1%, DNS 0.25%"):
        old = res["after_the_results"]["Book holdout"][name]["mc_block"]["edge_half"]
        assert old["dd95_pct"] == out[name]["edge_half"]["dd95_pct"], name
    res["client_table"] = out
    (lib.OUT / "results.json").write_text(json.dumps(res, indent=1, default=str))
    for f in lib.SIZES:
        e, h = out["LDS holdout"]["edge"][str(f)], out["LDS holdout"]["edge_half"][str(f)]
        print(f, e["p_losing_quarter_pct"], e["p_touch_75pct_of_start"], h["p_losing_quarter_pct"], h["p_touch_75pct_of_start"])
    for name in ("current bot sizes (LDS 1%, DNS 0.5%)", "LDS 1%, DNS 0.25%"):
        print(name, out[name]["edge"]["p_losing_quarter_pct"], out[name]["edge_half"]["p_losing_quarter_pct"])


if __name__ == "__main__":
    main()
