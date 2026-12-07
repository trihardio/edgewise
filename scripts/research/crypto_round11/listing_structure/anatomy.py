"""Anatomy of the parent's trades (description, no gate): design (entries before 2024-07-01) and the spent holdout
(2024-07-01 to 2026-10-31, run after the design verdict, no version looked). Cuts: day-0 front-loading and day-0 dollar
volume quintiles, listing type, float and FDV where DefiLlama covers the coin, real funding, BTC trend at the signal
day, year, age at entry, exit reason, and the every-young-day control (where the +0.2R comes from).

  .venv/bin/python -I scripts/research/crypto_round11/listing_structure/anatomy.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run  # noqa: E402
import stats as S  # noqa: E402
import verdict as V  # noqa: E402

OUT = run.OUT
HOLD_YEARS = (run.HOLD_END - run.DESIGN_CUT).days / 365.25


def btc_trend() -> pd.Series:
    """BTC spot daily close above its 200-day average, by bar day (the signal bar = entry day - 1)."""
    b = pd.read_parquet(run.r10.CACHE / "spot_1d" / "BTCUSDT.parquet", columns=["close"])
    b = b[b.index < run.HOLD_END]["close"]
    return (b > b.rolling(200).mean()).where(b.rolling(200).count() == 200)


def cut(x: pd.DataFrame, key: pd.Series) -> dict:
    out = {}
    for k, g in x.groupby(key, observed=True, dropna=False):
        tt, days = run.r10.t_by_day(g) if len(g) >= 5 else (float("nan"), int(g["entry_time"].dt.normalize().nunique()))
        out[str(k)] = {"n": int(len(g)), "avg_r": round(float(g["R"].mean()), 3), "win": round(100 * float((g["R"] > 0).mean()), 1),
                       "sum_r": round(float(g["R"].sum()), 1), "t_day": round(tt, 2) if tt == tt else None,
                       "move_pct": round(float((g["R"] * (g["stop"] - g["entry"]).abs() / g["entry"]).mean() * 100), 2)}
    return out


def anatomy(t: pd.DataFrame, part: str, bt: pd.Series) -> dict:
    x = V.join_listings(t, part)
    q = lambda s: pd.cut(s, [-0.001, 0.2, 0.4, 0.6, 0.8, 1.0], labels=["q1 low", "q2", "q3", "q4", "q5 high"])  # noqa: E731
    sig_day = x["entry_time"].dt.normalize() - pd.Timedelta(days=1)
    btc = bt.reindex(sig_day.dt.tz_convert("UTC")).to_numpy()
    fund = pd.cut(x["fund_r"].fillna(0.0), [-np.inf, -0.25, -0.05, 0.0, np.inf],
                  labels=["paid > 0.25R", "paid 0.05-0.25R", "paid < 0.05R", "received"])
    fpct = -x["fund_r"].fillna(0.0) * (x["stop"] - x["entry"]).abs() / x["entry"] * 100  # paid, % of notional
    return {
        "trades": int(len(x)), "coins": int(x["symbol"].nunique()),
        "age_at_entry_range": [int(x["age_at_entry"].min()), int(x["age_at_entry"].max())],
        "by_front_loading_quintile": cut(x, q(x["fl_pct"])),
        "by_day0_dollar_volume_quintile": cut(x, q(x["qv0_pct"])),
        "by_listing_type": cut(x, x["ltype"]),
        "by_float_at_listing": cut(x, pd.cut(x["float0"], [-0.001, 0.1, 0.2, 0.5, 1.5],
                                             labels=["<10%", "10-20%", "20-50%", ">=50%"]).cat.add_categories("unknown").fillna("unknown")),
        "by_fdv_at_listing": cut(x, pd.cut(x["fdv0"], [0, 3e8, 1e9, 3e9, np.inf],
                                           labels=["<$300M", "$300M-1B", "$1-3B", ">=$3B"]).cat.add_categories("unknown").fillna("unknown")),
        "by_funding": cut(x, fund),
        "funding_paid_pct_notional": {"mean": round(float(fpct.mean()), 3), "median": round(float(fpct.median()), 3),
                                      "p95": round(float(fpct.quantile(0.95)), 3), "share_paid": round(float((fpct > 0).mean()), 3)},
        "by_btc_above_200d": cut(x, pd.Series(np.where(np.isnan(btc.astype(float)), "unknown",
                                                       np.where(btc == 1, "BTC above 200d", "BTC below 200d")), index=x.index)),
        "by_year": cut(x, x["entry_time"].dt.year),
        "by_half_year": cut(x, x["entry_time"].dt.year.astype(str) + np.where(x["entry_time"].dt.month <= 6, " H1", " H2")),
        "by_age_at_entry": cut(x, pd.cut(x["age_at_entry"], [10, 14, 18, 22, 25], labels=["11-14", "15-18", "19-22", "23-25"])),
        "by_exit_reason": cut(x, x["reason"]),
    }


def to_md(res: dict) -> str:
    """Design and holdout side by side for every cut: trades, average R, win %, summed R, day t."""
    keys = [k for k in res["design"]["anatomy"] if k.startswith("by_")]
    out = []
    for k in keys:
        a, b = res["design"]["anatomy"][k], res["holdout"]["anatomy"][k]
        out += [f"### {k.removeprefix('by_').replace('_', ' ')}", "",
                "| group | design n | avg R | win % | sum R | t | holdout n | avg R | win % | sum R | t |",
                "|---|---|---|---|---|---|---|---|---|---|---|"]
        for g in list(dict.fromkeys([*a, *b])):
            x, y = a.get(g, {}), b.get(g, {})
            f = lambda z: (f"{z['n']} | {z['avg_r']:+.3f} | {z['win']} | {z['sum_r']:+.1f} | {z['t_day']}"  # noqa: E731
                           if z else "0 | | | | ")
            out.append(f"| {g} | {f(x)} | {f(y)} |")
        out.append("")
    return "\n".join(out)


def main() -> None:
    bt = btc_trend()
    d = S.add_r(pd.read_parquet(OUT / "trades-design-parent-V07-V08-V09-V10-leak.parquet"))
    h = S.add_r(pd.read_parquet(OUT / "trades-holdout-parent.parquet"))
    assert h["entry_time"].min() >= run.DESIGN_CUT and h["entry_time"].max() < run.HOLD_END
    res = {}
    for part, t, years in (("design", d, V.YEARS["design"]), ("holdout", h, HOLD_YEARS)):
        m1 = t[(t["job"] == "parent") & (t["kind"] == "main") & (~t["x2"])].copy()
        m2 = t[(t["job"] == "parent") & (t["kind"] == "main") & (t["x2"])]
        young = t[(t["job"] == "parent") & (t["kind"] == "ctrl_young")]
        r = {"summary": S.summary(m1, m2, years), "anatomy": anatomy(m1, part, bt)}
        r["every_young_day_control"] = {"trades": int(len(young)), "avg_r": round(float(young["R"].mean()), 4),
                                        "t_day": round(run.r10.t_by_day(young)[0], 2), "coins": int(young["symbol"].nunique()),
                                        "by_year": {int(k): [int(len(g)), round(float(g["R"].mean()), 3)]
                                                    for k, g in young.groupby(young["entry_time"].dt.year)}}
        r["controls"] = {"young_pool": S.random_checks(m1, young)}
        res[part] = r
    # the every-young-day control under each exit (design): how much the exits and the trigger add
    res["design_young_pool_by_exit"] = {
        j: round(float(d[(d["job"] == j) & (d["kind"] == "ctrl_young")]["R"].mean()), 4) for j in ("parent", "V08", "V09", "V10")}
    (OUT / "anatomy.json").write_text(json.dumps(res, indent=1, default=str))
    (OUT / "anatomy_tables.md").write_text(to_md(res))
    for part in ("design", "holdout"):
        s = res[part]["summary"]
        print(part, s["trades"], s["coins"], s["avg_r"], s["avg_r_2x"], s["win_pct"], s["be_win_pct"], s["t_day"],
              s["per_year"], s["total_r_per_year"], "young", res[part]["every_young_day_control"]["avg_r"],
              res[part]["every_young_day_control"]["trades"])


if __name__ == "__main__":
    main()
