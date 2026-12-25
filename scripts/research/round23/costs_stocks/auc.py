"""Is the closing auction a fair price for a small order in small companies? Minute bars of companies that filed (round 22 us_books_2/data/ah, 15:00 to 16:00), 16:00 bar = the auction print."""
import pathlib, numpy as np, pandas as pd
MY = pathlib.Path(__file__).resolve().parent; A = MY.parents[1] / "round22/us_books_2/data/ah"; o = []
for p in sorted(A.glob("20*.parquet")):
    x = pd.read_parquet(p); x["d"] = x.t.dt.normalize(); mi = x.t.dt.hour * 60 + x.t.dt.minute; x["mi"] = mi; x = x[(mi >= 900) & (mi <= 960)]; k = ["ticker", "d"]; last = x[x.mi < 960].groupby(k).agg(p0=("close", "last"), n=("close", "size"), m0=("mi", "last")); w = x[(x.mi >= 945) & (x.mi < 960)]; v = (w.close * w.volume).groupby([w.ticker, w.d]).sum() / w.groupby(k).volume.sum(); c = x[x.mi == 960].groupby(k).agg(pc=("close", "last"), va=("volume", "sum")); hv = (x[x.mi < 960].close * x[x.mi < 960].volume).groupby([x[x.mi < 960].ticker, x[x.mi < 960].d]).sum()
    y = last.join(c).assign(v15=v, hour=hv).reset_index(); y["m"] = p.stem; o.append(y)
y = pd.concat(o); y["yr"] = y.d.dt.year; y = y[(y.p0 >= 2) & (y.m0 >= 945)]; y["a"] = 100 * np.log(y.pc / y.p0); y["b"] = 100 * np.log(y.pc / y.v15); y["usd"] = y.va * y.pc; y["bad"] = y.a.abs() > 5; y.to_parquet(MY / "data/auc.parquet")
print("months", y.m.nunique(), "ticker-days", len(y), "tickers", y.ticker.nunique(), "with a 16:00 bar", round(y.pc.notna().mean(), 3))
def st(z, n): z = z[z.pc.notna() & ~z.bad]; d = z.groupby("d").a.mean(); e = z.groupby("d").b.mean(); print(f"{n:28s} n {len(z):7d} days {len(d)} auction over last trade before it {z.a.mean():+.3f}% (t {d.mean() / d.std() * len(d) ** .5:+.1f}), median {z.a.median():+.3f}, typical gap {z.a.abs().median():.3f}; over the last quarter hour's average {z.b.mean():+.3f}% (t {e.mean() / e.std() * len(e) ** .5:+.1f}); auction worth ${z.usd.median():,.0f} (10% of days under ${z.usd.quantile(.1):,.0f}), last hour ${z.hour.median():,.0f}")
st(y, "all"); [st(y[y.yr == q], str(q)) for q in sorted(y.yr.unique())]
for lo, hi in ((0, 5e4), (5e4, 2e5), (2e5, 1e6), (1e6, 1e12)): st(y[(y.hour >= lo) & (y.hour < hi)], f"last hour ${lo:,.0f} up")
