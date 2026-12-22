"""F1 round 1: every pre-registered version on BTC/ETH/SOL, 1x and 2x costs; trades to out/f1/<V>_k<k>.parquet,
summary to out/f1_round1.csv (design only printed). Usage: f1_run.py [V01 V02 ...]"""
from __future__ import annotations

import sys
from multiprocessing import Pool

import pandas as pd

from f1lib import COINS, DESIGN_END, HERE, Coin, Ver, frame, run_coin, stats

VERS = {
    "V01": Ver("V01"),
    "V02": Ver("V02", interval=15),
    "V03": Ver("V03", interval=10),
    "V04": Ver("V04", interval=1),
    "V05": Ver("V05", every_min_trail=True),
    "V06": Ver("V06", trail="band"),
    "V07": Ver("V07", entry="stop"),
    "V08": Ver("V08", A=810, L=390),
    "V09": Ver("V09", trail="none", target_r=2.0),
    "V10": Ver("V10", cost_gate=3.0),
    "V11": Ver("V11", look=90),
    "V12": Ver("V12", interval=15, every_min_trail=True),
}
OUT = HERE / "out" / "f1"
OUT.mkdir(parents=True, exist_ok=True)


def job(args):
    sym, names = args
    cn = Coin(sym)
    res = {}
    for nm in names:
        for k in (1.0, 2.0):
            res[(nm, k)] = frame(run_coin(cn, VERS[nm], k), cn.t0)
    return res


def main(names: list[str]) -> None:
    with Pool(3) as p:
        parts = p.map(job, [(s, names) for s in COINS])
    rows = []
    for nm in names:
        for k in (1.0, 2.0):
            t = pd.concat([r[(nm, k)] for r in parts if not r[(nm, k)].empty], ignore_index=True)
            t.to_parquet(OUT / f"{nm}_k{int(k)}.parquet")
            for per, sub in (("design", t[t.time < DESIGN_END]),):  # validation is read only for finalists
                st = stats(sub)
                st.update(version=nm, k=k, period=per)
                rows.append(st)
    df = pd.DataFrame(rows)
    f = HERE / "out" / "f1_round1.csv"
    if f.exists():
        old = pd.read_csv(f)
        old = old[~old.version.isin(names)]
        df = pd.concat([old, df], ignore_index=True)
    df.to_csv(f, index=False)
    d = df[(df.period == "design")]
    piv = d.pivot_table(index="version", columns="k", values="meanR")
    show = d[d.k == 1.0].set_index("version")[["n", "days", "win", "be_win", "pf", "gross_pct", "net_pct", "medS_pct",
                                               "boot5"]]
    show["meanR_1x"], show["meanR_2x"] = piv[1.0], piv[2.0]
    print(show.round(3).to_string())


if __name__ == "__main__":
    main(sys.argv[1:] or list(VERS))
