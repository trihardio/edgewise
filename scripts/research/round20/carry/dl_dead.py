"""Spot history from Gate's bulk files for coins its API no longer knows (pairs delisted since), so dead markets are in the test."""
import gzip, io
import pandas as pd
import dl, dl_spot, panel
D = dl.D
have = {f.stem for f in (D / "sp_gs").glob("*.parquet")}
L = [c for c in dl_spot.need() if c not in have]
q = {v: pd.read_parquet(D / f"p_{v}_q.parquet") for v in ("bn", "by", "hl")}


def one(c):
    f = D / f"sp_gs/{c}.parquet"
    m = set()
    for v in q.values():
        if c in v:
            x = v[c].dropna()
            m |= set((x[x > 0].index + pd.Timedelta(days=0)).strftime("%Y%m"))
    m = sorted(m)
    zp = lambda k: dl.get(f"https://download.gatedata.org/spot/candlesticks_1d/{k}/{c}_USDT-{k}.csv.gz")
    if not any(zp(m[i]) for i in {0, len(m) // 4, len(m) // 2, 3 * len(m) // 4, len(m) - 1}):
        return f"{c} never on Gate spot"
    x = [pd.read_csv(io.BytesIO(gzip.decompress(z)), header=None) for z in map(zp, m) if z]
    d = pd.concat(x)
    d.columns = ["t", "vol", "close", "high", "low", "open"][: d.shape[1]]
    d.index = pd.to_datetime(d.pop("t"), unit="s", utc=True)
    d["quote_volume"] = d["vol"] * d["close"]                               # these files count coins, not dollars
    d[~d.index.duplicated()].sort_index()[["open", "high", "low", "close", "quote_volume"]].astype(float).to_parquet(f)
    return f"{c} {len(d)} days {d.index[0].date()} {d.index[-1].date()} close {d.close.iloc[-1]} vol {d.vol.iloc[-1]}"


print(len(L), L, flush=True)
dl.pool(one, L, 4)
