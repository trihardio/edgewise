"""Search stages on TRAINING data only (fast path). Every version is logged to versions.jsonl, failures included.

  python stage.py A_long      entry grid (random sample) on the plain exit map, long
  python stage.py A_short     the same, short
  python stage.py B <stage>   exits and management on the best entries of <stage>
  python stage.py C <stage>   one-step neighbours of the best of <stage> (hill climb)

Score (training): min(t by entry day, z any-day, z same-day), with at least MIN_TRAIN trades and mean R > 0.
"""

from __future__ import annotations

import itertools
import json
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402

import common as C  # noqa: E402
import space as P  # noqa: E402

MIN_TRAIN = 80
LOG = C.OUT / "versions.jsonl"


def score(st: dict) -> float | None:
    if st.get("n", 0) < MIN_TRAIN or (st.get("avg_r") or 0) <= 0:
        return None
    xs = [st.get("t_day"), st.get("z_any"), st.get("z_same")]
    return None if any(x is None for x in xs) else round(min(xs), 3)


def _eval(chunk: list[dict]) -> list[dict]:
    import fast as F
    out = []
    for v in chunk:
        t0 = time.time()
        try:
            st = F.stats(v, "train", with_base=False)
            if st.get("n", 0) >= MIN_TRAIN and (st.get("avg_r") or 0) > 0:
                st = F.stats(v, "train", with_base=True)
            err = None
        except Exception as e:
            st, err = {}, f"{type(e).__name__}: {e}"
        out.append({"vid": P.vid(v), "v": P.full(v), "train": st, "score": score(st), "err": err,
                    "ms_eval": round(1000 * (time.time() - t0))})
    return out


def logged() -> dict[str, dict]:
    if not LOG.exists():
        return {}
    return {r["vid"]: r for r in map(json.loads, open(LOG))}


def run(vs: list[dict], stage: str, workers: int = 3, chunk: int = 200) -> pd.DataFrame:
    import fast as F
    done = logged()
    todo, seen = [], set()
    for v in vs:
        k = P.vid(v)
        if k not in done and k not in seen:
            todo.append(P.full(v))
            seen.add(k)
    F.ensure(todo, "train")  # maps first (only the rows these versions read), in this process; workers only read them
    t0 = time.time()
    chunks = [todo[i:i + chunk] for i in range(0, len(todo), chunk)]
    n = 0
    with ProcessPoolExecutor(workers) as ex, open(LOG, "a") as fh:
        for recs in ex.map(_eval, chunks):
            for r in recs:
                r["stage"] = stage
                fh.write(json.dumps(r, default=str) + "\n")
            fh.flush()
            n += len(recs)
            print(f"{stage}: {n}/{len(todo)} {time.time() - t0:.0f}s", flush=True)
    print(f"{stage}: {len(todo)} new ({len(vs) - len(todo)} already logged) in {time.time() - t0:.0f}s", flush=True)
    return table(stage)


def table(stage: str | None = None) -> pd.DataFrame:
    rows = [r for r in logged().values() if stage is None or r.get("stage") == stage]
    return pd.DataFrame([{"vid": r["vid"], "stage": r.get("stage"), "score": r["score"], **r["v"],
                          **{f"tr_{k}": x for k, x in r["train"].items() if k != "years"}, "err": r["err"]}
                         for r in rows])


GRID_L = {
    "T": [["don10"], ["don20"], ["don30"], ["don55"], ["don100"], ["don200"], ["sq", "don20"], ["sq", "don10"],
          ["macx20"], ["macx50"], ["rsi3lo"], ["rsi2lo"], ["bblo"], ["dd5"], ["under20"], ["back20"]],
    "F": [[], ["e50"], ["e100"], ["e200"], ["x50_200"], ["slope50"]],
    "Sel": [[], ["rs20"], ["rs50"], ["rs100"], ["rsroc30"], ["rsroc90"], ["xr30_10"], ["xr30_5"], ["xr90_10"], ["xr7_10"]],
    "Ex": [[], ["rvol2"], ["notext"], ["lowvol"]],
    "ms": [0, 1, 2, 3, 4],
    "mkt": list(P.MKT),
    "uni": [40, 100],
}
GRID_S = {
    "T": [["don10"], ["don20"], ["don30"], ["don55"], ["don100"], ["sq", "don20"], ["macx20"], ["rsi3hi"], ["bbhi"],
          ["up5"], ["over20"], ["back20"]],
    "F": [[], ["e50"], ["e100"], ["e200"], ["x50_200"], ["slope50"]],
    "Sel": [[], ["rs20"], ["rs50"], ["rsroc30"], ["xr30_10"], ["xr90_10"]],
    "Ex": [[], ["rvol2"]],
    "ms": [0, 1, 2, 3, 4],
    "mkt": list(P.MKT),
    "uni": [40, 100],
}
X_PLAIN_L = {"side": "L", "stop": 1.5, "xm": 10, "rx": 0, "man": "none", "cap": 0}
X_PLAIN_S = {"side": "S", "stop": 2.0, "xm": 10, "rx": 0, "man": "none", "cap": 60}


