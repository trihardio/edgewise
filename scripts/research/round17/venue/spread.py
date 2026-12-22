"""Routes 1, 1h, 3, 4, 5: the same coin on two books, short where funding is dear, long where it is cheap.

Daily UTC. `fund[d]` = stamps paid in (d 00:00, d+1 00:00], so a position opened at 00:00 never earns the stamp of that minute.
The signal at d uses fund[d-1] and older. Marks and trades at the 00:00 open of each book. Files are cut at `end` while reading."""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
P2 = HERE.parents[1] / "round16/p2_data"
D = HERE / "data"
MAJ = {"BTC", "ETH"}
FEE = dict(binance=5e-4, bybit=5.5e-4, hl=4.5e-4, bnusdc=5e-4, byusdc=5.5e-4)
U = lambda s: pd.Timestamp(s, tz="UTC")  # noqa: E731


def one(kf, ff, end, daily=False):
    """Daily frame of one book: o h l qv fund, from hourly (or daily) bars and funding stamps before `end`."""
    tn = next(q for q in ("time", "t", "__index_level_0__") if q in pq.read_schema(kf).names)
    k = pd.read_parquet(kf, columns=["open", "high", "low", "close", "volume"] + ([] if "hl_" in str(kf) else ["quote_volume"]), filters=[(tn, "<", end)])
    if "quote_volume" not in k:
        k["quote_volume"] = k.volume * k.close
    f = pd.read_parquet(ff)
    f = f[f.index < end + pd.Timedelta(seconds=1)].rate
    if len(k) < 24 and not daily or not len(f):
        return None
    if daily:
        d = pd.DataFrame(dict(o=k.open, h=k.high, l=k.low, qv=k.quote_volume, o1=np.nan)).iloc[1:]                       # the first daily bar opens at the listing minute, not at 00:00
    else:
        day = k.index.floor("D")
        g = k.groupby(day)
        d = pd.DataFrame(dict(h=g.high.max(), l=g.low.min(), qv=g.quote_volume.sum()))
        d["o"] = k.open[k.index.hour == 0].set_axis(day[k.index.hour == 0])
        d["o1"] = k.open[k.index.hour == 1].set_axis(day[k.index.hour == 1])
        live = d.index[d.qv > 0]
        d = d[: live[-1]] if len(live) else d.iloc[:0]                              # cut the flat tail of a delisted perp
    d.loc[~(d.qv > 0), ["o", "h", "l", "o1"]] = np.nan                             # halted or not yet trading
    d["fund"] = f.groupby((f.index - pd.Timedelta(minutes=30)).floor("D")).sum()   # stamp at 00:00 belongs to the day before
    d["nf"] = f.groupby((f.index - pd.Timedelta(minutes=30)).floor("D")).size()
    return d


def panel(pairs, files, end, daily=(False, False)):
    """pairs: coin -> (name on A, name on B). files: ((bars dir, funding dir) for A, the same for B)."""
    out = {}
    for coin, names in pairs.items():
        fr = []
        for n, (kd, fd), dy in zip(names, files, daily):
            a, b = kd / f"{n}.parquet", fd / f"{n}.parquet"
            fr.append(one(a, b, end, dy) if a.exists() and b.exists() else None)
        if any(x is None or not len(x) for x in fr):
            continue
        j = fr[0].join(fr[1], how="inner", lsuffix="_a", rsuffix="_b")
        if len(j) < 30:
            continue
        r = (j.o_a / j.o_b).median()
        if not r > 0:
            print("no common days:", coin, names, len(j))
            continue
        scale = 10.0 ** round(np.log10(r))
        if abs(r / scale - 1) > .02 or ((j.o_a / j.o_b / scale - 1).abs() > .2).mean() > .05:
            print("not the same coin:", coin, names, round(r, 4))
            continue
        for q in ("o_b", "h_b", "l_b", "o1_b"):
            j[q] *= scale
        out[coin] = j
    cols = next(iter(out.values())).columns
    idx = pd.date_range(min(x.index[0] for x in out.values()), end, freq="D", inclusive="left")
    return {q: pd.DataFrame({c: x[q] for c, x in out.items()}).reindex(idx).astype("float32") for q in cols}


