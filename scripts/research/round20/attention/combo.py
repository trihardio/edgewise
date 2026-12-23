"""One rule in every market: buy winners and breakouts that people are looking up. Rolling returns of each market's own yearly choice (IDX 480 versions, coins 288, US 360, Korea 480), put together with money that is
moved once a month: equal money, or money by the inverse of each part's volatility over the past 126 days (known the day before). 1x, no borrowing; costs are inside each part, 0.1% on what is moved between parts.
gate = each January a market is dropped when its own chain has lost money so far (Korea goes this way, not by hand). Coins trade seven days: their weekend return is added to Monday's. The second block is the same
without attention: the chain over the same books with random or no attention filter."""
import sys; sys.dont_write_bytecode = True
from lib2 import *
ser = lambda p: p.mean() / p.std()
def nz(x): x.index = pd.DatetimeIndex(x.index).tz_localize(None) if pd.DatetimeIndex(x.index).tz is not None else pd.DatetimeIndex(x.index); return x
def pick(M_, n, first): return pd.concat([M_.loc[M_.index.year == y, ser(M_[M_.index.year < y]).sort_values(ascending=False).index[:n]].mean(axis=1) for y in range(first, 2027)])
def cs(f): return nz(pd.read_csv(f, index_col=0, parse_dates=True).ret)


g = lambda n: nz(pd.read_parquet(ME / f"out/{n}.parquet")); B_us = g("us_book_base").drop(columns="ALL")
ATT = {"idx": cs(ME / "returns_idx_watched_breakouts.csv")["2019":], "coin": cs(ME / "out/coin_roll5.csv"), "us": pick(g("us_book"), 5, 2019), "kr": cs(ME / "out/kr_roll5.csv")}
NO = {"idx": pick(g("idx3_base"), 5, 2019), "coin": pick(g("coin6_base"), 5, 2022), "us": pick(B_us, 5, 2019)}; b = pd.bdate_range("2019-01-01", "2026-12-18")
def grid_(R): return pd.DataFrame({k: (1 + x).cumprod().reindex(b.union(x.index)).ffill().reindex(b).pct_change(fill_method=None) for k, x in R.items()})
def join(W, how, gate=False):
    first = W.index.to_series().groupby(W.index.to_period("M")).first(); has = W.notna(); v = W.rolling(126, min_periods=60).std().shift(1); t = (1 / v).where(has) if how == "iv" else has.astype(float).where(has)
    if gate:
        for y in range(2020, 2027):
            for k in W: p = W.loc[W.index.year < y, k].dropna(); t.loc[t.index.year == y, k] = np.nan if len(p) > 200 and np.log1p(p).sum() < 0 else t.loc[t.index.year == y, k]
    t = t.div(t.sum(axis=1), axis=0).fillna(0); w = pd.DataFrame(np.nan, W.index, W.columns); w.loc[first] = t.loc[first]; w = w.ffill().fillna(0); return (w * W.fillna(0)).sum(axis=1) - w.diff().abs().sum(axis=1).fillna(0) * .001, w


A, N_ = grid_(ATT), grid_(NO)
for k in A: show(f"{k} rolling", A[k].dropna(), 261)
for k in N_: show(f"{k} rolling, no attention", N_[k].dropna(), 261)
print("monthly correlation"); print(((1 + A).resample("ME").prod(min_count=5) - 1).corr().round(2).to_string())
for nm, W in (("attention", A), ("no attention", N_)):
    for cols in (["idx", "coin", "us"], ["idx", "coin"], ["idx", "us"]) + ((list(A),) if "kr" in W else ()):
        for how in ("equal", "iv"):
            for gt in ((False, True) if len(cols) > 3 else (False,)):
                x, w = join(W[cols], how, gt); x = x["2019-04":]; show(f"{nm} {'+'.join(cols)} {how}{' gate' if gt else ''}", x, 261, "combo"); show("   from 2022", x["2022":], 261)
                if nm == "attention" and len(cols) > 3 and gt: print("   mean weights by year", w.groupby(w.index.year).mean().round(2).to_dict("index")); x.rename("ret").rename_axis("date").to_csv(ME / f"out/combo4_{how}.csv")
spy = pd.read_parquet(ME / "data/etf_c.parquet") if (ME / "data/etf_c.parquet").exists() else None
if spy is not None and "SPY" in spy: s = nz(spy["SPY"].dropna()).pct_change(); show("SPY", s["2019-04":], 252); show("   from 2022", s["2022":], 252)
