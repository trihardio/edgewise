"""Round 12, part B for the IHSG: challengers admitted on 2010-2019, then described on the spent 2020+ period (look 3).

    .venv/bin/python scripts/research/brief_r12/ihsg.py fetch     driver history with the new inputs (research copy)
    .venv/bin/python scripts/research/brief_r12/ihsg.py sanity    flat bars, holes and spike-and-back days of the inputs
    .venv/bin/python scripts/research/brief_r12/ihsg.py design    Brier on 2010-2019 against the champion: admission
    .venv/bin/python scripts/research/brief_r12/ihsg.py spent     admitted challengers on 2020+ (look 3, no choice made)
    .venv/bin/python scripts/research/brief_r12/ihsg.py calib     reliability of the champion on 2010-2019
Rules: PREREG.md beside this file.
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binom

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "results" / "research" / "brief_r12"

from edgewise.brief import challengers as ch
from edgewise.brief import predict

predict.PRICES = OUT / "predict_daily_r12.parquet"  # never the live cache
DESIGN, TEST = ("2010-01-01", "2020-01-01"), "2020-01-01"
NEW = ["NICK.L", "ARLP", "ECB:USDIDR"]


def frame() -> pd.DataFrame:
    return predict.features(pd.read_parquet(predict.PRICES), predict.official_close())


def fetch() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    px = predict.download(refresh=True)
    for s in NEW:
        v = px[s].dropna()
        print(s, len(v), v.index[0].date(), v.index[-1].date())


def sanity() -> None:
    px = pd.read_parquet(predict.PRICES)
    rows = []
    for s in NEW + ["IDR=X"]:
        v = px[s].dropna()
        r = v.pct_change()
        spike = ((r.abs() > 0.02) & (r.shift(-1) * r < 0) & (r.shift(-1).abs() > 0.5 * r.abs())).groupby(v.index.year).sum()
        flat = (v.diff() == 0).groupby(v.index.year).mean()
        for y in sorted(set(v.index.year)):
            if 2008 <= y <= 2026:
                rows.append({"symbol": s, "year": y, "bars": int((v.index.year == y).sum()), "flat": round(float(flat.get(y, 0)), 3),
                             "spike_and_back": int(spike.get(y, 0))})
    t = pd.DataFrame(rows).pivot(index="year", columns="symbol", values=["flat", "spike_and_back"])
    print(t.to_string())
    ecb, yh = px["ECB:USDIDR"].dropna(), px["IDR=X"].dropna()
    both = pd.concat([ecb, yh], axis=1, keys=["ecb", "yahoo"]).dropna()
    gap = (both["yahoo"] / both["ecb"] - 1).abs()
    print(f"Yahoo IDR=X against the ECB rate on {len(both)} common days: median gap {gap.median() * 100:.2f}%, "
          f"days more than 2% apart {int((gap > 0.02).sum())}")


def _paired(a: pd.DataFrame, b: pd.DataFrame, since: str, until: str | None) -> pd.DataFrame:
    d = pd.DataFrame({"pa": a["p"], "pb": b["p"], "y": a["y"]}).dropna()
    d = d[(d["y"] != 0) & (d.index >= since)]
    return d[d.index < until] if until else d


def _brier(p: pd.Series, y: pd.Series) -> float:
    return float(((p - (y > 0)) ** 2).mean())


def design() -> None:
    f, res = frame(), []
    for when in ("evening", "morning"):
        champ = predict.walk_forward(f, when, "next", cols=predict.columns(f, when, "next", True))
        for name in ch.NAMES:
            d = _paired(champ, ch.walk_forward(f, name, when, "next", True), *DESIGN)
            up = d["y"] > 0
            r = {"when": when, "name": name, "n": len(d), "brier_champion": _brier(d["pa"], d["y"]),
                 "brier_challenger": _brier(d["pb"], d["y"]), "hit_champion": float(((d["pa"] > 0.5) == up).mean()),
                 "hit_challenger": float(((d["pb"] > 0.5) == up).mean())}
            r["admitted"] = r["brier_challenger"] <= r["brier_champion"]
            res.append(r)
            print(f"{when:<8}{name:<12} n={r['n']}  Brier {r['brier_champion']:.5f} -> {r['brier_challenger']:.5f} "
                  f"({r['brier_challenger'] - r['brier_champion']:+.5f})  hit {r['hit_champion']:.4f} -> {r['hit_challenger']:.4f}  "
                  f"admitted {r['admitted']}", flush=True)
    (OUT / "ihsg_design.json").write_text(json.dumps(res, indent=1))


def mcnemar(a_right: pd.Series, b_right: pd.Series) -> dict:
    """Exact one-sided McNemar: b (challenger) right where a (champion) is wrong, against the reverse."""
    gain, loss = int((b_right & ~a_right).sum()), int((a_right & ~b_right).sum())
    return {"b_right_a_wrong": gain, "a_right_b_wrong": loss,
            "p_one_sided": float(binom.sf(gain - 1, gain + loss, 0.5)) if gain + loss else 1.0}


def spent() -> None:
    f, adm = frame(), json.loads((OUT / "ihsg_design.json").read_text())
    out = []
    for when in ("evening", "morning"):
        champ = predict.walk_forward(f, when, "next", cols=predict.columns(f, when, "next", True))
        for r in adm:
            if r["when"] != when or not r["admitted"]:
                continue
            d = _paired(champ, ch.walk_forward(f, r["name"], when, "next", True), TEST, None)
            up = d["y"] > 0
            a, b = (d["pa"] > 0.5) == up, (d["pb"] > 0.5) == up
            m = mcnemar(a, b)
            row = {"when": when, "name": r["name"], "n": len(d), "from": str(d.index[0].date()), "to": str(d.index[-1].date()),
                   "hit_champion": float(a.mean()), "hit_challenger": float(b.mean()), "always_up": float(up.mean()),
                   **m, "looks": 3, "p_times_looks": min(1.0, 3 * m["p_one_sided"]),
                   "label": "look 3 of 2020 onward, spent: a description, never an edge"}
            out.append(row)
            print(f"{when:<8}{r['name']:<12} n={row['n']}  hit {row['hit_champion']:.4f} -> {row['hit_challenger']:.4f}  "
                  f"(always up {row['always_up']:.4f})  +{m['b_right_a_wrong']}/-{m['a_right_b_wrong']}  p {m['p_one_sided']:.3f}, x3 {row['p_times_looks']:.3f}")
    (OUT / "ihsg_spent.json").write_text(json.dumps(out, indent=1))


def calib() -> None:
    """Reliability of the champion's chance on 2010-2019 (design years)."""
    f, out = frame(), {}
    for when in ("evening", "morning"):
        wf = predict.walk_forward(f, when, "next", cols=predict.columns(f, when, "next", True)).dropna()
        d = wf[(wf["y"] != 0) & (wf.index >= DESIGN[0]) & (wf.index < DESIGN[1])]
        out[when] = reliability(d["p"].to_numpy(), (d["y"] > 0).to_numpy(float))
        print(when, f"n={len(d)} ECE {out[when]['ece'] * 100:.2f}pt  worst bin (100+ rows) {out[when]['worst'] * 100:.2f}pt  "
              f"temperature a={out[when]['a']:.3f}  off={out[when]['off']}")
        for b in out[when]["bins"]:
            print(f"    {b['lo']:.1f}-{b['hi']:.1f}  n={b['n']:<5} mean p {b['p']:.3f}  up {b['up']:.3f}")
    (OUT / "ihsg_calib.json").write_text(json.dumps(out, indent=1))


