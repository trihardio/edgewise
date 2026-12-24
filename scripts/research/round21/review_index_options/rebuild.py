"""Own rebuild of calm_not_asleep from the written rule and raw files. Nothing imported from the lab."""
import itertools, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).parent; D = HERE / "data"

def load():
    px = pd.read_parquet(D / "px.parquet"); px["Date"] = pd.to_datetime(px["Date"])
    close = px.pivot(index="Date", columns="Ticker", values="Close"); adj = px.pivot(index="Date", columns="Ticker", values="Adj Close")
    cb = {s: pd.read_csv(D / f"{s}.csv", index_col=0, parse_dates=True)["CLOSE"] for s in ("VIX", "COR1M", "COR3M")}
    return close, adj, cb

def futures():
    """Daily return of a constant 30-day VIX futures position, rebalanced at each settlement."""
    out = {}
    for f in sorted((D / "vx").glob("*.csv")):
        t = pd.read_csv(f, header=None, skiprows=1, names=range(14)).rename(columns={0: "Trade Date", 6: "Settle"}); d = pd.to_datetime(t["Trade Date"], format="mixed")
        s = pd.Series(pd.to_numeric(t["Settle"], errors="coerce").values, d.values).replace(0, np.nan).dropna()
        s = s[~s.index.duplicated(keep="last")].sort_index()
        s[s.index < "2007-03-26"] /= 10
        out[f.stem] = s
    P = pd.DataFrame(out).sort_index()
    exp = pd.Series({c: P[c].last_valid_index() for c in P})
    sys.path.insert(0, str(HERE)); import fetch
    for c in P:  # last trade date in the file is the settlement date, unless the contract is still open
        y, m = map(int, c.split("-")); e = pd.Timestamp(fetch.exp(y, m))
        if exp[c] >= P.index[-1] or abs((exp[c] - e).days) > 4: exp[c] = e
    R = P.pct_change(fill_method=None)
    dte = pd.DataFrame({c: (exp[c] - P.index).days for c in P}, index=P.index).where(P.notna())
    r = pd.Series(np.nan, P.index)
    for i in range(len(P) - 1):
        d = dte.iloc[i].dropna(); d = d[d > 0]
        lo, hi = d[d <= 30], d[d > 30]
        if hi.empty: continue
        h, hd = hi.idxmin(), hi.min()
        if lo.empty: w = {h: 1.0}
        else:
            l, ld = lo.idxmax(), lo.max(); wl = (hd - 30) / (hd - ld); w = {l: wl, h: 1 - wl}
        r.iloc[i + 1] = sum(v * R.iloc[i + 1][k] for k, v in w.items() if v)
    return r, P, exp

def keys(close, adj, cb, idx):
    sec = "XLK XLF XLE XLV XLI XLP XLU XLB XLY".split()
    sr = adj[sec].dropna().pct_change(); sr = sr.loc[sr.index.isin(idx)]
    def avgcorr(n):
        z = [sr[a].rolling(n).corr(sr[b]) for a, b in itertools.combinations(sec, 2)]
        return sum(z) / len(z)
    raw = {"c21": avgcorr(21), "c63": avgcorr(63), "cor3m": cb["COR3M"], "cor1m": cb["COR1M"]}
    def rank(s):
        s = s.reindex(idx).ffill(limit=3); f = lambda w: s.rolling(w).apply(lambda a: np.mean(a <= a[-1]), raw=True)
        q = {w: f(w) for w in (126, 252, 504)}; q["mix"] = (q[126] + q[252]) / 2
        return q
    v = rank(cb["VIX"]); c = {k: rank(s) for k, s in raw.items()}
    c["mean4"] = {w: sum(c[k][w] for k in raw) / 4 for w in v}
    return v, c

def versions(v, c, corr=True):
    names, sig, allowed = [], [], []
    for w in v:
        for m in c:
            for vs, vl in itertools.product((1, -1), (.3, .4, .5, .6, .7)):
                a = v[w] > vl if vs == 1 else v[w] <= vl
                for cs, cl in itertools.product((1, -1), (.2, .3, .4, .5, .6, .7)):
                    b = c[m][w] > cl if cs == 1 else c[m][w] <= cl
                    on = (a & b & v[w].notna() & c[m][w].notna()).values
                    for side in (1, -1):
                        names.append((w, m, vs, vl, cs, cl, side)); sig.append(on * np.int8(side))
                        allowed.append({"cor3m": "2021-07-01", "cor1m": "2022-07-18", "mean4": "2022-07-18"}.get(m, "1900-01-01"))
    return names, np.array(sig, dtype=np.int8).T, pd.to_datetime(allowed)

