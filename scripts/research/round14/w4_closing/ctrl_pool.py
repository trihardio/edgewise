"""Control pool: for every U(d) stock-day with a 15:00 print and a usable next day, the print and the next day's minute
arrays (float32) needed to simulate a control trade. Writes work/pool.pkl. Run once."""
import pickle, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import core
from core import ara_arb, day, load

UNIV = {}
def _init():
    global UNIV
    UNIV = core.universe(pd.read_parquet(core.WORK / "days.parquet"))

def one(code):
    a = load(code)
    if a is None:
        return {}
    U, out = UNIV.get(code, {}), {}
    for i in range(1, len(a["days"]) - 1):
        dt = a["days"][i]
        if dt not in U:
            continue
        d = day(a, i)
        if d["jc"] < 0 or d["cpi"] < 0 or d["mod"][d["cpi"]] != core.CLOSE_MIN or (a["days"][i + 1] - dt).days > 5:
            continue
        dn = day(a, i + 1)
        if dn["s1_end"] < 0 or dn["jc"] < 0:
            continue
        cp = float(d["close"][d["cpi"]])
        ara_n, arb_n = ara_arb(cp)
        o0 = dn["open"][0]
        if o0 < arb_n - core.tick(arb_n) or o0 > ara_n + core.tick(ara_n):
            continue
        n = dn["jc"] + 1
        out[(code, dt)] = {"cp": cp, "ara": ara_n, "arb": arb_n, "s1_end": dn["s1_end"], "jc": dn["jc"],
                           **{k: dn[k][:n].astype(np.float32) for k in ("open", "high", "low", "close")}}
    return out

if __name__ == "__main__":
    with ProcessPoolExecutor(4, initializer=_init) as ex:
        pool = {}
        for part in ex.map(one, core.kb.codes("minutes"), chunksize=8):
            pool.update(part)
    pickle.dump(pool, open(core.WORK / "pool.pkl", "wb"), protocol=5)
    print(len(pool), "pool days")
