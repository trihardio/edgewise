"""W5 step 0: bar sanity on the minute files and one day table per stock (raw minute prices joined to the app's
adjusted daily bars). PREREG.md "Bar sanity".

  .venv/bin/python scripts/research/idx_round13/w5_minutes/days.py [--workers 4]

Writes data/results/research/idx_round13/w5_minutes/{days.parquet, sanity.json}.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1]))
import kaggle_bars as kb  # noqa: E402

ROOT = HERE.parents[3]
OUT = ROOT / "data" / "results" / "research" / "idx_round13" / "w5_minutes"
TZ = "Asia/Jakarta"
CLOSE_MIN = 15 * 60  # closing print stamped 15:00 in this window (live clock: 16:00)


def tick(p):
    p = np.asarray(p, float)
    return np.select([p < 200, p < 500, p < 2000, p < 5000], [1, 2, 5, 10], 25)


def day_table(code: str) -> tuple[pd.DataFrame, dict]:
    m = kb.minutes(code)
    st: dict = {"code": code, "rows": len(m)}
    if m.empty:
        return pd.DataFrame(), st
    loc = m.tz_convert(TZ)
    mod = loc.index.hour * 60 + loc.index.minute
    date = loc.index.normalize().tz_localize(None)
    df = loc.reset_index(drop=True)
    df["mod"], df["date"] = mod, date
    df["flat"] = (df["high"] == df["low"])
    df["val"] = df["close"] * df["volume"]
    df["tp"] = (df["high"] + df["low"] + df["close"]) / 3
    # session split: the first gap over 20 minutes before the close print is the lunch break
    gap = df.groupby("date")["mod"].diff().fillna(0)
    cont = df["mod"] < CLOSE_MIN - 10  # continuous trading ends before the 14:50 pre-close call
    df["lunch_after"] = ((gap > 20) & cont).groupby(df["date"]).cumsum()
    out = []
    for d, g in df.groupby("date", sort=True):
        c = g[g["mod"] < CLOSE_MIN - 10]
        cp = g[g["mod"] >= CLOSE_MIN]
        s1 = c[c["lunch_after"] == 0]
        s2 = c[c["lunch_after"] >= 1]
        rec = {"code": code, "date": d, "n_min": len(g), "open": g["open"].iat[0], "high": g["high"].max(),
               "low": g["low"].min(), "cprint": cp["open"].iat[0] if len(cp) else np.nan,
               "last_close": g["close"].iat[-1], "last_c": c["close"].iat[-1] if len(c) else np.nan,
               "last_c_mod": c["mod"].iat[-1] if len(c) else np.nan, "value": g["val"].sum(), "vol": g["volume"].sum(),
               "flat_share": g["flat"].mean(), "n_s2": len(s2),
               "s1_open": s1["open"].iat[0] if len(s1) else np.nan, "s1_high": s1["high"].max() if len(s1) else np.nan,
               "s1_low": s1["low"].min() if len(s1) else np.nan, "s1_close": s1["close"].iat[-1] if len(s1) else np.nan,
               "s1_end_mod": s1["mod"].iat[-1] if len(s1) else np.nan,
               "s1_vwap": (s1["tp"] * s1["volume"]).sum() / s1["volume"].sum() if len(s1) and s1["volume"].sum() else np.nan,
               "s2_start_mod": s2["mod"].iat[0] if len(s2) else np.nan,
               "pre_close_minutes": int(((g["mod"] >= CLOSE_MIN - 10) & (g["mod"] < CLOSE_MIN)).sum())}
        out.append(rec)
    t = pd.DataFrame(out)
    # the app's adjusted daily bars (round 6 cache) for the ratio k = adjusted close / raw closing print
    try:
        import idx_round6_harness as h6
        app = h6.bars(f"IDX:{code}")
        app = app.loc["2021-10-01":"2023-01-31"]
        app.index = app.index.tz_convert(None).normalize()
        t = t.join(app.rename(columns=lambda x: f"a_{x}"), on="date")
    except Exception as e:  # noqa: BLE001 - a stock without app bars is reported
        st["app_error"] = str(e)[:100]
        for k in ("open", "high", "low", "close", "volume"):
            t[f"a_{k}"] = np.nan
    ref = t["cprint"].fillna(t["last_close"])
    t["k"] = t["a_close"] / ref
    t["hi_match"] = (t["a_high"] / t["k"] - t["high"]).abs() <= tick(t["high"]) + 1e-9
    t["lo_match"] = (t["a_low"] / t["k"] - t["low"]).abs() <= tick(t["low"]) + 1e-9
    st["pre_close_mods"] = Counter(int(x) for x in df.loc[(df["mod"] >= CLOSE_MIN - 15) & (df["mod"] < CLOSE_MIN), "mod"])
    st["zero_price"] = int((m[["open", "high", "low", "close"]] <= 0).any(axis=1).sum())
    return t, st


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    codes = kb.codes("minutes")
    tabs, stats = [], []
    with ProcessPoolExecutor(a.workers) as ex:
        for t, st in ex.map(day_table, codes, chunksize=4):
            if len(t):
                tabs.append(t)
            stats.append(st)
    days = pd.concat(tabs, ignore_index=True)
    days.to_parquet(OUT / "days.parquet")
    days["year"] = days["date"].dt.year
    by_year = {}
    for y, g in days.groupby("year"):
        by_year[int(y)] = {
            "stock_days": len(g), "stocks": int(g["code"].nunique()), "minutes_per_day_median": float(g["n_min"].median()),
            "flat_minute_share_mean": round(float(g["flat_share"].mean()), 3),
            "days_without_session2": int((g["n_s2"] == 0).sum()), "days_without_close_print": int(g["cprint"].isna().sum()),
            "days_without_app_bar": int(g["a_close"].isna().sum()),
            "minute_vol_over_app_vol_median": round(float((g["vol"] / g["a_volume"]).median()), 3),
            "hi_match_share": round(float(g["hi_match"].mean()), 3), "lo_match_share": round(float(g["lo_match"].mean()), 3)}
    days = days.sort_values(["code", "date"])
    dk = (days.groupby("code")["k"].pct_change()).abs()
    pre = Counter()
    for st in stats:
        pre.update(st.get("pre_close_mods", {}))
    res = {"files": len(codes), "with_rows": len(tabs), "empty": [s["code"] for s in stats if not s["rows"]],
           "app_errors": {s["code"]: s["app_error"] for s in stats if "app_error" in s},
           "zero_price_rows": sum(s.get("zero_price", 0) for s in stats), "by_year": by_year,
           "k_changes_over_0.5pct": int((dk > 0.005).sum()), "k_changes_over_5pct": int((dk > 0.05).sum()),
           "stock_days_with_k": int(days["k"].notna().sum()),
           "minutes_14:45_to_14:59_counts": {f"{k // 60}:{k % 60:02d}": v for k, v in sorted(pre.items())},
           "last_c_time_counts": {f"{int(k) // 60}:{int(k) % 60:02d}": int(v) for k, v in
                                  days["last_c_mod"].value_counts().head(6).items()},
           "s2_start_counts": {f"{int(k) // 60}:{int(k) % 60:02d}": int(v) for k, v in
                               days["s2_start_mod"].value_counts().head(5).items()},
           "s1_end_counts": {f"{int(k) // 60}:{int(k) % 60:02d}": int(v) for k, v in
                             days["s1_end_mod"].value_counts().head(5).items()}}
    (OUT / "sanity.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps({k: res[k] for k in ("files", "with_rows", "zero_price_rows", "k_changes_over_0.5pct",
                                          "k_changes_over_5pct")}, default=str))


if __name__ == "__main__":
    main()