def choose(S, allowed, fut, idx, start="2006-09-01", first="2009-01-01", cost=.0005, top=.02, lag=2, overlap=12, freq="MS", day=1, floor_each=False):
    """weight known at the close of each day; choice on the first of month uses returns up to the day before."""
    r = fut.reindex(idx).fillna(0).values.astype("float32"); i0 = idx.searchsorted(pd.Timestamp(start))
    P = np.zeros_like(S); P[lag:] = S[:-lag]
    L = (.3 * P * r[:, None]).astype("float32"); L[1:] -= (.3 * cost * np.abs(np.diff(P, axis=0))).astype("float32")
    months = pd.date_range(first, idx[-1], freq=freq) + pd.Timedelta(days=day - 1); picks = {}
    n = 0; s1 = s2 = act = np.zeros(S.shape[1]); at = i0
    for m in months:
        j = idx.searchsorted(m); z = L[at:j]; s1 = s1 + z.sum(0, dtype="float64"); s2 = s2 + (z.astype("float64") ** 2).sum(0); act = act + (P[at:j] != 0).sum(0); at = j; n = j - i0
        mu = s1 / n; sd = np.sqrt(np.maximum(s2 / n - mu**2, 0)); ok = (allowed <= m); sh = np.where((act > 60) & ok & (sd > 0), mu / np.where(sd > 0, sd, 1), -9)
        picks[m] = np.argsort(-sh, kind="stable")[:max(1, int(top * ok.sum()))]
    W = pd.Series(np.nan, idx); ms = list(picks)
    for q, m in enumerate(ms):
        live = ms[max(0, q - overlap + 1): q + 1]
        a, b = idx.searchsorted(m), idx.searchsorted(ms[q + 1]) if q + 1 < len(ms) else len(idx)
        if a < b: W.iloc[a:b] = np.mean([np.maximum(-(S[a:b][:, picks[x]]).mean(1), 0 if floor_each else -9) for x in live], 0)
    return W, picks

def book(W, fut, close, size=.5, lag=2, cost=.0005, start="2010-01-01", raw=False):
    idx = W.index; w = W if raw else W.clip(lower=0).round(1); w = w.fillna(0)
    sv = close["SVXY"].reindex(idx).pct_change(fill_method=None); use = idx > "2011-10-10"
    lev = np.where(use & (idx > "2018-02-27"), .5, 1.0); r = np.where(use, sv, -fut.reindex(idx)); r = np.nan_to_num(r)
    h = (w.shift(lag).fillna(0) * size / lev).values
    rf = (close["^IRX"].reindex(idx).ffill().shift(1) / 100 / 252).values
    prev = np.r_[0, h[:-1] * (1 + r[:-1])]
    fut_era = ~use
    ret = h * r + np.where(fut_era, 1, 1 - h) * rf - cost * np.abs(h - prev)
    return pd.Series(ret, idx)[start:], pd.Series(h, idx)[start:]

def stats(x):
    e = (1 + x).cumprod(); y = len(x) / 252
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / y) - 1), 2), sharpe=round(x.mean() / x.std() * 252**.5, 2), dd=round(-100 * (e / e.cummax().clip(lower=1) - 1).min(), 1))
def exs(x, rf): return round((x - rf).mean() / x.std() * 252**.5, 2)
def years(x): return ", ".join(f"{y} {100*((1+g).prod()-1):.1f}" for y, g in x.groupby(x.index.year))

if __name__ == "__main__":
    close, adj, cb = load(); fut, P, exp = futures()
    idx = close["SPY"].dropna().index; idx = idx[(idx >= "2004-06-01")]
    v, c = keys(close, adj, cb, idx); names, S, allowed = versions(v, c); print(len(names))
    W, picks = choose(S, allowed, fut, idx); ret, h = book(W, fut, close)
    pd.to_pickle(dict(W=W, ret=ret, h=h, fut=fut, names=names, S=S, allowed=allowed, idx=idx, picks=picks, close=close, v=v, c=c, P=P), HERE / "data/rebuild.pkl")
    print(stats(ret), years(ret))
    lab = pd.read_csv(HERE.parent / "index_options/returns_calm_not_asleep.csv", index_col=0, parse_dates=True)["ret"]
    print("lab", stats(lab), years(lab)); j = pd.concat([ret, lab], axis=1).dropna(); print("corr", j.corr().iloc[0, 1])
    sv = close["SVXY"].pct_change(fill_method=None); f = fut.reindex(sv.index)
    print("SVXY vs -fut corr", sv["2011-10-10":"2018-02-01"].corr(-f), sv["2018-03-01":].corr(-f), "futures nan days since 2006-09:", int(fut["2006-09-01":].isna().sum()))
