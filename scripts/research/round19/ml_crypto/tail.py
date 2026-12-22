from base import *
for f in ("returns_ml_average_gross1", "returns_ml_average_vol15"):
    x = pd.read_csv(ME / f"{f}.csv", index_col=0, parse_dates=True).ret; s = x.sort_values(); by = (1 + x).groupby(x.index.year).prod() - 1
    e = x[x.index.year != by.idxmax()]; m = (1 + x).resample("ME").prod() - 1; q = (1 + x).resample("W").prod() - 1
    print(f, "worst", {str(k.date()): round(v * 100, 1) for k, v in s.head(4).items()}, "2025-10-10", round(x["2025-10-10"].sum() * 100, 1), "worst month", round(m.min() * 100, 1), "months up", round((m > 0).mean(), 2), "without best year cagr", round(((1 + e).prod() ** (365 / len(e)) - 1) * 100, 1), "weekly sharpe", round(q.mean() / q.std() * 52**.5, 2))
h = pd.read_parquet(ME / "data/dec_h.parquet"); T = pd.read_parquet(ME / "data/T_dec.parquet")
for k in ("ARC", "DUSK", "KAIA", "LUMIA", "OGN", "SOLV", "ZEREBRO"):
    k += "USDT"; b = h.loc[k] if k in h.index.levels[0] else None; print(k, "weight", T.loc["2026-12-01":, "binance:" + k].abs().max().round(5), "bars to", None if b is None else b.index[-1])
import csv; print("trials", len(list(csv.reader(open(ME / "trials.csv")))))
