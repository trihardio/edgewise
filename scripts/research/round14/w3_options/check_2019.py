"""PREREG D1 check (ii): is the smile's shape relative to a 30-day variance index stable from 2019 to 2024-26?
A VIX-style 30-day index (two expiries bracketing 30 days, out-of-the-money mark prices x forward) is computed
(1) on today's live Deribit book, to compare with today's DVOL (method check), and (2) on the three Tardis snapshots
of 2019; k = mark IV / index at |delta| 0.05, 0.20, 0.50 and tenor 7 and 28 days is then set beside the pooled
2024-26 k of the prints. Run: .venv/bin/python -I check_2019.py -> out/check_2019.csv
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from calib import DGRID, TGRID, load_snap, smile_rows  # noqa: E402
from common import CACHE, DERIBIT, OUT, get_json  # noqa: E402

MON = {m: i for i, m in enumerate(["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], 1)}


def var_index(ch: pd.DataFrame) -> float:
    """ch: one coin's chain with columns K, call, mark (coin), F (per expiry), T (days)."""
    out = []
    for T, e in ch[(ch["T"] > 2)].groupby("T"):
        F = float(e.F.iloc[0])
        ks = np.sort(e.K.unique())
        below = ks[ks <= F]
        if not len(below) or len(ks) < 6:
            continue
        k0 = below.max()
        q = {}
        for k in ks:
            c = e[(e.K == k) & e.call].mark
            p = e[(e.K == k) & ~e.call].mark
            if k < k0 and len(p):
                q[k] = float(p.iloc[0]) * F
            elif k > k0 and len(c):
                q[k] = float(c.iloc[0]) * F
            elif k == k0 and len(c) and len(p):
                q[k] = (float(c.iloc[0]) + float(p.iloc[0])) / 2 * F
        kk = np.array(sorted(q))
        if len(kk) < 6:
            continue
        dk = np.gradient(kk)
        t = T / 365
        var = 2 / t * np.sum(dk / kk**2 * np.array([q[k] for k in kk])) - (F / k0 - 1) ** 2 / t
        out.append((T, var))
    s = pd.DataFrame(out, columns=["T", "var"]).sort_values("T")
    lo, hi = s[s["T"] <= 30].tail(1), s[s["T"] > 30].head(1)
    if not len(lo) or not len(hi):
        return np.nan
    t1, v1, t2, v2 = float(lo["T"].iloc[0]), float(lo["var"].iloc[0]), float(hi["T"].iloc[0]), float(hi["var"].iloc[0])
    w = (t2 - 30) / (t2 - t1)
    return 100 * np.sqrt((t1 * v1 * w + t2 * v2 * (1 - w)) / 30)


def live(coin: str) -> tuple[float, float]:
    rows = get_json(DERIBIT, "get_book_summary_by_currency", {"currency": coin, "kind": "option"})
    now = pd.Timestamp.now(tz="UTC")
    rec = []
    for r in rows:
        _, d, k, t = r["instrument_name"].split("-")
        exp = pd.Timestamp(year=2000 + int(d[-2:]), month=MON[d[-5:-2]], day=int(d[:-5]), hour=8, tz="UTC")
        if r.get("mark_price") and r.get("underlying_price"):
            rec.append({"K": float(k), "call": t == "C", "mark": r["mark_price"], "F": r["underlying_price"],
                        "T": round((exp - now).total_seconds() / 86400, 4)})
    ch = pd.DataFrame(rec)
    ch["F"] = ch.groupby("T").F.transform("median")
    dv = get_json(DERIBIT, "get_volatility_index_data", {"currency": coin, "resolution": "60",
                                                          "start_timestamp": int((now - pd.Timedelta(hours=3)).timestamp() * 1000),
                                                          "end_timestamp": int(now.timestamp() * 1000)})["data"][-1][4]
    return var_index(ch), float(dv)


if __name__ == "__main__":
    res = []
    for coin in ("BTC", "ETH"):
        mine, dv = live(coin)
        res.append({"what": "live book now", "coin": coin, "my_index": round(mine, 2), "dvol": round(dv, 2)})
    pk = pd.read_csv(OUT / "calib_k_pooled.csv")
    for day in sorted(pd.Timestamp(p.stem, tz="UTC") for p in (CACHE / "tardis").glob("*.csv")):
        df = load_snap(day)
        rows = pd.DataFrame(smile_rows(df))
        for coin in ("BTC", "ETH"):
            g = df[(df.coin == coin) & (df.mark_price > 0)]
            ch = pd.DataFrame({"K": g.strike_price, "call": g.type == "call", "mark": g.mark_price,
                               "F": g.groupby("expiration").underlying_price.transform("median"), "T": g["T"].round(4)})
            idx = var_index(ch)
            r = rows[rows.coin == coin]
            for side in ("put", "call"):
                for d in (0.05, 0.20, 0.50):
                    q = r[(r.side == side) & (r.d == d)].sort_values("T")
                    for T in (7, 28):
                        iv = float(np.interp(T, q["T"], q["iv"])) if len(q) else np.nan
                        k24 = float(pk[(pk.coin == coin) & (pk.side == side) & (pk.d == d) & (pk["T"] == T)].k.iloc[0])
                        res.append({"what": str(day.date()), "coin": coin, "my_index": round(idx, 2), "side": side,
                                    "d": d, "T": T, "k2019": round(iv / idx, 3), "k2024_26": round(k24, 3)})
    out = pd.DataFrame(res)
    out.to_csv(OUT / "check_2019.csv", index=False)
    print(out.head(2).to_string())
    print(out[out.d == 0.2].groupby(["coin", "side", "T"])[["k2019", "k2024_26"]].mean().round(3).to_string())
    print(out[out.d == 0.05].groupby(["coin", "side", "T"])[["k2019", "k2024_26"]].mean().round(3).to_string())
