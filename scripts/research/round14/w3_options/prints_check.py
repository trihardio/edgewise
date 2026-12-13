"""Checks engine M against Deribit prints (2024-11-22 on, hour after Friday 08:00 UTC). No P&L.
(a) effective half-spread paid by takers = |price - mark_price| / mark_price, out-of-the-money prints, by |delta| and
    tenor bucket, beside the quoted median engine M uses at the same Fridays;
(b) leg check: for each Friday, the strikes engine M would trade (IC 0.20/0.05, 7d and 28d) and the model's coin price
    against the median mark_price of the prints on that exact instrument in the hour.
Run: .venv/bin/python -I scripts/research/round14/w3_options/prints_check.py -> out/prints_*.csv
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import sim  # noqa: E402
from calib import DBUCKETS, TBUCKETS  # noqa: E402
from common import CACHE, OUT, b76, delta  # noqa: E402

MON = {m: i for i, m in enumerate(["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], 1)}


def parse(name: str):
    c, d, k, t = name.split("-")
    exp = pd.Timestamp(year=2000 + int(d[-2:]), month=MON[d[-5:-2]], day=int(d[:-5]), hour=8, tz="UTC")
    return exp, float(k), t == "C"


if __name__ == "__main__":
    eff, legs = [], []
    for path in sorted((CACHE / "prints").glob("*.csv")):
        coin, day = path.stem.split("_")
        try:
            df = pd.read_csv(path)
        except pd.errors.EmptyDataError:
            continue
        if not len(df):
            continue
        t0 = pd.Timestamp(day, tz="UTC") + pd.Timedelta(hours=8)
        cal = sim.cal_at(coin, t0)
        p = df.instrument_name.map(parse)
        df["exp"], df["K"], df["call"] = [x[0] for x in p], [x[1] for x in p], [x[2] for x in p]
        df["T"] = (df.exp - pd.to_datetime(df.timestamp, unit="ms", utc=True)).dt.total_seconds() / 86400
        df = df[(df["T"] > 0.5) & (df.mark_price > 0) & (df.iv > 0)]
        f = df.index_price * np.exp(cal.basis * df["T"] / 365)
        df["otm"] = np.where(df.call, df.K >= f, df.K < f)
        df["ad"] = np.abs(delta(f, df.K, df["T"] / 365, df.iv / 100, df.call.values))
        df["hs"] = (df.price - df.mark_price).abs() / df.mark_price
        o = df[df.otm]
        o = o.assign(db=pd.cut(o.ad, DBUCKETS, right=False, labels=False), tb=pd.cut(o["T"], TBUCKETS, right=False, labels=False))
        for (db, tb), q in o.dropna(subset=["db", "tb"]).groupby(["db", "tb"]):
            eff.append({"day": day, "coin": coin, "db": int(db), "tb": int(tb), "eff_hs": float(q.hs.median()),
                        "quoted_hs": float(cal.hs[int(db), int(tb)]), "n": len(q)})
        spot, dv = sim.fixing(coin, t0), sim.dvol_at(coin, t0)
        for tenor in (7, 28):
            T = tenor / 365
            fw = spot * np.exp(cal.basis * T)
            for is_call, which, sign, K in sim.legs_for(coin, "IC", 0.20, 0.05, fw, T, dv, cal, spot):
                exp = t0 + pd.Timedelta(days=tenor)
                q = df[(df.exp == exp) & (df.K == K) & (df.call == is_call)]
                put, call, half = sim.leg_values(np.array([K]), np.array([fw]), np.array([spot]), np.array([float(tenor)]),
                                                 np.array([dv]), cal)
                model_coin = float((call if is_call else put)[0]) / spot
                legs.append({"day": day, "coin": coin, "tenor": tenor, "leg": f"{'C' if is_call else 'P'}-{which}", "K": K,
                             "n_prints": len(q), "mark_med": float(q.mark_price.median()) if len(q) else np.nan,
                             "iv_med": float(q.iv.median()) if len(q) else np.nan, "model": model_coin,
                             "model_iv": float(sim.sigma(np.array([K]), np.array([fw]), np.array([float(tenor)]),
                                                         np.array([dv]), cal)[0][0]) * 100})
    e, lg = pd.DataFrame(eff), pd.DataFrame(legs)
    e.to_csv(OUT / "prints_eff_hs.csv", index=False)
    lg.to_csv(OUT / "prints_legs.csv", index=False)
    w = e.assign(wn=e.n).groupby(["coin", "tb", "db"]).apply(
        lambda g: pd.Series({"eff_hs": np.average(g.eff_hs, weights=g.n), "quoted_hs": g.quoted_hs.median(), "n": g.n.sum()}),
        include_groups=False)
    w.round(3).to_csv(OUT / "prints_eff_vs_quoted.csv")
    m = lg.dropna(subset=["mark_med"])
    m = m.assign(ratio=m.model / m.mark_med, ivgap=m.model_iv - m.iv_med)
    s = m.groupby(["coin", "tenor", "leg"]).agg(n=("ratio", "size"), ratio_med=("ratio", "median"),
                                                 ivgap_med=("ivgap", "median")).round(3)
    s.to_csv(OUT / "prints_model_vs_mark.csv")
    print(w.round(3).to_string()[:1800])
    print(s.to_string()[:1500])
