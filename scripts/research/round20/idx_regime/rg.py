"""Shared: aligned daily data, accounting, statistics.
Clock: a state w[t] uses IDX data to the close of t, US bars dated <= t (they end before Jakarta opens on t+1), FX fixings dated <= t and ADB yields
dated <= t-2 business days. It is traded at the close of t+1 and earns from t+2 on: ret[d] = w[d-2] * r[d] + (1 - w[d-2]) * cash - cost."""
import pathlib, sys
import numpy as np, pandas as pd
sys.dont_write_bytecode = True
ME = pathlib.Path(__file__).resolve().parent; RES = ME.parents[1]; D = ME / "data"; R19 = RES / "round19"
SIDE = .006                                                                     # index basket: fees 0.15/0.25% plus one tick (0.40% on the top 45 names), averaged
BOOKSIDE = .007                                                                 # the existing books hold smaller names


def load():
    F = pd.read_parquet(D / "internals.parquet"); idx = F.index
    y = {}
    for p in sorted((D / "y").glob("*.parquet")):
        d = pd.read_parquet(p, columns=["Close", "Adj Close"]); y[p.stem] = d["Adj Close"].where(d["Adj Close"] > 0)
    # last bar dated <= t, dropped when older than 10 calendar days
    def al(s, lag=0):
        s = s.dropna(); s = s[~s.index.duplicated(keep="last")]; s.index = s.index.astype("datetime64[ns]") + pd.Timedelta(days=lag)
        a = pd.merge_asof(pd.DataFrame({"t": idx.to_numpy()}), pd.DataFrame({"d": s.index.to_numpy(), "v": s.to_numpy(float)}), left_on="t", right_on="d"); a.loc[(a.t - a.d).dt.days > 10, "v"] = np.nan
        return pd.Series(a.v.to_numpy(float), idx)
    Y = pd.DataFrame({k: al(s) for k, s in y.items()})
    b = pd.read_csv(D / "bis_fx.csv", parse_dates=["TIME_PERIOD"]).set_index("TIME_PERIOD").OBS_VALUE.astype(float)
    e = pd.read_csv(R19 / "idx52w/data/ecb.csv", usecols=["CURRENCY", "TIME_PERIOD", "OBS_VALUE"]).pivot(index="TIME_PERIOD", columns="CURRENCY", values="OBS_VALUE"); e.index = pd.to_datetime(e.index)
    e = (e.IDR / e.USD).dropna(); fx = pd.concat([b[b.index < e.index[0]], e]); Y["IDR"] = al(fx)
    a = pd.read_csv(D / "adb.csv", parse_dates=["date"]).drop_duplicates(["s", "date"]); a = a.pivot(index="date", columns="s", values="v"); a.index = a.index + pd.offsets.BDay(2)
    a = a[~a.index.duplicated(keep="last")]; Y["ID10"], Y["ID2"] = al(a["10yr"]), al(a["2yr"])
    p = pd.read_csv(D / "bis_rate.csv", parse_dates=["TIME_PERIOD"]).set_index("TIME_PERIOD").OBS_VALUE.astype(float); Y["BI"] = al(p.dropna(), 1).ffill()
    q = pd.read_csv(R19 / "idx52w/data/IRSTCI01IDM156N.csv", index_col=0, parse_dates=True).iloc[:, 0]; q.index = q.index + pd.Timedelta(days=45); q = q.reindex(q.index.union(idx)).ffill().reindex(idx)
    # cash: 80% (after 20% tax) of the policy rate less one point; before the BIS series starts, the interbank rate
    days = pd.Series(idx, idx).diff().dt.days.fillna(1); cash = ((Y.BI.fillna(q).fillna(6).shift(1) - 1).clip(lower=0) * .8 / 100 * days / 365)
    return F, Y, cash, idx


def acct(w, r, cash=0., side=SIDE, lag=2):
    """1x account: w is the wanted share, rows = sessions. Returns daily net returns; w may be a frame."""
    p = w.shift(lag).fillna(0); c = p.diff().abs().fillna(0) * side
    if isinstance(w, pd.DataFrame): return p.mul(r, axis=0) + (1 - p).mul(cash, axis=0) - c
    return p * r + (1 - p) * cash - c


def met(r):
    r = r.dropna(); n = len(r); e = (1 + r).cumprod(); g = 100 * (e.iloc[-1] ** (243 / n) - 1); s = r.std(); dd = 100 * (1 - (e / e.cummax().clip(lower=1)).min())
    return dict(cagr=round(g, 1), sh=round(r.mean() / s * 243 ** .5, 2) if s > 0 else 0, dd=round(dd, 1), vol=round(100 * s * 243 ** .5, 1))


def mets(X):
    """Fast frame version: cagr, sharpe, drawdown a column."""
    a = X.to_numpy(float); e = np.cumprod(1 + a, 0); g = 100 * (e[-1] ** (243 / len(a)) - 1); sd = a.std(0); sh = np.where(sd > 0, a.mean(0) / np.where(sd > 0, sd, 1) * 243 ** .5, 0); dd = 100 * (1 - (e / np.maximum.accumulate(np.maximum(e, 1), 0)).min(0))
    return pd.DataFrame(dict(cagr=g, sh=sh, dd=dd), index=X.columns)


def yrs(r): return ((1 + r).groupby(r.index.year).prod() * 100 - 100).round(0).astype(int).to_dict()
def show(n, r, c=None):
    x = r if c is None else r - c; m = met(r); print(f"{n:34s} {m['cagr']:6.1f}% Sh {m['sh']:5.2f} (over cash {met(x)['sh']:5.2f}) DD {m['dd']:5.1f} | " + " ".join(f"{str(k)[2:]}:{v}" for k, v in yrs(r).items()))


BOOKS = {"leaders": "idx52w/returns_leaders_rolling.csv", "neural": "ml_idx/returns_neural_rank_book.csv", "trend": "rescue_stocks/returns_idx_trend_state_book.csv", "rescue": "rescue_stocks/returns_idx_rescue_book.csv",
         "event": "events/returns_idx_event_book.csv", "pyramid": "idx52w/returns_leaders_five_pyramid.csv", "three": "ml_idx/returns_neural_three.csv"}
def books(idx):
    o = {}
    for k, p in BOOKS.items(): s = pd.read_csv(R19 / p, parse_dates=["date"]).set_index("date").ret; o[k] = s.reindex(idx)
    return pd.DataFrame(o)
