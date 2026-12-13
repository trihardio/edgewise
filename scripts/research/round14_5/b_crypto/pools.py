"""The live book's trade pools: swing (and intraday, reference) limit plans, Listing Decay Short, Delisting Notice Short.

Swing plans: round 10's stored walks (t_dec < 2026-10-01) + plans_ext.py's regenerated plans (t_dec >= 2026-10-01).
Every plan row, filled or not (unfilled = 0R). R = the bot's protect exit, 1x and 2x (round 10 convention).
LDS: round 11 lds_design + lds_holdout (no new listing in the live stretch: checked, out/lds_live_check.json).
DNS: round 11 dns_trades, delistings only (the live rule leaves tags out) + live_dns.py's rows.
Signal day = the last closed day at the decision (floor(t) - 1 day), the label that gates the decision.
Cached in out/pools.pkl.
"""
from __future__ import annotations

import glob
import pickle

import numpy as np
import pandas as pd

import bc

START = pd.Timestamp("2026-10-01", tz="UTC")
R10 = bc.RES / "crypto_round10" / "limit_plans"
R11 = bc.RES / "crypto_round11" / "sizing_book"
CACHE = bc.OUT / "pools.pkl"


def _day(ts) -> pd.Series:
    return pd.to_datetime(ts, utc=True).dt.floor("D") - pd.Timedelta("1D")


def limit_pool(kind: str) -> pd.DataFrame:
    cols = ["coin", "side", "t_dec", "filled", "prot_r1", "prot_r2", "prot_x", "prot_why"]
    parts = []
    for part in ("design", "holdout"):
        for f in glob.glob(str(R10 / f"walk_{kind}_{part}" / "*.parquet")):
            d = pd.read_parquet(f)
            if d.empty:
                continue
            for c in cols:
                if c not in d:
                    d[c] = np.nan
            parts.append(d[cols])
    d = pd.concat(parts, ignore_index=True)
    d["filled"] = d["filled"].astype(bool)
    assert not d.loc[d.filled, "prot_r1"].isna().any()
    d = d.rename(columns={"prot_r1": "r1", "prot_r2": "r2", "prot_x": "x_ts", "prot_why": "why"})
    if kind == "swing":
        d = d[pd.to_datetime(d["t_dec"], unit="s", utc=True) < START]
        n = pd.read_parquet(bc.OUT / "plans_ext.parquet")
        n = pd.DataFrame({"coin": n["coin"], "side": n["side"], "t_dec": n["t_dec"], "filled": n["L_prot_filled"].astype(bool),
                          "r1": n["L_prot_r"], "r2": n["L_prot2_r"], "x_ts": n["L_prot_exit_ts"], "why": n["L_prot_reason"]})
        d = pd.concat([d, n], ignore_index=True)
    d.loc[~d.filled, ["r1", "r2"]] = 0.0
    t = pd.to_datetime(d["t_dec"], unit="s", utc=True)
    d["day"] = _day(t)
    x = pd.to_datetime(d["x_ts"], unit="s", utc=True).where(d.filled, t)
    d["xday"] = x.dt.floor("D")
    d["open_end"] = d.filled & (d["why"] == 2)
    return d[["coin", "side", "t_dec", "day", "xday", "filled", "r1", "r2", "open_end"]].reset_index(drop=True)


def lds() -> pd.DataFrame:
    x = pd.concat([pd.read_parquet(R11 / "lds_design.parquet"), pd.read_parquet(R11 / "lds_holdout.parquet")])
    e, q = pd.to_datetime(x["entry_time"], utc=True), pd.to_datetime(x["exit_time"], utc=True)
    return pd.DataFrame({"coin": x["coin"].to_numpy(), "day": _day(e).to_numpy(), "xday": q.dt.floor("D").to_numpy(),
                         "r1": x["r"].to_numpy(float), "r2": x["r_2x"].to_numpy(float)})


def dns() -> pd.DataFrame:
    x = pd.read_parquet(R11 / "dns_trades.parquet")
    x = x[x["delisting_only"].astype(bool)]
    e, q = pd.to_datetime(x["entry_time"], utc=True), pd.to_datetime(x["exit_time"], utc=True)
    d = pd.DataFrame({"coin": x["coin"].to_numpy(), "day": _day(e).to_numpy(), "xday": q.dt.floor("D").to_numpy(),
                      "r1": x["r"].to_numpy(float), "r2": x["r_2x"].to_numpy(float)})
    lv = pd.read_csv(bc.OUT / "dns_live.csv").dropna(subset=["R_1x"])
    if len(lv):
        e = pd.to_datetime(lv["entry"], utc=True)
        d = pd.concat([d, pd.DataFrame({"coin": lv["coin"], "day": _day(e), "xday": pd.to_datetime(lv["exit"], utc=True).dt.floor("D"),
                                        "r1": lv["R_1x"], "r2": lv["R_2x"]})], ignore_index=True)
    return d


def build(refresh: bool = False) -> dict:
    if CACHE.exists() and not refresh:
        return pickle.loads(CACHE.read_bytes())
    P = {"swing": limit_pool("swing"), "intraday": limit_pool("intraday"), "lds": lds(), "dns": dns()}
    CACHE.write_bytes(pickle.dumps(P))
    return P


if __name__ == "__main__":
    P = build(refresh=True)
    for k, v in P.items():
        f = v["filled"].mean() if "filled" in v else 1.0
        print(k, len(v), "filled", round(float(f), 3), v["day"].min().date(), v["day"].max().date())
