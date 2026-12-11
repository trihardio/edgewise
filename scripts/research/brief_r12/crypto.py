"""Round 12, part B for crypto: the DVOL challengers. Rules: PREREG.md beside this file.

    .venv/bin/python scripts/research/brief_r12/crypto.py fetch            DVOL 1h and 1D history (cached)
    .venv/bin/python scripts/research/brief_r12/crypto.py design hourly    admission on 2021-04 to 2023-12, h = 1
    .venv/bin/python scripts/research/brief_r12/crypto.py design daily     admission on 2021-04 to 2023-12
    .venv/bin/python scripts/research/brief_r12/crypto.py fit <hourly|daily>  the admitted models on all data, for the app
One heavy step at a time (about 1 GB each).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "crypto_daily"))
ROOT = HERE.parents[2]
OUT = ROOT / "data" / "results" / "research" / "brief_r12"
CONFIG = ROOT / "config" / "brief_challengers.json"

from edgewise.brief import challengers as ch
from edgewise.brief.predict import _fit, _z

START = pd.Timestamp("2021-04-01", tz="UTC")  # the first full quarter with DVOL (from 2021-03-24)
RIDGES = {"hourly": (0.01, 0.1, 1.0), "daily": (0.1, 1.0, 10.0)}


def fetch() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    end = pd.Timestamp("2026-12-01", tz="UTC")
    for res, name in (("3600", "dvol_1h"), ("1D", "dvol_1d")):
        s = ch.dvol(pd.Timestamp("2021-03-01", tz="UTC"), end, res)
        s.to_frame("dvol").to_parquet(OUT / f"{name}.parquet")
        gaps = s.index.to_series().diff().value_counts().head(3).to_dict()
        print(name, len(s), s.index[0], s.index[-1], "steps", {str(k): v for k, v in gaps.items()}, "min", s.min(), "max", s.max())


def data(kind: str, end: pd.Timestamp) -> dict:
    """{side: (features with DVOL, champion columns, DVOL columns, outcomes)}."""
    dv = pd.read_parquet(OUT / ("dvol_1h.parquet" if kind == "hourly" else "dvol_1d.parquet"))["dvol"]
    if kind == "hourly":
        import crypto_hourly_study as hs

        built, out = hs.build(end), {}
        btc_r = built["btc"][2]["r0"]
        extra = ch.dvol_hourly(dv, btc_r)
        for side, (x, groups, y) in built.items():
            cols = list(dict.fromkeys(c for v in groups.values() for c in v))
            out[side] = (x.join(extra), cols, list(extra), y.rename(columns={"y1": "y"}), hs)
        return out
    import study as ds

    built, out = ds.build(end), {}
    btc_r = built["btc"][2]["r0"]
    extra = ch.dvol_daily(dv, btc_r)
    for side, (x, groups, y) in built.items():
        cols = list(dict.fromkeys(c for v in groups.values() for c in v))
        out[side] = (x.join(extra), cols, list(extra), y, ds)
    return out


def design(kind: str) -> None:
    import crypto_hourly_study as hs

    end = pd.Timestamp("2024-01-01", tz="UTC")
    res = []
    for side, (x, cols, extra, y, mod) in data(kind, end).items():
        for ridge in RIDGES[kind]:
            row = {"side": side, "ridge": ridge}
            for name, use in (("without", cols), ("with_dvol", cols + extra)):
                if kind == "hourly":
                    wf = mod.walk(x, y["y"], 1, use, "logit", ridge, START, end)
                else:
                    wf = mod.walk(x, y["y"], use, "logit", ridge, START, end)
                s = hs.score(wf, y["r0"])
                row[name] = {k: s[k] for k in ("n", "ll_gain_e4", "ll_ci_e4", "hit", "best_rule", "best_rule_hit", "edge")}
            res.append(row)
            a, b = row["without"], row["with_dvol"]
            print(f"{kind} {side:<5} ridge {ridge:<5} n={b['n']}  log-loss gain e-4: without {a['ll_gain_e4']:+.2f}  with DVOL "
                  f"{b['ll_gain_e4']:+.2f} {np.round(b['ll_ci_e4'], 2)}  hit {a['hit']:.4f} -> {b['hit']:.4f}  "
                  f"(best simple rule {b['best_rule']} {b['best_rule_hit']:.4f})", flush=True)
    picks = {}
    for side in sorted({r["side"] for r in res}):
        rs = [r for r in res if r["side"] == side]
        best = max(rs, key=lambda r: r["with_dvol"]["ll_gain_e4"])
        ok = best["with_dvol"]["ll_gain_e4"] >= best["without"]["ll_gain_e4"] and best["with_dvol"]["ll_gain_e4"] > 0
        picks[side] = {"ridge": best["ridge"], "admitted": bool(ok), "design": best}
        print(f"{kind} {side}: ridge {best['ridge']} admitted {ok}")
    (OUT / f"crypto_design_{kind}.json").write_text(json.dumps({"rows": res, "picks": picks}, indent=1, default=float))


def fit(kind: str) -> None:
    """The admitted challengers fitted on every row with an outcome, stored as plain numbers (as the champion's fit)."""
    picks = json.loads((OUT / f"crypto_design_{kind}.json").read_text())["picks"]
    if kind == "hourly":
        import crypto_perp_data as perp
        end = perp.END
    else:
        import study as ds
        end = ds.TEST_END
    cfg = json.loads(CONFIG.read_text()) if CONFIG.exists() else {}
    fam = cfg.setdefault("crypto_1h" if kind == "hourly" else "crypto_1d", {})
    for side, (x, cols, extra, y, _) in data(kind, end).items():
        pk = picks[side]
        if not pk["admitted"]:
            fam[side] = {"admitted": False, "design": pk["design"]}
            continue
        use = cols + extra
        xa, ya = x[use].to_numpy(float), y["y"].to_numpy(float)
        ok = np.isfinite(ya) & (ya != 0) & np.isfinite(xa[:, 0])
        mu, sd = np.nanmean(xa[ok], axis=0), np.nanstd(xa[ok], axis=0)
        sd[~(sd > 0)] = 1.0
        w = _fit(_z(xa[ok], mu, sd), (ya[ok] > 0).astype(float), pk["ridge"])
        fam[side] = {"admitted": True, "name": "dvol", "cols": use, "mu": mu.tolist(), "sd": sd.tolist(), "w": w.tolist(),
                     "ridge": pk["ridge"], "rows": int(ok.sum()), "trained_to": str(x.index[ok][-1]), "design": pk["design"]}
        print(kind, side, "fitted on", int(ok.sum()), "rows to", x.index[ok][-1])
    CONFIG.write_text(json.dumps(cfg, indent=1, default=float))


if __name__ == "__main__":
    step = sys.argv[1]
    fetch() if step == "fetch" else {"design": design, "fit": fit}[step](sys.argv[2])