def binance_bybit(end, names=None, bars="bybit_1d"):
    import dl
    names = names or [f.stem for f in (P2 / "binance/funding").glob("*.parquet")]
    pairs = {s: (s, b) for s in names if (b := dl.bybit_name(s)) and (D / f"{bars}/{b}.parquet").exists() and (D / f"bybit_fund/{b}.parquet").exists()}
    return panel(pairs, ((P2 / "binance/1h", P2 / "binance/funding"), (D / bars, D / "bybit_fund")), end, (False, bars.endswith("1d")))


def eligible(P, n):
    """A coin counts from the first month whose point-in-time volume rank (Binance, bars before that month) is n or better. No later rank is used."""
    r = pd.read_parquet(P2 / "pit_rank.parquet")
    r = r[r.exchange == "binance"].pivot(index="month", columns="symbol", values="rank")
    m = (r.cummin().ffill() <= n)
    i = P["o_a"].index
    return m.reindex(columns=P["o_a"].columns, fill_value=False).reindex(i.strftime("%Y-%m")).set_axis(i).fillna(False).astype(bool)


def signal(P, N, min_qv=2e6):
    """Trailing funding difference a day (A minus B), known at 00:00, on days both books are liquid; and today's price gap."""
    s = (P["fund_a"] - P["fund_b"]).rolling(N, min_periods=N).mean().shift(1)
    liq = (P["qv_a"].rolling(30, min_periods=14).median().shift(1) >= min_qv) & (P["qv_b"].rolling(30, min_periods=14).median().shift(1) >= min_qv)
    if "elig" in P:
        liq &= P["elig"]
    return s.where(liq), P["o_a"] / P["o_b"] - 1


def side_cost(coins, a, b):
    """Cost of trading both legs once, as a share of one leg."""
    return pd.Series({c: FEE[a] + FEE[b] + 2 * (2e-4 if re.sub("USD[TC]$", "", c) in MAJ else 10e-4) for c in coins})


def emap(P, a, b, N=3, hs=(7, 14), end=None):
    """Edge map: what the next h days pay a holder of today's sign, by size of the trailing spread, before costs, in bps."""
    s, gap = signal(P, N)
    sg = np.sign(s)
    f = (P["fund_a"] - P["fund_b"])
    rows = []
    for h in hs:
        fw = f.rolling(h).sum().shift(-h + 1) * sg
        dg = -(gap.shift(-h) - gap) * sg
        for lo, hi in ((0, 1), (1, 2), (2, 4), (4, 8), (8, 16), (16, 1e9)):
            m = (s.abs() * 1e4 >= lo) & (s.abs() * 1e4 < hi) & fw.notna() & dg.notna()
            x, y = fw.where(m).stack().dropna() * 1e4, dg.where(m).stack().dropna() * 1e4
            if len(x) < 30:
                continue
            q = x.index.get_level_values(0).quarter % 2 == 1
            rows.append(dict(h=h, spread=f"{lo}-{hi:g}", n=len(x), coins=x.index.get_level_values(1).nunique(), fund=x.mean(), gap=y.mean(), edge=(x + y).mean(), med=(x + y).median(), odd=(x + y)[q].mean(), even=(x + y)[~q].mean(), win=((x + y) > 0).mean() * 100))
    return pd.DataFrame(rows)


def hl_name(s):
    b = s.removesuffix("USDT")
    return "k" + b[4:] if b.startswith("1000") else b


def binance_hl(end, tag="_design"):
    pairs = {s: (s, hl_name(s)) for s in (f.stem for f in (P2 / "binance/funding").glob("*.parquet")) if (D / f"hl_fund{tag}/{hl_name(s)}.parquet").exists()}
    return panel(pairs, ((P2 / "binance/1h", P2 / "binance/funding"), (D / f"hl_1d{tag}", D / f"hl_fund{tag}")), end, (False, True))


def usdc(venue, end):
    """USDT-margined (A) against USDC-margined (B) perp of one coin on one exchange."""
    if venue == "binance":
        pairs = {f.stem[:-1] + "T": (f.stem[:-1] + "T", f.stem) for f in (D / "bn_usdc_fund").glob("*.parquet")}
        return panel(pairs, ((P2 / "binance/1h", P2 / "binance/funding"), (D / "bn_usdc_1h", D / "bn_usdc_fund")), end)
    pairs = {f.stem[:-4] + "USDT": (f.stem[:-4] + "USDT", f.stem) for f in (D / "bybit_usdc_fund").glob("*PERP.parquet")}
    return panel(pairs, ((D / "bybit_1d", D / "bybit_fund"), (D / "bybit_usdc_1h", D / "bybit_usdc_fund")), end, (True, False))
