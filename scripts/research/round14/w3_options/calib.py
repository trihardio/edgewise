"""Calibration from the Tardis snapshots (00:00 UTC on the 1st of each month): smile ratio k = mark IV / DVOL by side,
|delta| and tenor; quoted half-spreads by coin, |delta| bucket and tenor bucket; forward basis; strike spacing.
Also loads the Deribit series. No P&L here.

Run: .venv/bin/python -I scripts/research/round14/w3_options/calib.py  -> out/calib_*.csv, out/data_checks.txt
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from common import CACHE, OUT  # noqa: E402

COINS = ("BTC", "ETH")
DGRID = np.array([0.02, 0.03, 0.05, 0.075, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50])
TGRID = np.array([1, 2, 4, 7, 10, 14, 21, 28, 35, 45], dtype=float)
DBUCKETS = [0.0, 0.04, 0.08, 0.15, 0.25, 0.40, 0.61]
TBUCKETS = [0.0, 10.0, 60.0]


def series() -> dict[str, dict[str, pd.Series]]:
    out: dict[str, dict[str, pd.Series]] = {}
    for c in COINS:
        d = pd.read_csv(CACHE / f"delivery_{c}.csv", index_col=0, parse_dates=True).iloc[:, 0]
        v = pd.read_csv(CACHE / f"dvol_1h_{c}.csv", index_col=0, parse_dates=True).iloc[:, 0]
        p = pd.read_csv(CACHE / f"perp_1h_{c}.csv", index_col=0, parse_dates=True).iloc[:, 0]
        out[c] = {"delivery": d, "dvol": v, "perp": p}
    return out


def load_snap(day: pd.Timestamp) -> pd.DataFrame:
    df = pd.read_csv(CACHE / "tardis" / f"{day.date()}.csv")
    df["coin"] = df.symbol.str[:3]
    df["T"] = (df.expiration / 1e6 - day.timestamp()) / 86400.0
    for c in ("bid_price", "ask_price", "mark_price", "mark_iv", "delta", "underlying_price", "strike_price"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def smile_rows(df: pd.DataFrame) -> list[dict]:
    """Mark IV at fixed |delta| per expiry, out-of-the-money side only (puts for the put side, calls for calls)."""
    rows = []
    for (coin, exp), g in df[(df["T"] > 0.5) & (df["T"] < 70) & (df.mark_iv > 0)].groupby(["coin", "expiration"]):
        T = float(g["T"].iloc[0])
        for side, sub in (("put", g[(g.type == "put") & (g.delta < 0) & (g.delta > -0.55)]),
                          ("call", g[(g.type == "call") & (g.delta > 0) & (g.delta < 0.55)])):
            sub = sub.assign(ad=sub.delta.abs()).sort_values("ad")
            if len(sub) < 4:
                continue
            iv = np.interp(DGRID, sub.ad.values, sub.mark_iv.values)  # flat beyond the listed deltas
            rows += [{"coin": coin, "T": T, "side": side, "d": d, "iv": x} for d, x in zip(DGRID, iv)]
    return rows


def ktable(snap_rows: pd.DataFrame, dvol: float) -> pd.DataFrame:
    """k(side, d, Tgrid) for one coin and snapshot: IV interpolated linearly in T across expiries, flat outside."""
    out = []
    for (side, d), g in snap_rows.groupby(["side", "d"]):
        g = g.sort_values("T")
        iv = np.interp(TGRID, g["T"].values, g["iv"].values)
        out += [{"side": side, "d": d, "T": t, "k": x / dvol} for t, x in zip(TGRID, iv)]
    return pd.DataFrame(out)


if __name__ == "__main__":
    S = series()
    months = sorted(pd.Timestamp(p.stem, tz="UTC") for p in (CACHE / "tardis").glob("*.csv"))
    ks, hs, bs, steps, checks = [], [], [], [], []
    for day in months:
        df = load_snap(day)
        rows = pd.DataFrame(smile_rows(df))
        for c in COINS:
            g = df[df.coin == c]
            spot = S[c]["perp"].get(day, np.nan)
            dv = S[c]["dvol"].get(day, np.nan)  # candle closing at 00:00
            two = g[(g.bid_price > 0) & (g.ask_price > 0) & (g.mark_price > 0)]
            checks.append({"day": day.date(), "coin": c, "n": len(g), "two_sided": len(two),
                           "mark_iv_med": g.mark_iv.median(), "spot": spot, "dvol": dv,
                           "fwd_near_over_spot": float(g.loc[g["T"].idxmin(), "underlying_price"] / spot) if len(g) else np.nan})
            near = g[(g["T"] > 3) & (g["T"] < 60)].drop_duplicates("expiration")
            if np.isfinite(spot) and len(near):
                b = np.log(near.underlying_price / spot) / (near["T"] / 365.0)
                bs.append({"day": day, "coin": c, "basis": float(b.median())})
            # strike spacing nearest the money for the nearest expiry with >= 10 strikes
            for _, e in g[g["T"] > 2].groupby("expiration"):
                ks_ = np.sort(e.strike_price.unique())
                if len(ks_) >= 10 and np.isfinite(spot):
                    near_k = ks_[np.argsort(np.abs(ks_ - spot))[:6]]
                    steps.append({"day": day, "coin": c, "spot": spot, "step": float(np.min(np.diff(np.sort(near_k))))})
                    break
            two = two.assign(ad=two.delta.abs(), hs=(two.ask_price - two.bid_price) / 2 / two.mark_price)
            two["db"] = pd.cut(two.ad, DBUCKETS, right=False, labels=False)
            two["tb"] = pd.cut(two["T"], TBUCKETS, right=False, labels=False)
            for (db, tb), q in two.dropna(subset=["db", "tb"]).groupby(["db", "tb"]):
                hs.append({"day": day, "coin": c, "db": int(db), "tb": int(tb), "hs": float(q.hs.median()), "n": len(q)})
            if np.isfinite(dv) and len(rows):
                kt = ktable(rows[rows.coin == c], dv)
                kt.insert(0, "coin", c)
                kt.insert(0, "day", day)
                ks.append(kt)
    pd.concat(ks).to_csv(OUT / "calib_k.csv", index=False)
    pd.DataFrame(hs).to_csv(OUT / "calib_hs.csv", index=False)
    pd.DataFrame(bs).to_csv(OUT / "calib_basis.csv", index=False)
    pd.DataFrame(steps).to_csv(OUT / "calib_steps.csv", index=False)
    pd.DataFrame(checks).to_csv(OUT / "data_checks_snapshots.csv", index=False)
    print("snapshots", len(months), "k rows", sum(len(k) for k in ks), "hs rows", len(hs))
