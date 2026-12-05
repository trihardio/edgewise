"""ICT search, round 6: random + local search on TRAINING only (entries 2020-01-01 .. 2022-06-30), point-in-time top-10 perps.

  .venv/bin/python -I scripts/research/crypto_round6/ict/search.py random --n 4000 --seed 1 --tf 1h
  .venv/bin/python -I scripts/research/crypto_round6/ict/search.py local  --from random-1h-1 --top 40 --rounds 2

Every version tried is one line of data/results/research/crypto_round6/ict/versions-<phase>.jsonl (failures included).
Validation and the holdout are never touched here.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402
import data as D  # noqa: E402
import versions as V  # noqa: E402

TREND = ["e200>0", "e50>0", "e200_slope>0", "btc_e200>0", "btc_d50>0", "btc_d200>0", "btc_rsi>=50", "btc_roc>0"]
ANTI = ["e200<0", "e50<0", "btc_d200<0", "btc_d50<0", "btc_roc<0", "btc_rsi<=50"]
FLOW = ["taker3>=0.5", "taker3>=0.52", "taker3<=0.5", "taker3<=0.48", "taker1>=0.5", "taker1<=0.5", "taker6>=0.5", "taker6<=0.5"]
ZONE = ["disc", "rpos50<=0.3", "rpos50<=0.5", "rpos100<=0.3", "rpos100<=0.5", "fib_up>=0.382", "fib_up>=0.5", "fib_up>=0.618"]
MOM = ["rsi14<=30", "rsi14<=40", "rsi14<=50", "rsi14>=50"]
SES = ["ses_london", "ses_ny_am", "ses_ny_pm", "ses_asia", "ses_london|ses_ny_am", "ses_ny_am|ses_ny_pm", "ses_silver_bullet_am"]
PARENT_CONF = ["disc", "fib_up>=0.5", "ses_london|ses_ny_am", "e200>0"]
MANAGE = {
    None: None,
    "be": {"breakeven_at_r": 1},
    "half": {"breakeven_at_r": 1, "partials": [{"at_r": 1, "pct": 50}]},
    "thirds": {"breakeven_at_r": 1, "partials": [{"at_r": 1, "pct": 33}, {"at_r": 2, "pct": 33}], "lock": [{"at_r": 2, "to_r": 1}]},
    "slplus": {"lock": [{"at_r": 1, "to_r": 0.25}, {"at_r": 2, "to_r": 1}, {"at_r": 3, "to_r": 2}]},
    "runner": {"partials": [{"at_r": 1.5, "pct": 30}], "lock": [{"at_r": 1.5, "to_r": 0.25}, {"at_r": 3, "to_r": 1.5}]},
    "near": {"partials": [{"at_r": 0.5, "pct": 50}], "lock": [{"at_r": 1, "to_r": 0.25}]},
    "nearbe": {"partials": [{"at_r": 0.5, "pct": 50}], "breakeven_at_r": 0.75, "lock": [{"at_r": 1.25, "to_r": 0.5}]},
}
TSTOP = {"1h": [12, 24, 48, 96, 168, 360], "4h": [6, 12, 24, 48, 90]}   # bars; the app caps an intraday hold at 15 days
FAMS = ["parent", "plain", "htf", "flow", "session", "zone", "vol"]
OUTDIR = core.OUT


def vid(v: dict) -> str:
    return hashlib.sha1(json.dumps(v, sort_keys=True).encode()).hexdigest()[:12]


def _pick(rng, xs, k=1):
    return [xs[i] for i in rng.choice(len(xs), size=min(k, len(xs)), replace=False)]


def sample(rng: np.random.Generator, tf: str, fam: str, side: str, u: str = "top10") -> dict:
    sc = 1.0 if tf == "1h" else 2.0
    v: dict = {"tf": tf, "side": side, "fam": fam}
    if u != "top10":
        v["u"] = u
    if fam == "parent":
        v["sweep"] = {"flags": ["swl3"], "lb": int(rng.choice([6, 12, 24]))}
        v["cisd"] = {"flags": ["cb2"], "lb": int(rng.choice([3, 6, 12]))}
        v["poi"] = ["ob_bull", "fvg_bull", "dem"]
        v["conf"], v["min_conf"], v["filters"] = PARENT_CONF, int(rng.choice([0, 1, 2, 3])), []
    else:
        sw = [["swl3"], ["swl2"], ["swl5"], ["swl3", "sw_pdl"], ["sw_pdl"], ["swl2", "swl3", "swl5"]]
        v["sweep"] = {"flags": sw[rng.integers(len(sw))], "lb": int(rng.choice([3, 6, 12, 24, 48]))} if rng.random() > 0.15 else None
        v["cisd"] = {"flags": [f"cb{rng.choice([1, 2, 3])}"], "lb": int(rng.choice([2, 3, 6, 12, 24]))} if rng.random() > 0.25 else None
        poi = _pick(rng, ["ob_bull", "fvg_bull", "dem"], int(rng.integers(1, 4)))
        v["poi"] = poi if rng.random() > 0.25 else None
        v["poi_lb"] = int(rng.choice([0, 3, 6])) if v["poi"] else 0
        pool = ZONE + MOM + SES + ["e200>0"]
        conf = _pick(rng, pool, int(rng.integers(0, 5)))
        v["conf"], v["min_conf"] = conf, (int(rng.integers(1, len(conf) + 1)) if conf else 1)
        flt: list[str] = []
        force = {"htf": TREND + ANTI, "flow": FLOW, "session": SES, "zone": ZONE,
                 "vol": [f"rvol>={x}" for x in (1, 1.5, 2)] + [f"rvol<={x}" for x in (0.7, 1)] +
                        [f"atrp>={0.8 * sc:g}", f"atrp<={0.8 * sc:g}", f"atrp>={1.2 * sc:g}", f"atrp<={1.2 * sc:g}"]}.get(fam)
        if force:
            flt += _pick(rng, force, 1)
        extra = int(rng.choice([0, 0, 1, 2]))
        flt += _pick(rng, TREND + ANTI + FLOW + MOM, extra)
        v["filters"] = list(dict.fromkeys(flt))
        if not (v["sweep"] or v["cisd"] or v["poi"]):   # a version needs at least one ICT component
            v["sweep"] = {"flags": ["swl3"], "lb": 12}
    kind = rng.choice(["swept", "swept", "nbar", "atr"])
    if kind == "swept":
        v["stop"] = {"kind": "swept", "L": int(rng.choice([6, 12, 24, 48])), "k": float(rng.choice([0.1, 0.3, 0.6]))}
    elif kind == "nbar":
        v["stop"] = {"kind": "nbar", "L": int(rng.choice([4, 6])), "k": 0.1}
    else:
        v["stop"] = {"kind": "atr", "m": float(rng.choice([1, 1.5, 2, 3, 4]))}
    v["rr"] = float(rng.choice([1.5, 2, 2.5, 3, 4]))
    v["tstop"] = int(rng.choice(TSTOP[tf]))
    mg = [None, "be", "half", "thirds", "slplus", "runner", "near", "nearbe"][int(rng.integers(8))]
    v["manage_name"], v["manage"] = mg, MANAGE[mg]
    return v


def train_universe(v: dict | None = None) -> dict[str, set[str]]:
    return D.universe((v or {}).get("u", "top10"))


def metrics(t: pd.DataFrame) -> dict:
    if t.empty:
        return {"n": 0}
    r = t["r"].to_numpy()
    tday, nd = core.day_t(t)
    yr = t["entry_time"].dt.year
    maj = t["symbol"].isin(["BTCUSDT", "ETHUSDT"])
    w, l = r[r > 0].sum(), -r[r < 0].sum()
    return {"n": int(len(r)), "days": nd, "mean_r": round(float(r.mean()), 4), "win": round(float((r > 0).mean()), 4),
            "pf": round(float(w / l), 3) if l > 0 else None, "t_day": round(tday, 2), "t_cl": round(core.cluster_t(t), 2),
            "avg_win": round(float(r[r > 0].mean()), 3) if (r > 0).any() else 0.0,
            "avg_loss": round(float(r[r <= 0].mean()), 3) if (r <= 0).any() else 0.0,
            "yr": {int(y): [int((yr == y).sum()), round(float(r[(yr == y).to_numpy()].mean()), 4)] for y in sorted(yr.unique())},
            "maj": [int(maj.sum()), round(float(r[maj.to_numpy()].mean()), 4) if maj.any() else None],
            "alt": [int((~maj).sum()), round(float(r[(~maj).to_numpy()].mean()), 4) if (~maj).any() else None],
            "stop_pct": round(100 * float(np.median(np.abs(t["entry"] - t["stop"]) / t["entry"])), 3),
            "stop_hit": round(float(t["reason"].isin(["stop", "stop_gap"]).mean()), 3)}


def work(v: dict) -> dict:
    t0 = time.time()
    try:
        t = V.trades(v, train_universe(v), D.START, D.TRAIN_END)
        m = metrics(t)
    except Exception as e:   # noqa: BLE001 - a failing version is logged, not hidden
        m = {"n": -1, "error": f"{type(e).__name__}: {e}"[:200]}
    m["sec"] = round(time.time() - t0, 2)
    return {"id": vid(v), "v": v, "m": m}


def run_batch(vs: list[dict], phase: str, workers: int = 2) -> list[dict]:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    f = OUTDIR / f"versions-{phase}.jsonl"
    out = []
    t0 = time.time()
    with Pool(workers) as pool, f.open("a") as fh:
        for i, r in enumerate(pool.imap_unordered(work, vs, chunksize=4), 1):
            r["phase"] = phase
            fh.write(json.dumps(r) + "\n")
            out.append(r)
            if i % 250 == 0:
                fh.flush()
                print(f"{phase}: {i}/{len(vs)} {time.time() - t0:.0f}s", flush=True)
    return out


def neighbours(v: dict) -> list[dict]:
    """One-step moves of a version (the local search and the finalist's parameter-nearby check)."""
    out = []

    def mod(**kw):
        w = json.loads(json.dumps(v))
        for k, x in kw.items():
            w[k] = x
        out.append(w)

    tf = v["tf"]
    steps = lambda xs, cur: [xs[i] for i in (xs.index(cur) - 1, xs.index(cur) + 1) if cur in xs and 0 <= i < len(xs)]  # noqa: E731
    for x in steps([1.5, 2, 2.5, 3, 4], v["rr"]):
        mod(rr=x)
    for x in steps(TSTOP[tf], v["tstop"]):
        mod(tstop=x)
    s = v["stop"]
    if s["kind"] == "atr":
        for x in steps([1, 1.5, 2, 3, 4], s["m"]):
            mod(stop={**s, "m": x})
    elif s["kind"] == "swept":
        for x in steps([6, 12, 24, 48], s["L"]):
            mod(stop={**s, "L": x})
        for x in steps([0.1, 0.3, 0.6], s["k"]):
            mod(stop={**s, "k": x})
    for key, grid in (("sweep", [3, 6, 12, 24, 48]), ("cisd", [2, 3, 6, 12, 24])):
        if v.get(key):
            for x in steps(grid, v[key]["lb"]):
                mod(**{key: {**v[key], "lb": x}})
    if v.get("conf"):
        for x in (v["min_conf"] - 1, v["min_conf"] + 1):
            if 1 <= x <= len(v["conf"]):
                mod(min_conf=x)
    order = [None, "be", "half", "thirds", "slplus", "runner", "near", "nearbe"]
    for x in order:
        if x != v.get("manage_name"):
            mod(manage_name=x, manage=MANAGE[x])
    for i, a in enumerate(v.get("filters") or []):   # drop one filter
        mod(filters=[b for j, b in enumerate(v["filters"]) if j != i])
    return out


def cmd_random(a) -> None:
    rng_all = np.random.default_rng(a.seed)
    vs = []
    for i in range(a.n):
        rng = np.random.default_rng([a.seed, i])
        fam = FAMS[int(rng_all.integers(len(FAMS)))]
        side = ["long", "short"][int(rng_all.integers(2))]
        vs.append(sample(rng, a.tf, fam, side, a.u))
    run_batch(vs, f"random-{a.tf}-{a.seed}" + ("" if a.u == "top10" else f"-{a.u}"))


def load_phase(name: str) -> list[dict]:
    f = OUTDIR / f"versions-{name}.jsonl"
    return [json.loads(x) for x in f.read_text().splitlines() if x.strip()]


def score(m: dict) -> float:
    """Training ranking: t of the mean R by entry day, needs 150 trades and 100 entry days."""
    if m.get("n", 0) < 150 or m.get("days", 0) < 100:
        return -9.0
    return m.get("t_cl", m["t_day"] if m["mean_r"] > 0 else -5.0)


def pick_best(rows: list[dict], top: int) -> list[dict]:
    """The training rule (select_train.passes), then the t of the pooled mean R clustered by entry day; half from each bar size.
    Rows written before `t_cl` existed are re-run once to get it."""
    import select_train as ST  # noqa: PLC0415
    cands = [r for r in rows if r["m"].get("n", 0) >= 120 and r["m"].get("days", 0) >= 80 and ST.passes(r["m"])]
    fixed = []
    for r in cands:
        if "t_cl" not in r["m"]:
            r = {**work(r["v"]), "phase": r.get("phase")}
        fixed.append(r)
    out = []
    for tf in ("1h", "4h"):
        out += sorted([r for r in fixed if r["v"]["tf"] == tf], key=lambda r: -r["m"]["t_cl"])[: top // 2]
    return out


def cmd_local(a) -> None:
    rows = [r for p in a.src for r in load_phase(p)]
    seen = {r["id"] for r in ST_all()}
    best = pick_best(rows, a.top)
    for rnd in range(a.rounds):
        vs = []
        for r in best:
            for w in neighbours(r["v"]):
                if vid(w) not in seen:
                    seen.add(vid(w))
                    vs.append(w)
        print(f"round {rnd}: {len(vs)} neighbours of {len(best)} versions", flush=True)
        res = run_batch(vs, f"local-{a.tag}-{rnd}")
        best = pick_best(res + best, a.top)


def ST_all() -> list[dict]:
    import select_train as ST  # noqa: PLC0415
    return ST.load_all()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("random")
    r.add_argument("--n", type=int, default=2000)
    r.add_argument("--seed", type=int, default=1)
    r.add_argument("--tf", default="1h")
    r.add_argument("--u", default="top10")
    r.set_defaults(fn=cmd_random)
    l = sub.add_parser("local")
    l.add_argument("--src", nargs="+", required=True)
    l.add_argument("--top", type=int, default=40)
    l.add_argument("--rounds", type=int, default=2)
    l.add_argument("--tag", default="a")
    l.set_defaults(fn=cmd_local)
    a = ap.parse_args()
    a.fn(a)
