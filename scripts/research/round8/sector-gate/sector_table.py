"""Round 8, sector gate (hypothesis H-S), step 1: the causal daily sector table and the per-stock gate tables.

Definition (idea I1 of vault/30-Research/2026-11-28 New strategy research.md, the same code as
scripts/research/idx_round6_screens.py `sector_rank`, checked equal below): the stock's IDX-IC sector (today's map,
src/edgewise/quant/sectors.py, applied to all history) ranked among sectors by the equal-weight mean 126-session return
(each stock's own sessions) of its liquid members (20-session average of close x volume at least Rp 1 bn), all read at
the session's close. A sector with fewer than 3 liquid members that day is not ranked. Universe and bars: the round 6
harness (h6.universe(), h6.bars()), so the same bars the engine trades.

Writes to data/results/research/round8/sector-gate/:
  panel.pkl   closes and values (Jakarta dates x stocks), the input of every step
  table.pkl   per session x sector: mean, members (liquid, with a 126-session return), rank (1 = strongest)
  gates.pkl   per session x stock, bool:
                T    the stock has a bar that session (the all-true check)
                S3   its sector ranks in the top 3          S5  top 5
                S3x  S5x  the same with the stock's own return left out of its sector's mean (and 3 OTHER liquid
                     members needed); other sectors' means are unchanged (the stock is not in them)
                OWN  the stock's own 126-session return is at least the 2/3 quantile of that day's liquid stocks
Prints only: the check against round 6, the causality test (and its leaky negative control), sectors ranked per year,
rank persistence and the top-3 share of each sector, on design dates (2018-01-01 .. 2026-11-27). Reads no trade.

  .venv/bin/python "scripts/research/round8/sector-gate/sector_table.py"
"""
from __future__ import annotations

import pickle
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))  # scripts/research
import idx_round6_harness as h6
import idx_round6_screens as r6

from edgewise.quant.sectors import sector_map

OUT = h6.ROOT / "data" / "results" / "research" / "round8" / "sector-gate"
D0, D1 = pd.Timestamp("2018-01-01"), pd.Timestamp("2026-11-27")
N, LIQ, MIN_N = 126, 1e9, 3


def sectors(cols: pd.Index) -> pd.Series:
    smap = sector_map()
    return pd.Series({s: smap.get(s.split(":")[1]) for s in cols}, dtype=object)


def per_stock(frame: pd.DataFrame, sec: pd.Series) -> pd.DataFrame:
    """A session x sector frame spread to session x stock by each stock's sector (NaN for a stock without one)."""
    out = frame.reindex(columns=[k if isinstance(k, str) else "__none__" for k in sec.to_numpy()])
    out.columns = sec.index
    return out


def build(px: pd.DataFrame, val: pd.DataFrame, center: bool = False) -> dict[str, pd.DataFrame]:
    """Every table from closes and values. `center=True` is the negative control (a centred, leaky liquidity window)."""
    sec = sectors(px.columns)
    ret = px.apply(lambda c: c.dropna() / c.dropna().shift(N) - 1).reindex(px.index)
    liquid = val.apply(lambda c: c.dropna().rolling(20, center=center).mean()).reindex(px.index) >= LIQ
    ok = ret.where(liquid)
    names = sorted(set(sec.dropna()))
    mean_all = pd.DataFrame({k: ok[sec.index[sec == k]].mean(axis=1) for k in names})
    sums = pd.DataFrame({k: ok[sec.index[sec == k]].sum(axis=1) for k in names})
    cnt = pd.DataFrame({k: ok[sec.index[sec == k]].notna().sum(axis=1) for k in names})
    mean = mean_all.where(cnt >= MIN_N)
    rank = mean.rank(axis=1, ascending=False)
    r = per_stock(rank, sec)
    # leave-own-out: the stock's sector mean without its own return, ranked against the other sectors' full means
    has = ok.notna()
    c_x = per_stock(cnt, sec) - has
    m_x = ((per_stock(sums, sec) - ok.fillna(0)) / c_x).where(c_x >= MIN_N)
    rx = {}
    for k in names:
        others = mean.drop(columns=k)
        for s in sec.index[sec == k]:
            rx[s] = (1 + others.gt(m_x[s], axis=0).sum(axis=1)).where(m_x[s].notna())
    r_x = pd.DataFrame(rx, index=px.index).reindex(columns=px.columns)
    thr = ok.quantile(2 / 3, axis=1).where(ok.notna().sum(axis=1) >= MIN_N)
    gates = {"T": px.notna(), "S3": r <= 3, "S5": r <= 5, "S3x": r_x <= 3, "S5x": r_x <= 5,
             "OWN": ret.ge(thr, axis=0) & thr.notna().to_numpy()[:, None]}
    return {"mean": mean, "cnt": cnt, "rank": rank, "r": r, "r_x": r_x, "has": has, **{f"g_{k}": v for k, v in gates.items()}}