def reliability(p: np.ndarray, up: np.ndarray, bins: int = 10) -> dict:
    """10 equal-width bins; ECE; the symmetric temperature a (p' = sigmoid(a logit p)) that minimises log loss."""
    from scipy.optimize import minimize_scalar

    edges = np.linspace(0, 1, bins + 1)
    rows, ece, worst = [], 0.0, 0.0
    for lo, hi in itertools.pairwise(edges):
        m = (p >= lo) & (p < hi) if hi < 1 else (p >= lo)
        if not m.any():
            continue
        gap = abs(p[m].mean() - up[m].mean())
        ece += m.mean() * gap
        if m.sum() >= 100:
            worst = max(worst, gap)
        rows.append({"lo": float(lo), "hi": float(hi), "n": int(m.sum()), "p": float(p[m].mean()), "up": float(up[m].mean())})
    lg = np.log(np.clip(p, 1e-6, 1 - 1e-6) / np.clip(1 - p, 1e-6, 1))

    def loss(a: float) -> float:
        q = 1 / (1 + np.exp(-a * lg))
        return float(-np.mean(up * np.log(q) + (1 - up) * np.log(1 - q)))

    a = float(minimize_scalar(loss, bounds=(0.2, 5.0), method="bounded").x)
    return {"bins": rows, "ece": float(ece), "worst": float(worst), "a": a, "off": bool(ece > 0.02 or worst > 0.05), "n": len(p)}


if __name__ == "__main__" and sys.argv[1] != "store":
    {"fetch": fetch, "sanity": sanity, "design": design, "spent": spent, "calib": calib}[sys.argv[1]]()


def store() -> None:
    """Design and spent-period figures of each challenger into config/brief_challengers.json, for the brief to show
    beside the live record (labelled: design = admission, spent = look 3, never an edge)."""
    path = ROOT / "config" / "brief_challengers.json"
    cfg = json.loads(path.read_text()) if path.exists() else {}
    des, sp = json.loads((OUT / "ihsg_design.json").read_text()), json.loads((OUT / "ihsg_spent.json").read_text())
    for when, fam in (("evening", "ihsg_1630"), ("morning", "ihsg_0845")):
        cfg[fam] = {r["name"]: {"admitted": r["admitted"], "design": {k: r[k] for k in ("n", "brier_champion", "brier_challenger",
                                                                                     "hit_champion", "hit_challenger")},
                                "spent": next(({k: s[k] for k in ("n", "from", "to", "hit_champion", "hit_challenger", "always_up",
                                                                  "p_one_sided", "looks", "p_times_looks", "label")}
                                               for s in sp if s["when"] == when and s["name"] == r["name"]), None)}
                    for r in des if r["when"] == when}
    path.write_text(json.dumps(cfg, indent=1, default=float))
    print(path, list(cfg))


if __name__ == "__main__" and sys.argv[1] == "store":
    store()
