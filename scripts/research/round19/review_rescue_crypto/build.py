"""Hourly opens, 4h closes, daily quote volume and hourly funding for every Binance coin perp, from the round 16 raw files.
Axis runs to 2026-12-31 so December can be appended. Dead coins are in; series end at the last traded bar."""
import json
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent
R = H.parent.parent / "round16/p2_data"
T0 = pd.Timestamp("2020-01-01", tz="UTC")
NH = int((pd.Timestamp("2027-01-01", tz="UTC") - T0) / pd.Timedelta(hours=1))
hr = lambda ix: ((ix - T0) / pd.Timedelta(hours=1)).to_numpy()

if __name__ == "__main__":
    u = pd.read_csv(R / "universe.csv", parse_dates=["first_traded_bar", "last_traded_bar"])
    u = u[(u.exchange == "binance") & ~u.not_a_coin].reset_index(drop=True)
    N = len(u); syms = u.symbol.tolist()
    O = np.full((NH, N), np.nan, "f4"); C4 = np.full((NH // 4, N), np.nan, "f4")
    QV = np.full((NH // 24, N), np.nan, "f4"); F = np.zeros((NH, N), "f4"); last = np.zeros(N, int); nofund = []
    for j, r in u.iterrows():
        d = pd.read_parquet(R / f"binance/1h/{r.symbol}.parquet", columns=["open", "close", "quote_volume"])
        d = d[(d.index >= r.first_traded_bar) & (d.index <= r.last_traded_bar)]
        i = hr(d.index).round().astype(int)
        O[i, j] = d.open; last[j] = i[-1]
        c = np.full(NH, np.nan); c[i] = d.close; q = np.zeros(NH); q[i] = d.quote_volume
        C4[:, j] = pd.DataFrame(c.reshape(-1, 4)).ffill(axis=1).iloc[:, 3]   # last trade inside the bar
        QV[:, j] = q.reshape(-1, 24).sum(1); QV[: i[0] // 24, j] = np.nan; QV[i[-1] // 24 + 1:, j] = np.nan
        p = R / f"binance/funding/{r.symbol}.parquet"
        if p.exists():
            f = pd.read_parquet(p)["rate"]; k = hr(f.index).round().astype(int); ok = (k >= 0) & (k < NH)
            np.add.at(F[:, j], k[ok], f.to_numpy()[ok])
        else:
            nofund.append(r.symbol)
    np.savez(H / "data/raw.npz", O=O, C4=C4, QV=QV, F=F, last=last, first=hr(pd.DatetimeIndex(u.first_traded_bar)).astype(int))
    json.dump(syms, open(H / "data/syms.json", "w")); print(N, "coins; no funding:", nofund)
