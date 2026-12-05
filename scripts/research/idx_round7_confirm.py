"""IDX round 7 follow-up (2026-12-05): the confirmed-trades rule as a real entry rule.

Rassam: "test the confirmed trades rule". Protocol: vault/30-Research/2026-12-05 IDX strategies round 7, trade
anatomy.md, section "Follow-up: the confirmed-trades rule". Version G of a parent = the parent's entry plus "one of
the other six strategies' whole entry was true on this stock on one of the last 20 sessions". The other strategies'
indicators are copied in under a prefix (c0_, c1_ ...), so the file is one spec the engine reads. G2 (the two 52-Week
strategies only, shown, not eligible) leaves the sibling out.

  run       builds G (and G2), runs parent and versions once, saves every trade to idx_round7_specs/confirm/all/,
            prints DESIGN-SET figures only (entries from 2018-01-01) and the keep verdict
  holdout   the one look of the named kept versions, 2015-2017 entries, from the saved trades

  .venv/bin/python scripts/research/idx_round7_confirm.py run
  .venv/bin/python scripts/research/idx_round7_confirm.py holdout idx-52w-high-hold-v8 [...]
"""
from __future__ import annotations

import json
import random
import re
import statistics as st
import sys
from datetime import UTC, datetime
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import idx_round6_harness as h6
import idx_round7_holdout as hold
from idx_round7_variants import PARENTS, YEARS, check_loads, sig_expr

from edgewise.backtest import batch

OUT = Path(__file__).resolve().parent / "idx_round7_specs" / "confirm"
SIBLINGS = {"idx-52w-high-hold-v8": "idx-52w-high-hold-alt-v3", "idx-52w-high-hold-alt-v3": "idx-52w-high-hold-v8"}
LOOKBACK = 20


def other(q: str, i: int) -> dict[str, str]:
    """Strategy q's indicators and whole entry, every indicator name prefixed so it cannot clash with the parent's."""
    d = yaml.safe_load((h6.ROOT / "strategies" / f"{q}.yaml").read_text())
    names = re.compile(r"\b(" + "|".join(sorted(map(re.escape, d["indicators"]), key=len, reverse=True)) + r")\b")

    def ren(e: object) -> str:
        return names.sub(lambda m: f"c{i}_{m.group(1)}", str(e))

    return {**{f"c{i}_{k}": ren(v) for k, v in d["indicators"].items()}, f"c{i}_sig": f"1 * ({ren(sig_expr(d))})"}


def build(stem: str, tag: str) -> Path:
    d = yaml.safe_load((h6.ROOT / "strategies" / f"{stem}.yaml").read_text())
    terms = []
    for i, q in enumerate(PARENTS):
        if q == stem or (tag == "G2" and q == SIBLINGS.get(stem)):
            continue
        d["indicators"].update(other(q, i))
        terms.append(f"highest(c{i}_sig, {LOOKBACK}) > 0")
    d["indicators"]["confirmed"] = " or ".join(terms)
    d["long"]["rules"].append("confirmed")
    d["name"] = f"{d['name']} [r7 {tag}]"
    path = OUT / f"{stem}--{tag}.yaml"
    path.write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True, width=200))
    return path


def orders(ts: list[dict], n: int = 200, seed: int = 7) -> tuple[list[float], list[float]]:
    """Demo return and drawdown over n reorderings of same-day entries (sorted)."""
    rng, syms, out = random.Random(seed), sorted({t["symbol"] for t in ts}), []
    for _ in range(n):
        m = dict(zip(syms, rng.sample(syms, len(syms)), strict=True))
        d = batch.demo_account([{**t, "symbol": m[t["symbol"]]} for t in ts], batch.IDX_EQUITY, 100, "idx") or {}
        out.append((d.get("return_pct", 0.0), abs(d.get("max_drawdown_pct", 0.0))))
    return sorted(x[0] for x in out), sorted(x[1] for x in out)