def grid(g: dict, x: dict, n: int, seed: int) -> list[dict]:
    combos = list(itertools.product(*g.values()))
    random.Random(seed).shuffle(combos)
    out = []
    for T, F, Sel, Ex, ms, mkt, uni in combos[:n]:
        out.append({**x, "conds": T + F + Sel + Ex, "ms": ms, "mkt": mkt, "uni": uni})
    return out


def top(stages: list[str], n: int, side: str | None = None) -> list[dict]:
    t = table()
    t = t[(t["stage"].isin(stages) if stages != ["*"] else True) & t["score"].notna()]
    if side:
        t = t[t["side"] == side]
    recs = logged()
    return [recs[k]["v"] for k in t.sort_values("score", ascending=False)["vid"].head(n)]


def exits_plain(v: dict) -> list[dict]:
    return [{**v, "stop": st, "xm": xm, "rx": 0, "man": "none"} for st in (1.5, 2.5, 4.0) for xm in (10, 20, 40)]


def exits_rx(v: dict) -> list[dict]:
    return [{**v, "rx": 1}] if v["mkt"] != "none" else []


def exits_manage(v: dict) -> list[dict]:
    return [{**v, "man": m} for m in P.MANAGE]


STEPS = {"stop": [1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0], "xm": [5, 10, 20, 40, 60], "ms": [0, 1, 2, 3, 4, 5],
         "cap": [0, 90, 60, 30]}
SWAPS = [["don10", "don20", "don30", "don55", "don100", "don200"], ["e50", "e100", "e200"],
         ["rs20", "rs50", "rs100"], ["rsroc30", "rsroc90"], ["xr30_5", "xr30_10"],
         ["b50", "b100", "b200"], ["br50_4", "br50_5", "br50_6"]]
ADDABLE = ["e50", "e100", "e200", "x50_200", "slope50", "notext", "rvol2", "lowvol", "rs50", "rsroc30", "xr30_10"]


def neighbours(v: dict) -> list[dict]:
    """One step on every parameter, plus adding or dropping one filter (the hill-climb move set)."""
    v = P.full(v)
    out = []
    for k, lst in STEPS.items():
        if v[k] in lst:
            i = lst.index(v[k])
            out += [{**v, k: lst[j]} for j in (i - 1, i + 1) if 0 <= j < len(lst)]
    for lst in SWAPS:
        for c in v["conds"]:
            if c in lst:
                i = lst.index(c)
                out += [{**v, "conds": [lst[j] if z == c else z for z in v["conds"]]} for j in (i - 1, i + 1) if 0 <= j < len(lst)]
        if v["mkt"] in lst:
            i = lst.index(v["mkt"])
            out += [{**v, "mkt": lst[j]} for j in (i - 1, i + 1) if 0 <= j < len(lst)]
    conds = P.COND_L if v["side"] == "L" else P.COND_S
    for c in ADDABLE:
        if c in conds and c not in v["conds"]:
            out.append({**v, "conds": v["conds"] + [c]})
    if len(v["conds"]) > 1:
        out += [{**v, "conds": [z for z in v["conds"] if z != c]} for c in v["conds"]]
    out += [{**v, "uni": 140 - v["uni"]}, {**v, "rx": 1 - v["rx"]}] if v["mkt"] != "none" else [{**v, "uni": 140 - v["uni"]}]
    return [w for w in out if all(c in conds for c in w["conds"])]


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "A_long":
        run(grid(GRID_L, X_PLAIN_L, int(sys.argv[2]) if len(sys.argv) > 2 else 30000, 1), "A_long")
    elif what == "A_short":
        run(grid(GRID_S, X_PLAIN_S, int(sys.argv[2]) if len(sys.argv) > 2 else 15000, 2), "A_short")
    elif what in ("B1", "B2", "B3", "C"):
        src, n, side = sys.argv[2].split(","), int(sys.argv[3]), (sys.argv[4] if len(sys.argv) > 4 else None)
        base = top(src, n, side)
        f = {"B1": exits_plain, "B2": exits_rx, "B3": exits_manage, "C": neighbours}[what]
        run([w for v in base for w in f(v)], f"{what}:{sys.argv[2].replace(',', '+')}:{side or ''}")
