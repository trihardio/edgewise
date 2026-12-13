"""Round 14.5 A, PREREG deviation 2: path noise of the demo account. Every version's design and validation accounts
rerun with 50 random same-day entry orders; a trade's key = hash(seed, stock, rule, entry day), the same in every
version (paired). Writes out/noise.json, out/noise.md."""
from __future__ import annotations

import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import book as B  # noqa: E402

SEEDS = 50
VERSIONS = ["BASE", "W1-BEAR-OFF", "W1-BEAR-Q", "W1-ALL-OFF", "W1-ALL-Q", "G2", "G3-FAST", "G4-DD15", "G5-DD20",
            "G6-B50", "G7-B40", "X1", "X2", "R1", "R2", "R3", "D1", "E1", "E2", "E3"]


def key(seed: int, t: pd.DataFrame) -> np.ndarray:
    s = (str(seed) + "|" + t["sym"] + "|" + t["strategy"] + "|" + t["e"].astype(str)).to_numpy()
    return np.array([int(hashlib.blake2b(x.encode(), digest_size=6).hexdigest(), 16) for x in s])


def job(v: str) -> dict:
    B.build_specs()
    out = {}
    for k in (1.0, 2.0):
        t = B.book_trades(v, k)
        w = B.windows(t)
        for wn in ("design", "design_b", "validation"):
            wt = w[wn]
            rs = []
            for seed in range(SEEDS):
                x = wt.assign(_k=key(seed, wt)).sort_values(["e", "_k"], kind="stable").reset_index(drop=True)
                a = B.account(x, B.SPECS[v]["throttle"])
                rs.append((a["ret"], a["dd"]))
            out[f"{wn}|{k:g}x"] = rs
    return out


def main() -> None:
    with ProcessPoolExecutor(2) as ex:
        R = dict(zip(VERSIONS, ex.map(job, VERSIONS), strict=True))
    res, L = {}, ["# Path noise of the demo account (PREREG deviation 2)", "",
                  f"{SEEDS} random same-day orders, paired by trade. Return % median [5th-95th]; maxDD median; share of "
                  "orders beating BASE (same seed).", "",
                  "| version | val 1x | val 2x | val maxDD 1x | beats BASE val 1x / 2x | design 1x | design 2x | "
                  "beats BASE design 1x / 2x |", "|---|---|---|---|---|---|---|---|"]
    for v in VERSIONS:
        r = {}
        for c, rs in R[v].items():
            ret = np.array([a for a, _ in rs])
            dd = np.array([b for _, b in rs])
            base = np.array([a for a, _ in R["BASE"][c]])
            r[c] = {"med": round(float(np.median(ret)), 1), "p5": round(float(np.percentile(ret, 5)), 1),
                    "p95": round(float(np.percentile(ret, 95)), 1), "dd_med": round(float(np.median(dd)), 1),
                    "beats": round(float((ret > base).mean()), 2)}
        res[v] = r
        dk = "design_b" if v in ("G6-B50", "G7-B40") else "design"
        f = lambda c: f"{r[c]['med']:+.0f} [{r[c]['p5']:+.0f}, {r[c]['p95']:+.0f}]"  # noqa: E731
        L.append(f"| {v} | {f('validation|1x')} | {f('validation|2x')} | {r['validation|1x']['dd_med']:.1f} | "
                 f"{r['validation|1x']['beats']:.2f} / {r['validation|2x']['beats']:.2f} | {f(dk + '|1x')} | "
                 f"{f(dk + '|2x')} | {r[dk + '|1x']['beats']:.2f} / {r[dk + '|2x']['beats']:.2f} |")
    L += ["", "G6-B50 and G7-B40: design = 2008-03-18..2017 (breadth exists); BASE beats-share computed on the same window."]
    (B.OUT / "noise.json").write_text(json.dumps(res, indent=1))
    (B.OUT / "noise.md").write_text("\n".join(L))
    print("done")


if __name__ == "__main__":
    main()
