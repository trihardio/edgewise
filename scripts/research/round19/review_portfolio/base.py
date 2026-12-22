"""Own rebuild of the three accounts from the return files. Written from FREEZE.md and report.md, imports nothing from portfolio/."""
from pathlib import Path
import numpy as np, pandas as pd
R19 = Path(__file__).resolve().parents[1]; R18 = R19.parent / "round18/portfolio/cache"; END = "2026-11-30"
F = dict(flow2="review_flowbook/rebuilt_flow_grid10.csv", listing2="review_shorts/returns_listing_short_review.csv", leaders="review_idx52w/returns_rebuilt_single_rule.csv",
         pyramid="review_idx52w/returns_rebuilt_five_pyramid.csv", state="review_rescue_stocks/returns_trend_splice.csv", nrank="review_ml_idx/returns_rebuilt_neural_rank_book.csv",
         nthree="review_ml_idx/returns_rebuilt_neural_three.csv", engineA="review_us_leverage/data/A_like_for_like.csv", cef="review_wildcard/returns_discount_snapback_corrected.csv")
PLACE = dict(flow1="cr", flow2="cr", listing1="cr", listing2="cr", leaders="id", pyramid="id", state="id", nrank="id", nthree="id", engineA="us", cef="us")
CORE = ["flow2", "listing2", "leaders", "nrank", "state", "engineA", "cef"]; HOT = ["flow2", "listing2", "leaders", "nthree", "pyramid", "engineA"]
ACC = dict(steady=(CORE, 1., dict(cr=.35, id=.35, us=.35)), aggressive=(CORE, 2., dict(cr=.5, id=.4, us=.4)), moonshot=(HOT, 2.5, dict(cr=.5, id=.4, us=.4)))
OLD = dict(flow2="flow1", listing2="listing1")


def usd_per_idr():
    d = pd.read_csv(R19 / "portfolio/data/ecb.csv", usecols=["CURRENCY", "TIME_PERIOD", "OBS_VALUE"]).set_index("TIME_PERIOD")
    a = d[d.CURRENCY == "USD"].OBS_VALUE / d[d.CURRENCY == "IDR"].OBS_VALUE; a.index = pd.to_datetime(a.index); return a.sort_index()


def panel():
    """Calendar days, dollars, NaN before a book starts."""
    fx = usd_per_idr(); cal = pd.date_range("2004-01-01", "2026-12-21"); fxd = fx.reindex(fx.index.union(cal)).ffill().reindex(cal).pct_change().fillna(0); out = {}
    for n in list(F) + ["flow1", "listing1"]:
        if n in F: d = pd.read_csv(R19 / F[n]); s = pd.Series(d["ret"].values, pd.to_datetime(d["date"], utc=True).dt.tz_convert(None).dt.normalize())
        else: s = pd.read_parquet(R18 / f"{n[:-1]}.parquet")["ret"]; s.index = pd.DatetimeIndex(s.index).tz_localize(None).normalize()
        assert s.index.is_unique and s.notna().all(), n
        a, b = s.index[0], s.index[-1]; s = s.reindex(cal); s[a:b] = s[a:b].fillna(0)
        if n == "cef": s = s - .043 / 365
        if PLACE[n] == "id": s = (1 + s) * (1 + fxd) - 1
        out[n] = s
    return pd.DataFrame(out)


def st(x):
    x = np.asarray(x, float); e = np.r_[1, np.cumprod(1 + x)]; return dict(yr=round(100 * (e[-1] ** (365 / len(x)) - 1), 1), vol=round(100 * x.std() * 365 ** .5, 1), sr=round(x.mean() / x.std() * 365 ** .5, 2), dd=round(100 * (1 - e / np.maximum.accumulate(e)).max(), 1))


def equal_risk(h, corr_keep=.35):
    """Every book adds the same variance. Correlations of 5-day sums x 0.7 x 0.5, as frozen."""
    s = h.std().to_numpy(); C = h.rolling(5).sum().corr(min_periods=200).fillna(0).to_numpy() * corr_keep; np.fill_diagonal(C, 1); V = C * np.outer(s, s)
    w = 1 / s
    for _ in range(5000): w = np.sqrt(w / (V @ w)); w /= w.sum()                       # fixed point w_i (V w)_i equal
    rc = w * (V @ w); assert rc.std() / rc.mean() < 1e-6; return w


def alloc(R, y, menu, size, cap, risk=equal_risk):
    """(money per place, share of place money per book at 1x)"""
    h = R[:f"{y-1}-12-31"]; ns = [n if h[n].notna().sum() >= 364 else OLD[n] for n in menu]; w = pd.Series(risk(h[ns]), ns); pl = w.index.map(PLACE)
    money = w.groupby(pl).sum(); fixed = set()
    while True:
        over = [p for p in money.index if p not in fixed and money[p] > cap[p] + 1e-9]
        if not over: break
        fixed |= set(over); free = [p for p in money.index if p not in fixed]
        for p in fixed: money[p] = cap[p]
        if free: money[free] = money[free] / money[free].sum() * (1 - sum(cap[p] for p in fixed))
        else: break
    inside = w / w.groupby(pl).transform("sum"); return money, inside * np.where(pl == "cr", size, 1.)


def run(R, menu, size, cap, years=range(2022, 2027), drift=False, end=END, risk=equal_risk, alloc_fn=None):
    """drift=False: inside a place books go back to target daily (the lab). drift=True: nothing is moved inside IDX and US until January;
    crypto is reset on the first day of each month, 0.1% of the money moved."""
    tot, prev, out, W = 1., None, [], {}
    for y in years:
        money, u = (alloc_fn or alloc)(R, y, menu, size, cap, risk); W[y] = (money, u); d = R[f"{y}-01-01":min(pd.Timestamp(f"{y}-12-31"), pd.Timestamp(end))].fillna(0); val = {}
        for p in money.index:
            b = [n for n in u.index if PLACE[n] == p]; X = d[b].to_numpy(); k = u[b].to_numpy()
            if not drift: val[p] = money[p] * np.cumprod(1 + X @ k)
            elif p != "cr": val[p] = money[p] * (np.cumprod(1 + X, 0) @ k)
            else:
                eq, v = money[p], []
                for _, g in pd.DataFrame(X, d.index).groupby(d.index.month):
                    path = eq * (1 + (np.cumprod(1 + g.to_numpy(), 0) - 1) @ k); v.append(path); eq = path[-1] * (1 - .001 * np.abs(k * (np.prod(1 + g.to_numpy(), 0) - 1)).sum())
                val[p] = np.concatenate(v)
        E = pd.DataFrame(val, d.index); t = E.sum(axis=1) + 1 - money.sum()
        if prev is not None: tot *= 1 - ((money - prev).abs() * pd.Series(dict(cr=.001, id=.005, us=.001))).sum()
        out.append(tot * t); tot = out[-1].iloc[-1]; prev = E.iloc[-1] / E.iloc[-1].sum()
    v = pd.concat(out); return (v / v.shift(1).fillna(1) - 1), W


def more(x):
    m = (1 + x).groupby([x.index.year, x.index.month]).prod() - 1; y = (1 + x).groupby(x.index.year).prod() - 1; k = x.index.year != y.idxmax()
    return dict(**st(x), wm=round(100 * m.min(), 1), exbest=st(x[k])["yr"], years=" ".join(f"{100*v:+.0f}" for v in y))
