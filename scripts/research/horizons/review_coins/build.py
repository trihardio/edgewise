"""Independent panel: one row per coin life and forecast day, features known at that close, outcomes for each span.
Written from PREREG.md; does not import coins.py, common.py or lemma."""
import glob
import json
import os

import numpy as np
import pandas as pd

D, OUT = "data/cache/binance_vision/", "scripts/research/horizons/review_coins/"
H = {"1d": 1, "1w": 7, "1m": 30, "3m": 91, "1y": 365, "3y": 1095}
L = 1210
LV = [.1, .25, .5, .75, .9]


def ew(r2, a, n0):
    """Weighted mean of the last L-1 squared moves with weights a**k; NaN before n0 moves."""
    v = r2.to_numpy()
    s, w = np.zeros(len(v)), np.zeros(len(v))
    ss = ww = 0.0
    for i in range(len(v)):
        ok = np.isfinite(v[i])
        ss, ww = ss * a + (v[i] if ok else 0), ww * a + ok
        if i >= L - 1 and np.isfinite(v[i - L + 1]):
            ss -= a ** (L - 1) * v[i - L + 1]
            ww -= a ** (L - 1)
        s[i], w[i] = ss, ww
    n = pd.Series(np.isfinite(v)).rolling(L - 1, min_periods=1).sum().to_numpy()
    return np.where(n >= n0, s / np.maximum(w, 1e-12), np.nan)


def main():
    pit = json.load(open(D + "pit_top250.json", encoding="utf-8"))
    listed = sorted(set(sum(pit.values(), [])))
    end = pd.Timestamp("2026-11-27", tz="UTC")
    btc = np.log(pd.read_parquet(D + "spot_1d/BTCUSDT.parquet", columns=["close"]).close)
    btc = btc.reindex(pd.date_range(btc.index[0], end, freq="D")).ffill()
    btcq = pd.read_parquet(D + "spot_1d/BTCUSDT.parquet", columns=["quote_volume"]).quote_volume.rolling(30, min_periods=10).sum()
    out = []
    small = []
    for s in listed:
        d = pd.read_parquet(D + f"spot_1d/{s}.parquet", columns=["open", "close", "quote_volume"])
        g = d.index.to_series().diff().dt.days.fillna(1)
        small += [(s, str(t.date()), int(g[t]), round(float(d.open[t] / d.close.shift()[t]), 3)) for t in d.index[1:]
                  if g[t] <= 3 and abs(np.log(d.open[t] / d.close.shift()[t])) > .3]
        for life, e in d.groupby((g > 3).cumsum()):
            if len(e) < 21:
                continue
            days = pd.date_range(e.index[0], e.index[-1], freq="D")
            x = np.log(e.close).reindex(days).ffill()
            last, dead = x.index[-1], x.index[-1] < end
            full = x.reindex(pd.date_range(days[0], end, freq="D")).ffill() if dead else x  # last price held
            r2 = x.diff() ** 2
            f = pd.DataFrame({"n": np.minimum(np.arange(1, len(x) + 1), L)}, index=days)
            f["fast"], f["medium"], f["slow"] = ew(r2, .94, 20), ew(r2, .5 ** (1 / 63), 60), ew(r2, .5 ** (1 / 756), 120)
            f["all"] = r2.rolling(L - 1, min_periods=120).mean()
            f["own"] = r2.rolling(L - 1, min_periods=20).mean()
            day = np.sqrt(f.slow)
            b = btc.reindex(days)
            for nm, m in (("1m", 30), ("3m", 91), ("12m", 365)):
                f["r" + nm] = x.diff(m) / (day * m ** .5)
                f["b" + nm] = (x.diff(m) - b.diff(m)) / (day * m ** .5)
            f["d200"] = (x - x.rolling(200).mean()) / (day * 200 ** .5)
            f["vr"] = .5 * np.log(f.fast / f.slow)
            f["dv"] = np.log(day)
            f["age"] = np.log(f.n)
            f["vb"] = np.log((e.quote_volume.reindex(days).fillna(0).rolling(30, min_periods=10).sum() / btcq.reindex(days)).clip(1e-9))
            for sp, h in H.items():
                y = full.shift(-h).reindex(days) - x
                f["y" + sp] = y
                f["b_" + sp] = y - (btc.shift(-h).reindex(days) - b)
                own = x.diff(h)
                for i, q in enumerate(LV):
                    f[f"q{sp}{i}"] = own.rolling(L - h, min_periods=30).quantile(q) if h < 700 else np.nan
                f["up" + sp] = (own > 0).where(own.notna()).rolling(L - h, min_periods=1).sum()
                f["cnt" + sp] = own.rolling(L - h, min_periods=1).count()
                f["bt" + sp] = (own > b.diff(h)).where(own.notna()).rolling(L - h, min_periods=1).sum()
            f["left"] = (last - days).days if dead else 99999
            f = f[(days - pd.Timestamp("1970-01-01", tz="UTC")).days % 5 == 0]
            f = f[f.n >= 20]
            f["listed"] = [s in pit.get(t.strftime("%Y-%m"), ()) for t in f.index]
            f["sym"] = f"{s}~{life}"
            out.append(f.astype({c: "float32" for c in f.columns if f[c].dtype == float}))
    p = pd.concat(out)
    p.index.name = "t"
    p.reset_index().to_parquet(OUT + "panel.parquet")
    print(p.shape, p.sym.nunique(), "lives; dead", p[p.left < 9999].sym.nunique())
    print("open vs previous close off by >30% with gap <= 3 days:", small[:40])
    print("rows used in test", int((p.listed & (p.n >= 120) & (p.index >= "2022-07-01")).sum()))


if __name__ == "__main__":
    main()
