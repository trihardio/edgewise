"""Daily panels for the carry lab, one parquet a field: data/p_<venue>_<field>.parquet, coins as columns (BTC, PEPE, ...).
Venues: bn (Binance USDT perp), by (Bybit), hl (Hyperliquid), okx, gate, spot (Binance spot).
Fields: o open at 00:00 UTC, h high, l low, c close (the last trade before the next 00:00), q dollar volume, f funding paid in (d 00:00, d+1 00:00].
Prices are for one coin: a 1000PEPE contract is divided by 1000. Usage: panel.py [venue ...]"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
D = HERE / "data"
R = HERE.parents[1]
ROOT = HERE.parents[3]
IDX = pd.date_range("2019-12-01", "2026-12-22", tz="UTC")
MULT = {"1000000": 1e6, "10000": 1e4, "1000": 1e3, "1M": 1e6}


def base(s):
    """1000PEPE -> (PEPE, 1000); kPEPE (Hyperliquid) -> (PEPE, 1000)."""
    if s[0] == "k" and s[1:].isupper():
        return s[1:], 1e3
    for p, m in MULT.items():
        if s.startswith(p) and len(s) > len(p):
            return s.removeprefix(p), m
    return s, 1.0


def day(i):
    i = pd.DatetimeIndex(i)
    return i.tz_localize("UTC") if i.tz is None else i.tz_convert("UTC")


def paid(rate):
    """Sum of the stamps in (d, d+1]: the 00:00 stamp belongs to the day that just ended."""
    k = (day(rate.index).round("min") - pd.Timedelta(minutes=1)).floor("D")
    return rate.groupby(k).sum()


def put(venue, bars, fund):
    out = {f: {} for f in "ohlcqf"}
    for s, b in bars.items():
        k, m = base(s)
        if k in out["o"] and b.quote_volume.sum() < out["q"][k].sum():
            continue                                                    # two contracts of one coin: keep the traded one
        for f, c in zip("ohlc", ("open", "high", "low", "close")):
            out[f][k] = b[c].where(b[c] > 0) / m
        out["q"][k] = b.quote_volume
        if s in fund:
            out["f"][k] = fund[s]
    for f, d in out.items():
        if d:
            d = {k: v[~v.index.duplicated(keep="last")] for k, v in d.items()}
            pd.DataFrame(d).reindex(IDX).astype(np.float32 if f == "q" else np.float64).to_parquet(D / f"p_{venue}_{f}.parquet")
    x = pd.DataFrame(out["o"])
    print(venue, x.shape[1], "coins", len(out["f"]), "with funding", x.index.min().date(), x.index.max().date(), flush=True)


def bn():
    P = {f: pd.read_parquet(R / f"round17/data/{f}.parquet") for f in ("open", "high", "low", "close", "qv", "fund_pnl")}
    n = [c for c in P["open"] if c.startswith("binance:") and c.isascii()]
    bars = {c[8:-4]: pd.DataFrame(dict(open=P["open"][c], high=P["high"][c], low=P["low"][c], close=P["close"][c], quote_volume=P["qv"][c])).dropna(subset="open") for c in n}
    put("bn", bars, {c[8:-4]: P["fund_pnl"][c].dropna() for c in n if c in P["fund_pnl"]})


def spot():
    bars = {}
    for f in sorted((ROOT / "data/cache/binance_vision/spot_1d").glob("*USDT.parquet")):
        d = pd.read_parquet(f, columns=["open", "high", "low", "close", "quote_volume"])
        d.index = day(d.index)
        bars[f.stem[:-4]] = d.astype(float)
    put("spot", bars, {})


def by():
    V = R / "round17/venue/data"
    bars, fund = {}, {}
    for f in sorted((V / "bybit_1d").glob("*USDT.parquet")):
        d = pd.read_parquet(f)
        d.index = day(d.index)
        bars[f.stem[:-4]] = d
        g = V / "bybit_fund" / f.name
        if g.exists():
            r = pd.read_parquet(g).rate
            fund[f.stem[:-4]] = paid(r)
    put("by", bars, fund)


def hl():
    V = R / "round17/venue/data"
    bars, fund = {}, {}
    for f in sorted((V / "hl_1d_all").glob("*.parquet")):
        d = pd.read_parquet(f)
        d.index = day(d.index)
        d["quote_volume"] = d.volume * d.close
        bars[f.stem] = d
    for f in sorted((V / "hl_fund_all").glob("*.parquet")):
        r = pd.read_parquet(f).rate
        fund[f.stem] = paid(r)
    put("hl", bars, fund)


def okx():
    bars, fund = {}, {}
    for f in sorted((D / "okx_fund").glob("*.parquet")):
        d = pd.read_parquet(f)
        t = pd.to_datetime(d["funding_time"], unit="ms", utc=True)
        r = pd.Series(pd.to_numeric(d["funding_rate"], errors="coerce").to_numpy(), index=pd.DatetimeIndex(t)).dropna()
        fund[f.stem] = paid(r[~r.index.duplicated()].sort_index())
        g = D / "okx_px" / f.name
        if g.exists():
            bars[f.stem] = pd.read_parquet(g)
    put("okx", bars, fund)
    pd.DataFrame(fund).reindex(IDX).to_parquet(D / "p_okx_f.parquet")      # dead coins too: funding known, own candles not


def gate():
    bars, fund = {}, {}
    for f in sorted((D / "gate_px").glob("*.parquet")):
        d = pd.read_parquet(f).drop_duplicates("t")
        d.index = pd.to_datetime(d.pop("t"), unit="s", utc=True)
        d["quote_volume"] = np.nan                                          # contracts, not dollars: size per contract is not in the file
        bars[f.stem] = d.sort_index()
        g = D / "gate_fund" / f.name
        if g.exists():
            r = pd.read_parquet(g).drop_duplicates("t")
            fund[f.stem] = paid(pd.Series(r.rate.to_numpy(float), index=pd.to_datetime(r.t, unit="s", utc=True)).sort_index())
    put("gate", bars, fund)


if __name__ == "__main__":
    for v in sys.argv[1:] or ["bn", "spot", "by", "hl"]:
        globals()[v]()
