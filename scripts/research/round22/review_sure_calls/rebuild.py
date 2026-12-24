"""Own rebuild of After a Scare (capped), written before opening the lab's code. Inputs: fetch.py, VIX futures files of round 21's reviewer."""
from pathlib import Path
import numpy as np, pandas as pd, itertools
D = Path(__file__).parent / "data"; VX = Path(__file__).resolve().parents[2] / "round21/review_index_options/data/vx"


def cboe(n):
    d = pd.read_csv(D / f"c_{n}.csv"); d.index = pd.to_datetime(d.DATE, format="%m/%d/%Y"); return d


def yahoo(n, c="Adj Close"):
    return pd.read_csv(D / f"y_{n}.csv", index_col=0, parse_dates=True)[c].dropna()


def futures():
    out = {}
    for f in sorted(VX.glob("*.csv")):
        L = [q.split(",") for q in f.read_text().splitlines()]; i = next(i for i, q in enumerate(L) if q[0] == "Trade Date")  # some rows carry a stray last comma
        d = pd.DataFrame([q[:7] for q in L[i + 1:] if len(q) > 6], columns=L[i][:7])
        d.index = pd.to_datetime(d["Trade Date"], format="mixed")
        s = pd.to_numeric(d["Settle"], errors="coerce"); s = s.where(s > 0, pd.to_numeric(d["Close"], errors="coerce")).astype("float64")
        s = s[s > 0]; s = s[~s.index.duplicated(keep="last")].sort_index()
        y, m = map(int, f.stem.split("-")); a = pd.Timestamp(y + m // 12, m % 12 + 1, 1)  # settles 30 days before next month's third Friday
        ex = d.index.max() if d.index.max() < pd.Timestamp("2026-12-17") else a + pd.Timedelta(days=(4 - a.dayofweek) % 7 + 14 - 30)
        if s[s.index < "2007-03-26"].median() > 80: s = s.where(s.index >= "2007-03-26", s / 10)  # quoted at ten times VIX until then
        if len(s): out[ex] = s
    return pd.DataFrame(out).sort_index(axis=1)


def index30(F, days):
    """S&P VIX short-term futures index, excess return: roll a little of month 1 into month 2 each day."""
    ex = np.array(F.columns.values, "datetime64[ns]"); d = np.array(days.values, "datetime64[ns]"); n = len(days)
    pre = np.searchsorted(d, ex) - 1  # Tuesday before settlement: roll period starts here
    r = np.full(n, np.nan); A = F.reindex(days).ffill(limit=2).values
    for t in range(1, n):
        s = t - 1; k = np.searchsorted(pre, s, side="right")   # contract whose roll period holds day s
        if k == 0 or k + 1 >= A.shape[1]: continue
        end = pre[k] if ex[k] <= d[-1] else pre[k - 1] + np.busday_count(ex[k - 1].astype("datetime64[D]"), ex[k].astype("datetime64[D]"))
        dt = end - pre[k - 1]; w = (end - s) / dt
        a = w * A[s, k] + (1 - w) * A[s, k + 1]; b = w * A[t, k] + (1 - w) * A[t, k + 1]
        r[t] = b / a - 1
    return pd.Series(r, days)


def load(lev_before=1.5, fee=.0095):
    spy = yahoo("SPY"); days = spy.index[(spy.index >= "2006-07-17")]
    rf = (yahoo("IRX", "Close").reindex(days).ffill() / 100 / 252).shift(1).fillna(0)
    ix = index30(futures(), days); u = yahoo("UVXY")
    model = lev_before * ix + rf - fee / 252
    real = u.reindex(days).pct_change(fill_method=None)
    r = model.where(days <= u.index[0], real)
    c = cboe("VIX"); v3 = yahoo("VIX3M", "Close").reindex(days); v3c = cboe("VIX3M").CLOSE.reindex(days)
    return pd.DataFrame(dict(r=r, model=model, ix=ix, rf=rf, vix=c.CLOSE.reindex(days), vixh=c.HIGH.reindex(days), v3=v3c.fillna(v3), v3y=v3, v3c=v3c,
                             spy=spy.reindex(days).pct_change(fill_method=None).fillna(0), vixy=yahoo("VIXY").reindex(days).pct_change(fill_method=None)), days)


def signals(x):
    hi = x.vix.rolling(20).max(); ts = x.vix < .95 * x.v3
    return {"V20": x.vix > 20, "V25": x.vix > 25, "V20T": (x.vix > 20) & ts, "V25T": (x.vix > 25) & ts, "OFF": (x.vix < .8 * hi) & (x.vix > 18)}


def book(x, sig, H, cap, cost=.001, borrow=.08, size=.5, caplag=0, every=None):
    """One account. Shares held as they are; equity earns bills, the short pays borrow. Returns daily returns and the short's share of equity."""
    r = x.r.fillna(0).values; rf = x.rf.values; sg = sig.fillna(False).values; bor = (np.full(len(r), borrow) if np.isscalar(borrow) else borrow) / 252
    P = np.cumprod(1 + r); n = len(r); raw = np.zeros(n); S = 1.; tot = 0.; E = 1.; out = np.zeros(n); w = np.zeros(n); trig = False
    for t in range(1, n):
        E0 = E; E += E * rf[t] - tot * (P[t] - P[t - 1]) - tot * P[t - 1] * bor[t]
        trade = 0.
        if caplag and trig and tot * P[t] > 0:                      # order given after yesterday's close, filled today
            q = min(cut, tot); S *= 1 - q / tot; tot -= q; trade += q * P[t]
        if t - H > 0 and raw[t - H]:
            q = raw[t - H] * S; tot -= q; raw[t - H] = 0; trade += q * P[t]
        if sg[t - 1]:
            q = size * E / H / P[t]; raw[t] = q / S; tot += q; trade += q * P[t]
        over = tot * P[t] > cap * E
        if over and not caplag:
            q = tot - cap * E / P[t]; S *= 1 - q / tot; tot -= q; trade += q * P[t]
        trig = over; cut = tot - cap * E / P[t] if over else 0
        E -= trade * cost; out[t] = E / E0 - 1; w[t] = tot * P[t] / E
        if E <= 0: out[t:] = 0; out[t] = -1; break
    return out, w


HS = (63, 126, 252); CAPS = (.05, .10, .15, .20, .30)


def grid(x, sg=None, **k):
    sg = sg or signals(x); keys = list(itertools.product(sg, HS, CAPS))
    B = [book(x, sg[s], h, c, **k) for s, h, c in keys]
    return keys, np.array([b[0] for b in B]).T, np.array([b[1] for b in B]).T


def sharpe(e): return e.mean(0) / np.where(e.std(0) > 0, e.std(0), np.inf) * 252 ** .5


def chain(x, R, first=2009):
    y = x.index.year; rf = x.rf.values; out = np.full(len(x), np.nan); pick = {}
    for Y in range(first, 2028):
        k = int(np.argmax(sharpe((R - rf[:, None])[y < Y][1:]))); pick[Y] = k; out[y == Y] = R[y == Y, k]
    return pd.Series(out, x.index).dropna(), pick


def stats(r, x):
    e = r - x.rf.reindex(r.index); q = (1 + r).cumprod()
    return dict(cagr=round(100 * (q.iloc[-1] ** (252 / len(r)) - 1), 2), sh=round(float(sharpe(e)), 2), dd=round(100 * (1 - q / q.cummax().clip(lower=1)).max(), 1),
                vol=round(100 * r.std() * 252 ** .5, 1), over=round(100 * e.mean() * 252, 2))


def years(r): return (100 * ((1 + r).groupby(r.index.year).prod() - 1)).round(1).to_dict()
