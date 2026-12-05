"""Round 8, sector gate (H-S), step 2: the hypothesis without any strategy, DESIGN DATES ONLY.

At each month-end session (the last session of each calendar month from January 2018 on), every liquid stock (20-session
average value traded at least Rp 1 bn, the table's own mask) whose sector is ranked is put in a sector-rank tercile:
tercile = ceil(3 x rank / sectors ranked that day) (with 11 sectors: ranks 1-3, 4-7, 8-11, so the top tercile is the
S3 gate). Its forward return is close(t + h) / close(t) - 1 over its own next h sessions (h = 20, 60), no costs; a stock
without h more sessions is left out. Per month-end: the equal-weight mean of each tercile and top minus bottom.
By year: the mean of those month-end figures. Interval: 2,000 resamples of month-ends with replacement (month-clustered);
for h = 60 the month-ends overlap, so a 3-month moving-block bootstrap is shown beside it. Forward windows start in 2018,
so no holdout outcome is read (the 126-session lookback reaches into 2017 prices, as every strategy's indicators do).
Pass at the root: the top tercile beats the bottom in a majority of the design years (5 or more of 9), read per horizon.

  .venv/bin/python "scripts/research/round8/sector-gate/root_test.py"
"""
from __future__ import annotations

import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sector_table import D0, D1, LIQ, OUT


def boot(x: np.ndarray, block: int = 1, n: int = 2000, seed: int = 8) -> tuple[float, float]:
    rng, m = np.random.default_rng(seed), len(x)
    starts = np.arange(m - block + 1)
    out = []
    for _ in range(n):
        idx = np.concatenate([np.arange(s, s + block) for s in rng.choice(starts, -(-m // block))])[:m]
        out.append(x[idx].mean())
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))


def main() -> None:
    px, val = pickle.loads((OUT / "panel.pkl").read_bytes())
    tab = pickle.loads((OUT / "table.pkl").read_bytes())
    r = tab["r"]
    nr = tab["rank"].notna().sum(axis=1)
    terc = np.ceil(3 * r.div(nr, axis=0))
    liquid = val.apply(lambda c: c.dropna().rolling(20).mean()).reindex(px.index) >= LIQ
    s = pd.Series(px.index, index=px.index)
    ends = s.groupby(px.index.to_period("M")).max()
    ends = ends[(ends >= D0) & (ends <= D1)].to_numpy()
    lines, summary = [], {}
    for h in (20, 60):
        fwd = px.apply(lambda c, h=h: c.dropna().shift(-h) / c.dropna() - 1).reindex(px.index)
        rows = []
        for t in ends:
            ok = liquid.loc[t] & terc.loc[t].notna() & fwd.loc[t].notna()
            g = fwd.loc[t][ok].groupby(terc.loc[t][ok]).agg(["mean", "size"])
            if not {1.0, 3.0} <= set(g.index):
                continue
            rows.append({"t": t, "T1": g.at[1.0, "mean"], "T2": g["mean"].get(2.0, np.nan), "T3": g.at[3.0, "mean"],
                         "n1": g.at[1.0, "size"], "n3": g.at[3.0, "size"]})
        d = pd.DataFrame(rows).set_index("t")
        d["spread"] = d["T1"] - d["T3"]
        y = d.groupby(d.index.year).agg(T1=("T1", "mean"), T2=("T2", "mean"), T3=("T3", "mean"), spread=("spread", "mean"),
                                        months=("spread", "size"), pos=("spread", lambda v: int((v > 0).sum())),
                                        n1=("n1", "mean"), n3=("n3", "mean"))
        x = d["spread"].to_numpy()
        lo, hi = boot(x)
        blo, bhi = boot(x, block=3)
        summary[h] = (int((y["spread"] > 0).sum()), len(y))
        lines.append(f"h = {h} sessions: {len(d)} month-ends; mean top - bottom {100 * x.mean():+.2f}% "
                     f"[month-clustered 95%: {100 * lo:+.2f}, {100 * hi:+.2f}] [3-month blocks: {100 * blo:+.2f}, {100 * bhi:+.2f}]; "
                     f"months positive {int((x > 0).sum())}/{len(x)}; years positive {summary[h][0]}/{summary[h][1]}")
        lines += [f"  {int(k)}: top {100 * v.T1:+6.2f}% mid {100 * v.T2:+6.2f}% bottom {100 * v.T3:+6.2f}% | top-bottom "
                  f"{100 * v.spread:+6.2f}% ({v.pos}/{v.months} months +) | stocks top {v.n1:.0f} bottom {v.n3:.0f}"
                  for k, v in y.iterrows()]
        d.to_csv(OUT / f"root_h{h}.csv")
    for h, (pos, n) in summary.items():
        lines.append(f"ROOT h = {h}: top tercile beats bottom in {pos} of {n} design years -> "
                     f"{'majority' if pos * 2 > n else 'NO majority: fails at the root'}")
    (OUT / "root_test.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