def design(ts: list[dict]) -> dict:
    d = [t for t in ts if not t["h"]]
    f = h6.figures(d)
    r, dd = orders(d)
    calm = [t for t in d if datetime.fromtimestamp(t["entry_time"], UTC).year not in (2021, 2025)]
    return {"trades": f["trades"], "per_year": round(f["trades"] / YEARS, 1), "win": f["win"], "exp_r": f["exp_r"], "pf": f["pf"],
            "robust": f["p05"] > 0 and f["no_top"] > 0, "demo_med": st.median(r), "demo_p25": r[50], "demo_p75": r[150],
            "dd_med": st.median(dd), "calm_med": st.median(orders(calm)[0])}


def fails(v: dict, p: dict) -> list[str]:
    out = []
    if v["demo_med"] < p["demo_p75"]:
        out.append("1 demo not above the parent's 75th percentile")
    if v["dd_med"] > 1.25 * p["dd_med"]:
        out.append("2 drawdown")
    if v["per_year"] < 0.6 * p["per_year"] or v["trades"] < 100:
        out.append("3 too few trades")
    if v["exp_r"] < 0.15 or v["pf"] < 1.3 or (p["robust"] and not v["robust"]):
        out.append("4 gates")
    if v["calm_med"] < p["calm_med"]:
        out.append("5 no gain without 2021 and 2025")
    return out


def line(tag: str, x: dict) -> str:
    return (f"  {tag:6} n {x['trades']:4} ({x['per_year']}/yr) win {x['win']}% exp {x['exp_r']:+.3f}R pf {x['pf']} | demo median {x['demo_med']:+.0f}% "
            f"[p25 {x['demo_p25']:+.0f}, p75 {x['demo_p75']:+.0f}] dd {x['dd_med']:.1f}% | without 2021, 2025: {x['calm_med']:+.0f}%")


def run() -> None:
    (OUT / "all").mkdir(parents=True, exist_ok=True)
    saved = {}
    for stem in PARENTS:
        res = {}
        for tag in ("P", "G", *(("G2",) if stem in SIBLINGS else ())):
            path = h6.ROOT / "strategies" / f"{stem}.yaml" if tag == "P" else build(stem, tag)
            check_loads(path)
            ts = h6.trades(str(path))
            (OUT / "all" / f"{stem}--{tag}.json").write_text(json.dumps(ts))
            res[tag] = design(ts)
        print(f"\n== {stem}", flush=True)
        for tag, x in res.items():
            why = "" if tag == "P" else ("   shown only" if tag == "G2" else "   " + ("KEPT" if not fails(x, res["P"]) else "no: " + "; ".join(fails(x, res["P"]))))
            print(line(tag, x) + why, flush=True)
        saved[stem] = res
        (OUT / "design.json").write_text(json.dumps(saved, indent=1))


def holdout(stems: list[str]) -> None:
    for stem in stems:
        print(f"\n== {stem} G")
        res = {}
        for tag in ("P", "G"):
            h = [t for t in json.loads((OUT / "all" / f"{stem}--{tag}.json").read_text()) if t["h"]]
            hold.show(f"2009-2017 {tag} (not used)", h)
            res[tag] = (h, [t for t in h if t["entry_time"] >= hold.CLEAN])
        (pm, pdd), (vm, vdd) = (hold.show(f"2015-2017 {tag}", res[tag][1]) for tag in ("P", "G"))
        n = len(res["G"][1])
        ok = n >= 30 and vm >= pm and abs(vdd) <= 1.25 * abs(pdd)
        print(f"  VERDICT: {n} trades, median demo {vm:+.1f}% vs parent {pm:+.1f}%, drawdown {vdd:.1f}% vs limit {1.25 * abs(pdd):.1f}% -> {'ADOPT' if ok else 'NOT ADOPTED'}")


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run()
    else:
        holdout(sys.argv[2:])
