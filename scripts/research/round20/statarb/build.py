"""Hourly panel of every USDT perp that was ever in the top 150 by volume (Binance, plus Bybit-only coins), dead coins cut at their last
traded bar. Arrays are [coin, hour] float32 in data/<field>.npy; hour 0 = 2019-12-01 00:00 UTC. fund = rate stamped at that hour."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; R = HERE.parents[1]
sys.path[:0] = [str(R/"round17/listing"), str(R/"round16/p2_data")]
import lib, panel
T0, T1 = pd.Timestamp("2019-12-01", tz="UTC"), pd.Timestamp("2026-12-01", tz="UTC")
idx = pd.date_range(T0, T1, freq="h", inclusive="left")
F = ["open", "high", "low", "close", "qv", "taker", "fund"]
if __name__ == "__main__":
    u = panel.universe(); t = lambda s: s.astype(str) == "True"
    u = u[t(u.use_series) & ~t(u.exclude_suggested) & ~t(u.not_a_coin)]
    r = panel.ranks(); ok = set(zip(u.exchange, u.symbol)); r = r[[x in ok for x in zip(r.exchange, r.symbol)]].copy()
    r["rk"] = r.groupby("month")["rank"].rank(); keep = set(zip(r[r.rk <= 150].exchange, r[r.rk <= 150].symbol))
    u = u[[x in keep for x in zip(u.exchange, u.symbol)]].reset_index(drop=True)
    M = {f: np.lib.format.open_memmap(HERE/f"data/{f}.npy", "w+", np.float32, (len(u), len(idx))) for f in F}
    src = []
    for i, x in u.iterrows():
        d = panel.load(x.symbol, "1h", x.exchange).rename(columns={"quote_volume": "qv"}); d.index = d.index.as_unit("us"); d = d[~d.index.duplicated()]
        if "taker" not in d: d["taker"] = np.nan
        ff = lib.funding(x.exchange, x.symbol); src.append(int(ff is not None and len(ff) > 0))
        if not src[-1]: ff = lib.fallback_funding(d.index[0], d.index[-1])
        g = ff.copy(); g.index = pd.DatetimeIndex(g.index).as_unit("us").round("h"); g = g.groupby(level=0).sum()
        d = d.reindex(idx.as_unit("us")); d["fund"] = g.reindex(d.index).fillna(0).where(d.close.notna())
        for f in F: M[f][i] = d[f].to_numpy(np.float32)
    u["fund_real"] = src; u["cls"] = [lib.coin_class(s) for s in u.symbol]; u["fee"] = [lib.FEE[e] for e in u.exchange]
    u["slip"] = [lib.slip_of(s) for s in u.symbol]
    u[["exchange", "symbol", "cls", "fee", "slip", "dead", "first_traded_bar", "last_traded_bar", "fund_real", "listed_on_both"]].to_csv(HERE/"data/coins.csv", index=False)
    print(len(u), len(idx), u.cls.value_counts().to_dict(), u.exchange.value_counts().to_dict(), "dead", int(t(u.dead).sum()), "real funding", sum(src))
