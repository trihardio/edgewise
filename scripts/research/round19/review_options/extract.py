"""Independent rebuild, step 1. Raw hourly option bars -> (a) prints around each Friday entry, (b) daily near-money IV."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.special import ndtr
R = Path(__file__).resolve().parent; D = R.parent / "options/data"; O = R / "data"; O.mkdir(exist_ok=True)

def black(F, K, T, s, cp):  # price in coin (per unit of forward)
    v = s * np.sqrt(T); d1 = np.log(F / K) / v + v / 2
    return cp * (ndtr(cp * d1) - K / F * ndtr(cp * (d1 - v)))
def iv(p, F, K, T, cp):
    lo = np.full(len(p), .02); hi = np.full(len(p), 6.)
    for _ in range(45):
        m = (lo + hi) / 2; up = black(F, K, T, m, cp) < p; lo = np.where(up, m, lo); hi = np.where(up, hi, m)
    m = (lo + hi) / 2; return np.where((m < .03) | (m > 5.9), np.nan, m)

if __name__ == "__main__":
    TD, SUF = (O / "tape_open", "_open") if "open" in sys.argv else (D / "tape", "")
    for coin in ["BTC", "ETH"]:
        S = pd.read_parquet(D / f"perp_{coin}.parquet").perp
        W, A = [], []
        for f in sorted(TD.glob(f"{coin}_*.parquet")):
            exp = pd.Timestamp(f.stem[4:], tz="UTC") + pd.Timedelta(hours=8)
            d = pd.read_parquet(f, columns=["ticks", "open", "high", "low", "close", "volume", "name"])
            d["t"] = pd.to_datetime(d.ticks, unit="ms", utc=True).astype("datetime64[ns, UTC]")
            q = d.name.str.split("-", expand=True); d["K"] = q[2].str.replace("d", ".").astype(float); d["cp"] = np.where(q[3] == "C", 1, -1)
            d["S0"] = S.reindex(d.t - pd.Timedelta(hours=1)).values; d["S1"] = S.reindex(d.t).values
            d["exp"] = exp; d["ty"] = (exp - d.t).dt.total_seconds() / 86400 / 365
            d = d[(d.ty > 0.0005) & d.S1.notna()].drop(columns=["ticks", "name"])
            fri = d.t.dt.normalize() + pd.to_timedelta((4 - d.t.dt.dayofweek) % 7, unit="D")  # coming Friday
            h = (d.t - fri).dt.total_seconds() / 3600
            k = (h >= -24) & (h < 20) & ((exp - fri).dt.days >= 6) & ((exp - fri).dt.days <= 50)
            W.append(d[k].assign(fri=fri[k], h=h[k].astype("float32")))
            a = d[(d.t < "2021-07-01") & (np.abs(np.log(d.K / d.S1)) < .08) & (d.ty * 365 > 4) & (d.ty * 365 < 100)].copy()
            if len(a):
                a["iv"] = iv(a.close.values, a.S1.values, a.K.values, a.ty.values, a.cp.values)
                a["day"] = a.t.dt.normalize(); g = a.groupby(["day", "cp"]).iv.median().unstack().mean(axis=1, skipna=False)
                A.append(pd.DataFrame(dict(day=g.index, exp=exp, iv=g.values)))
        w = pd.concat(W); w.to_parquet(O / f"win_{coin}{SUF}.parquet"); pd.concat(A).to_parquet(O / f"atm_{coin}.parquet") if A else None; print(coin, len(w))
