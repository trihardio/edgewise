"""Score pre-registered cells on one split. Usage: score.py train|valid [cell-id-prefix ...]  (valid: advanced cells only)."""
import hashlib, itertools, json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import evlib as L
import evrun

PRE = json.loads((L.OUT / "prereg.json").read_text())
SHA = hashlib.sha256((L.OUT / "prereg.json").read_text().encode()).hexdigest()
TR = L.OUT / "trades"; TR.mkdir(exist_ok=True)

def event_set(name, split):
    E = pd.read_parquet(L.OUT / "events.parquet")
    kinds = PRE["sets"][name]["kinds"] if name in PRE["sets"] else {"N1_mon": ["MONITOR"]}[name]
    E = E[E.kind.isin(kinds) & E.has_perp_at_event & (E.split == split)].copy()
    if "DELIST_PERP" in kinds:
        E = E[(E.kind != "DELIST_PERP") | ((E.perp_last - E.t_known) <= pd.Timedelta("45D"))]
    E = E.sort_values("t_known").drop_duplicates("ticker", keep="first")
    return E.reset_index(drop=True)

def cells(sets=None):
    G = PRE["grid"]
    for name, s in PRE["sets"].items():
        for side in s["sides"]:
            for d, H, S, e in itertools.product(G["d"], G["H"], G["S"], G["E"]):
                yield {"id": f"{name}_{side[0]}_d{d}_H{H}_S{S}_{e}", "set": name, "side": side, "d": d, "H": H, "S": S, "E": e}

def run_cell(args):
    cell, split = args
    f = TR / f"{cell['id']}_{split}.parquet"
    if f.exists():
        return pd.read_parquet(f)
    ev = event_set(cell["set"], split)
    out = []
    for _, e in ev.iterrows():
        for x2 in (False, True):
            t = evrun.run_event(e.to_dict(), cell, x2)
            if t is not None:
                out.append(t)
    df = pd.DataFrame(out) if out else pd.DataFrame({"cell": [], "x2": []})
    df.to_parquet(f)
    return df

def summarize(df, cell):
    a = df[~df.x2] if len(df) else df
    b = df[df.x2] if len(df) else df
    s = L.r_stats(a["r"].to_numpy()) if len(a) else {"n": 0}
    if s["n"]:
        t, nd = L.t_by_day(a["entry_time"], a["r"].to_numpy())
        s.update(t_day=round(t, 2) if t == t else None, days=nd, r_real=round(float(a["r_real"].mean()), 3),
                 r_x2=round(float(b["r"].mean()), 3) if len(b) else None, avg_pct=round(float((a.pnl / (a.qty * a.entry)).mean() * 100), 2))
    return {**cell, **s}

if __name__ == "__main__":
    split = sys.argv[1]
    pref = sys.argv[2:]
    todo = [c for c in cells() if not pref or any(c["id"].startswith(p) for p in pref)]
    t0 = time.time()
    with ProcessPoolExecutor(3) as ex:
        res = list(ex.map(run_cell, [(c, split) for c in todo], chunksize=4))
    rows = [summarize(df, c) for df, c in zip(res, todo)]
    log = L.OUT / "versions.jsonl"
    with open(log, "a") as fh:
        for r in rows:
            fh.write(json.dumps({"split": split, "prereg_sha": SHA, **r}, default=str) + "\n")
    R = pd.DataFrame(rows)
    R.to_csv(L.OUT / f"cells_{split}.csv", index=False)
    print(split, "cells", len(R), "secs", round(time.time() - t0))
