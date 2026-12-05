"""Basis search: everything reported beside the frozen finalist (validation only): full checks, parents' overlap,
the funding twin, Rassam's two extra versions, the same rules on the top 100, and the trade list. Output:
OUT/finalist_report.json.

  .venv/bin/python -I scripts/research/crypto_round7/basis/report_finalist.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checks as CK  # noqa: E402
import engine_run as ER  # noqa: E402
import lib  # noqa: E402
import overlap as OV  # noqa: E402
import sim  # noqa: E402
import variants as VA  # noqa: E402

SPEC = str(Path(__file__).resolve().parent / "finalists" / "basis-1.yaml")
V1 = {"side": "S", "fam": "P", "conds": [["bas_h", ">", 0.1], ["roc7", ">", 15.0], ["b_up50", "==", 0]],
      "x": {"m": 2.5, "tg": "rr2", "ts": 7, "mg": "pb", "xr": 0}, "uni": "top250"}


def main() -> None:
    P = sim.Panel()
    out = {"spec": SPEC, "version": V1}
    c = CK.full(P, V1)
    out["checks"] = {**c, "verdict": CK.verdict(c)}
    out["top100"] = CK.full(P, {**V1, "uni": "top100"}, draws=200)
    out["parents"] = OV.parents(SPEC, "top250")
    out["funding_twin"] = OV.funding_twin(P, V1)
    out["variants"] = VA.run(P, V1, "val")
    # validation trade list from the real engine (1x)
    _, va = ER.sets(ER.trades(SPEC), "top250")
    va = va[~va["x2"]].sort_values("entry_time")
    out["val_trades"] = [{"sym": s, "entry": str(e)[:10], "exit": str(x)[:10], "r": round(float(r), 3)}
                         for s, e, x, r in zip(va["symbol"], va["entry_time"], va["exit_time"], va["r"], strict=True)]
    tk, R, _ = CK.taken(P, V1)
    tv = CK.in_set(P, tk, "top250", "val")
    assert len(tv) == len(va) and np.allclose(np.sort(R[tv]), np.sort(va["r"].to_numpy()), atol=1e-9)
    out["fast_equals_engine"] = True
    (lib.OUT / "finalist_report.json").write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({k: out[k] for k in ("parents", "variants")}, default=str))
    print(json.dumps(out["funding_twin"], default=str)[:1500])
    v = out["checks"]["val"]
    print({k: v.get(k) for k in ("n", "r", "win", "be_win", "per_year", "t", "days", "pf", "r_wo3coins", "r_wo3months", "r_x2")},
          out["checks"]["random"], out["checks"]["verdict"]["failed"])
    t1 = out["top100"]
    print("top100", {k: t1["val"].get(k) for k in ("n", "r", "t", "years", "r_x2")}, t1["random"], CK.verdict(t1)["failed"])


if __name__ == "__main__":
    main()
