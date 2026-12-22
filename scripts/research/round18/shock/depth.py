"""Depth-collapse guard on 2023, the only design year of bookDepth. Kill rule in PLAN.md. depth.py"""
import io, zipfile, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
import events as V
from flow import fwd
H = V.H
C = H / "cache/depth"; K = H / "cache/depth_coin"; K.mkdir(exist_ok=True)


def coin_day(a):
    """Median quote depth within 1% over the last 10 minutes of day d (UTC) for one coin."""
    s, d = a; p = K / f"{s}-{d}.txt"
    if not p.exists():
        try:
            with urllib.request.urlopen(f"https://data.binance.vision/data/futures/um/daily/bookDepth/{s}/{s}-bookDepth-{d}.zip", timeout=60) as r: z = zipfile.ZipFile(io.BytesIO(r.read()))
            x = pd.read_csv(z.open(z.namelist()[0])); x = x[x.percentage.isin([-1, 1])]
            t = pd.to_datetime(x.timestamp, format="mixed"); x = x[t >= t.max().normalize() + pd.Timedelta(hours=23, minutes=50)]
            v = x.groupby("timestamp").notional.sum().median()
        except urllib.error.HTTPError as e:
            if e.code != 404: raise
            v = np.nan
        p.write_text(str(v))
    return float(p.read_text())


def split(nm, y, low, unit):
    a, b = y[low].dropna(), y[~low].dropna()
    se = (a.var() / max(len(a), 1) + b.var() / len(b)) ** .5
    return dict(cell=nm, n_low=len(a), low=a.mean(), n_other=len(b), other=b.mean(), diff=a.mean() - b.mean(), t=(a.mean() - b.mean()) / se, unit=unit)


if __name__ == "__main__":
    D = pd.concat([pd.read_parquet(p) for p in sorted(C.glob("*.parquet"))]).sort_index()
    q = (D.nm1 + D.n1).dropna()                                                # half the files stop minutes before midnight
    h = pd.read_parquet(H / "cache/flow_design.parquet")["2023":]
    at = q.reindex(h.index + pd.Timedelta(hours=1), method="ffill", tolerance=pd.Timedelta(minutes=15)).set_axis(h.index)          # depth at the close of the hour
    day = at[at.index.hour == 23].dropna()
    rk = day.rolling(30, min_periods=15).apply(lambda v: (v[:-1] < v[-1]).mean(), raw=True)
    drop = at / at.rolling(24, min_periods=12).median().shift(1) - 1
    d = h.pnl.groupby(h.index.floor("D")).sum() * 100
    key = lambda s: s.set_axis(s.index.floor("D") + pd.Timedelta(days=1)).reindex(d.index)  # noqa: E731  known at 00:00
    R, dr = key(rk), key(drop[drop.index.hour == 23])
    ok = R.notna(); sd = d[ok].std(); rows = []
    rows.append(split("book day, BTC depth lowest tenth (JUDGED)", d[ok], R[ok] <= .1, "% of account a day"))
    rows.append(split("book day, lowest fifth", d[ok], R[ok] <= .2, "% of account a day"))
    y = pd.Series(fwd(h.pnl.to_numpy(), 24) * 100, h.index)
    ev = V.dedupe((drop <= -.4).to_numpy()); m = pd.Series(False, h.index); m.iloc[ev] = True
    rows.append(split("book next 24h after BTC depth falls 40%+ in an hour of any kind", y, m, "% of account"))
    t = pd.read_parquet(H.parents[1] / "round17/listing/out/design_v0.parquet"); t = t[(t.time >= "2023-01-16") & (t.time < "2024-01-01")].copy()
    t = t[t.exit_time < "2024-07-01"]
    t["rk"] = R.reindex(t.time).to_numpy(); u = t[t.rk.notna()]
    rows.append(split("listing short, BTC depth lowest tenth (JUDGED)", u.R, u.rk <= .1, "R a trade")); rows.append(split("listing short, lowest fifth", u.R, u.rk <= .2, "R a trade"))
    b = t[t.exchange == "binance"]
    jobs = [(r.sym, str((r.time - pd.Timedelta(days=k)).date())) for r in b.itertuples() for k in range(1, 10)]
    with ThreadPoolExecutor(6) as ex: v = np.array(list(ex.map(coin_day, jobs))).reshape(len(b), 9)
    rel = pd.Series(v[:, 0] / np.nanmedian(v[:, 1:], axis=1), b.index); g = rel.notna()
    rows.append(split("listing short, the coin's own depth 40%+ under its 8-day median", b.R[g], rel[g] <= .6, "R a trade"))
    rows.append(split("listing short, own depth in the lowest third of trades", b.R[g], rel[g] <= rel[g].quantile(1 / 3), "R a trade"))
    r = pd.DataFrame(rows); r.to_csv(H / "out/depth_2023.csv", index=False)
    print(f"days with depth {ok.sum()}, book daily sd {sd:.2f}% -> kill line {-.1*sd:.3f}% a day; listing kill line -0.1R; depth-fall events {len(ev)}")
    print(r.round(3).to_string(index=False))
    # is the stand-in (range per volume) the same thing as thin depth?
    M = V.Mkt("design"); L = V.market(M)["LIQ"]; i = M.idx[L]; i = i[i >= "2023-02"]
    print("BTC depth against its 24h median at LIQ events: median %.0f%% (all hours %.0f%%), n %d" % (drop.reindex(i).median() * 100, drop.median() * 100, len(i)))
