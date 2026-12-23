"""Shared coin panel: Binance spot daily open to open returns (dead pairs included), perp returns with funding for shorts, and Coin Metrics figures per coin."""
import re, numpy as np, pandas as pd
from lib import D, H
T = H.parents[1] / "round19/trend/data"; L = np.log
FIX = {"avaxc": "AVAX", "avaxp": None, "avaxx": None, "ae_eth": None, "bnb_eth": None, "aion_eth": None, "btm_eth": None, "eos_eth": None, "trx_eth": None, "nas_eth": None, "icx_eth": "ICX", "lrc_eth": "LRC", "matic_eth": "MATIC", "pol_eth": "POL",
       "vet_eth": "VET", "zil_eth": "ZIL", "qtum_eth": "QTUM", "shib_eth": "SHIB", "rev_eth": None, "bsv": "BCHSV", "flow_evm": None, "gnt": None, "sai": None, "ftt": "FTT", "mkr": "MKR", "wnxm": "WNXM", "ht": None, "gas": "GAS"}


def spot(cols=None):
    P = {k: pd.read_parquet(T / f"spotx_{k}.parquet", columns=cols).astype("float32") for k in ("open", "close", "qv")}
    for x in P.values(): x.index = x.index.tz_localize(None).astype("datetime64[ns]")
    return P["open"], P["close"], P["qv"]


def rets(o, c): return (o.shift(-1) / o - 1).fillna(c / o - 1).clip(-.95, 3)                       # day d: open d to open d+1; a dead pair ends at its last close


def perp(cols):
    """Daily perp return and funding paid by longs, for the pairs given (BTCUSDT names)."""
    import pyarrow.parquet as pq
    have = set(pq.ParquetFile(T / "p4_open.parquet").schema_arrow.names); m = {f"binance:{c}": c for c in cols if f"binance:{c}" in have}
    o = pd.read_parquet(T / "p4_open.parquet", columns=list(m)).rename(columns=m); f = pd.read_parquet(T / "p4_fund.parquet", columns=list(m)).rename(columns=m)
    for x in (o, f): x.index = x.index.tz_localize(None).astype("datetime64[ns]")
    o = o[o.index.hour == 0].astype("float32"); return o.shift(-1) / o - 1, f.groupby(f.index.normalize()).sum().astype("float32")


def chain(have):
    """{pair: Coin Metrics frame} for coins that trade on Binance spot."""
    F = {}
    for p in sorted((D / "cm").glob("*.parquet")):
        a = p.stem; k = FIX.get(a, re.sub(r"_eth$", "", a).upper())
        if k is None or a.startswith("usd") or k + "USDT" not in have: continue
        f = pd.read_parquet(p).set_index("day").sort_index(); f = f[~f.index.duplicated()]; f.index = f.index.astype("datetime64[ns]"); F.setdefault(k + "USDT", f)
    return F