def same(a: pd.DataFrame, b: pd.DataFrame) -> int:
    """Number of cells that differ (NaN equals NaN)."""
    a, b = a.align(b, join="outer")
    x, y = a.to_numpy(dtype=float), b.to_numpy(dtype=float)
    return int((~((x == y) | (np.isnan(x) & np.isnan(y)))).sum())


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    px, val = r6.panel()
    (OUT / "panel.pkl").write_bytes(pickle.dumps((px, val)))
    full = build(px, val)
    sec = sectors(px.columns)
    dz = (px.index >= D0) & (px.index <= D1)
    print(f"stocks {px.shape[1]}, sessions {px.shape[0]} ({px.index[0].date()}..{px.index[-1].date()}), "
          f"no sector in today's map: {int(sec.isna().sum())}; sectors {sorted(set(sec.dropna()))}")
    vz = val[dz]
    zero = (vz == 0).sum(axis=1).groupby(vz.index.year).sum() / vz.notna().sum(axis=1).groupby(vz.index.year).sum()
    print("bar sanity, share of stock-days with zero value traded, design years:", {int(y): round(100 * v, 1) for y, v in zero.items()})

    # 1. same as round 6's sector_rank (the I1 screen)
    print(f"check vs idx_round6_screens.sector_rank: differing cells {same(full['r'], r6.sector_rank(px, val))}")
    # self-check of leave-own-out: a stock without its own value (not liquid or too young) keeps its sector's rank
    a, b = full["r"].where(~full["has"]), full["r_x"].where(~full["has"])
    print(f"check leave-own-out = plain rank where the stock is not a member: differing cells {same(a, b)}")

    # 2. causality: rebuild on bars cut at a random design date; every row up to it must be identical
    rng = random.Random(8)
    days = px.index[dz]
    for i, cut in enumerate(sorted(rng.sample(list(days[:-130]), 3))):
        small = build(px.loc[:cut], val.loc[:cut])  # = the panel built from bars cut at `cut` (rows are sessions)
        rows = (full["rank"].index >= D0) & (full["rank"].index <= cut)
        diff = {k: same(full[k][rows], small[k][small[k].index >= D0]) for k in full if k != "has"}
        print(f"causality cut {cut.date()}: rows {int(rows.sum())}, differing cells per table {diff}")
        if i == 0:  # the test must catch a leak: a centred liquidity window looks 10 sessions ahead
            lf, ls = build(px, val, center=True), build(px.loc[:cut], val.loc[:cut], center=True)
            print(f"  negative control (centred liquidity window): differing cells rank "
                  f"{same(lf['rank'][rows], ls['rank'][ls['rank'].index >= D0])}, S3 "
                  f"{same(lf['g_S3'][rows], ls['g_S3'][ls['g_S3'].index >= D0])}")

    (OUT / "table.pkl").write_bytes(pickle.dumps({k: full[k] for k in ("mean", "cnt", "rank", "r", "r_x")}))
    (OUT / "gates.pkl").write_bytes(pickle.dumps({k[2:]: v.astype(bool) for k, v in full.items() if k.startswith("g_")}))

    # 3. design-date statistics
    rk, cnt = full["rank"][dz], full["cnt"][dz]
    n = rk.notna().sum(axis=1)
    print("sectors ranked a session, design years (mean/min/max):",
          {int(y): (round(g.mean(), 1), int(g.min()), int(g.max())) for y, g in n.groupby(n.index.year)})
    print("liquid members a sector, median over design sessions:", {k: int(cnt[k].median()) for k in cnt})
    for lag in (20, 60):
        a, b = rk.iloc[:-lag].to_numpy().ravel(), rk.shift(-lag).iloc[:-lag].to_numpy().ravel()
        m = ~np.isnan(a) & ~np.isnan(b)
        stay = ((a <= 3) & (b <= 3) & m).sum() / ((a <= 3) & m).sum()
        per = [rk[k].corr(rk[k].shift(-lag)) for k in rk]
        print(f"rank persistence lag {lag}: pooled corr {np.corrcoef(a[m], b[m])[0, 1]:.3f}, mean per sector "
              f"{np.nanmean(per):.3f}, P(top 3 at t+{lag} | top 3 at t) {stay:.3f}")
    top = (rk <= 3).groupby(rk.index.year).mean()
    lines = ["share of sessions in the top 3, design years"] + [
        f"{k:28} " + " ".join(f"{int(y)}:{100 * top.at[y, k]:3.0f}" for y in top.index) for k in top]
    (OUT / "top3_share.txt").write_text("\n".join(lines) + "\n")
    print(f"top-3 share by sector and year -> {OUT / 'top3_share.txt'}")


if __name__ == "__main__":
    main()
