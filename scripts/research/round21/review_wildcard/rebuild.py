"""Independent rebuild of Pump Echo from the rule text and the raw Kalshi answers. Written before opening the lab's code."""
import json, glob, os, sys
import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); D = H + "/../wildcard/data/"
HRS = [12, 9, 7, 5, 3]; EDG = [.02, .05]; S = ["KXAAAGASD", "KXDIESELD"]

def load():
    rows = []
    for s in S:
        for f in sorted(glob.glob(D + f"mk/{s}_*.json")):
            j = json.load(open(f)); rows += [dict(m, s=s) for m in (j.get("m") or [])]
    m = pd.DataFrame(rows).drop_duplicates("t"); m = m[m.c >= "2026-03"].copy()
    m["day"] = pd.to_datetime(m.e.str.split("-").str[1], format="%y%b%d"); m["x"] = pd.to_numeric(m.x, errors="coerce")
    col = "t ts bid ask bh bl ah al pl ph pm vol oi".split()
    q = pd.concat([pd.read_csv(D + f"pk/{s}.tsv", sep="\t", names=col) for s in S]).drop_duplicates(["t", "ts"])
    return m, q

def echo(m):
    out = []
    for s, g in m.groupby("s"):
        x = g.groupby("day").x.median().asfreq("D"); d = x.diff()          # change that ended on that day
        rms = np.sqrt((d ** 2).rolling(40, min_periods=8).mean())
        u = (d / rms).clip(-3, 3).shift(1)                                 # known the day before the print
        out.append(pd.DataFrame({"s": s, "day": x.index, "u": u.values, "x": x.values, "chg": d.values}))
    return pd.concat(out)

def lines(m, q, lag=0):
    e = echo(m); b = m.merge(e.drop(columns="x"), on=["s", "day"]); out = []
    base = b.day.astype("datetime64[s]").astype("int64") + 5 * 3600
    for h in HRS:
        a = b[["t", "s", "day", "f", "r", "x", "u"]].copy(); a["ts"] = base - h * 3600; a["h"] = h
        a = a.merge(q[["t", "ts", "bid", "ask"]], on=["t", "ts"])
        n = q[["t", "ts", "vol", "bid", "ask", "ah", "bl"]].rename(columns=dict(vol="nvol", bid="nbid", ask="nask")); n["ts"] -= 3600
        out.append(a.merge(n, on=["t", "ts"], how="left"))
    a = pd.concat(out); a = a[(a.bid > 0) & (a.ask < 1) & (a.ask - a.bid < .30) & a.u.notna()].copy()
    a["m"] = (a.bid + a.ask) / 2; a["y"] = (a.r == "yes").astype(float); a["nvol"] = a.nvol.fillna(0)
    return a.sort_values(["day", "h", "s", "f"]).reset_index(drop=True)

def fit(X, y, w0=None, ridge=1.):
    w = np.zeros(X.shape[1]); P = np.diag([ridge] * X.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-X @ w)); g = X.T @ (p - y) + P @ w
        st = np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X + P, g); w -= st
        if abs(st).max() < 1e-8: break
    return w

def feats(a, echo_on=True):
    c = a.m.clip(.01, .99).values; X = np.c_[np.log(c / (1 - c)), a.u.values * 4 * a.m.values * (1 - a.m.values), np.ones(len(a))]
    if not echo_on: X[:, 1] = 0
    return X

def predict(a, echo_on=True, mind=45, every=5):
    a = a.copy(); a["P"] = np.nan; W = []
    for h, g in a.groupby("h"):
        X = feats(g, echo_on); gas = (g.s == S[0]).values; day = g.day.values; y = g.y.values
        P = np.full(len(g), np.nan); w = None; k = 0
        for d in np.unique(day):
            tr = gas & (day < d); n = len(np.unique(day[tr]))
            if n < mind: continue
            if w is None or k % every == 0: w = fit(X[tr], y[tr]); W.append((h, d, *w))
            k += 1; i = day == d; P[i] = 1 / (1 + np.exp(-X[i] @ w))
        a.loc[g.index, "P"] = P
    return a, pd.DataFrame(W, columns="h day a b c".split())

fee = lambda p: .07 * p * (1 - p)

def book(a, start=5000., feex=1., slip=0., cap=.10, days=None, detail=False, which=S):
    """ten separate tenths; every tenth compounds by itself"""
    a = a[a.P.notna() & a.s.isin(which)]; days = days if days is not None else np.sort(a.day.unique()); tot = np.zeros(len(days)); T = []
    for h in HRS:
        g0 = {d: g for d, g in a[a.h == h].groupby("day")}
        for ed in EDG:
            eq = start / 10
            for i, d in enumerate(days):
                g = g0.get(d); pnl = 0.; used = 0.
                if g is not None:
                    c = []
                    for r in g.itertuples():
                        for side, p, ev, win in ((1, r.ask, r.P, r.y), (-1, 1 - r.bid, 1 - r.P, 1 - r.y)):
                            gain = ev - p - fee(p)
                            if gain > ed: c.append((gain, side, p, win, r))
                    c.sort(key=lambda z: -z[0])
                    for gain, side, p, win, r in c:
                        pp = min(p + slip, .99); n = min(.05 * eq / pp, (.20 * eq - used) / pp, cap * r.nvol)
                        n = np.floor(n)
                        if n < 1: continue
                        cost = n * pp; f = (n * fee(pp) + .01) * feex; used += cost; z = n * win - cost - f; pnl += z
                        if detail: T.append((d, h, ed, r.s, r.t, r.ts, side, p, n, win, z, cost, f, r.nask if side > 0 else 1 - r.nbid, r.u, r.f, r.x, gain))
                eq += pnl; tot[i] += pnl
    e = start + np.cumsum(tot); ret = pd.Series(e / np.r_[start, e[:-1]] - 1, index=pd.DatetimeIndex(days))
    return (ret, pd.DataFrame(T, columns="day h ed s t ts side p n win z cost fee nextp u f x gain".split())) if detail else ret

def stat(r, tag=""):
    e = (1 + r).cumprod(); dd = 1 - (e / np.maximum(e.cummax(), 1)).min(); mo = ((1 + r).groupby(r.index.month).prod() - 1) * 100
    t = r.mean() / r.std() * len(r) ** .5
    print(f"{tag:34s} total {100*(e.iloc[-1]-1):7.1f}%  Sharpe365 {r.mean()/r.std()*365**.5:5.2f}  t {t:5.2f}  dd {100*dd:5.1f}%  n {len(r)}  " + " ".join(f"{k}:{v:.1f}" for k, v in mo.items()))

if __name__ == "__main__":
    m, q = load(); m.to_pickle(H + "/data/m.pkl"); q.to_pickle(H + "/data/q.pkl")
    have = m.t.isin(set(q.t)); m["mo"] = m.c.str[:7]; m["v"] = m.v.astype(float)
    print(m.groupby(["s", "mo", have.rename("have")]).size().unstack().to_string()); print("biggest volume without candles", m[~have].v.max())
    print("x missing", m.x.isna().sum(), "odd results", ((m.x > m.f) != (m.r == "yes"))[m.x.notna()].sum(), m.st.value_counts().to_dict(), m.r.value_counts().to_dict())
    e = echo(m); g = e[e.s == S[0]].dropna(); print("petrol: autocorr of change", g.chg.autocorr(), "missing days", e[e.s == S[0]].x.isna().sum()); g = e[e.s == S[1]].dropna(); print("diesel autocorr", g.chg.autocorr())
    a = lines(m, q); a, W = predict(a); a.to_pickle(H + "/data/a.pkl"); W.to_pickle(H + "/data/W.pkl")
    print("first traded day", a[a.P.notna()].day.min(), "lines", a.P.notna().sum()); print(W.groupby("h")[["a", "b", "c"]].agg(["first", "last"]).round(2).to_string())
    days = pd.date_range("2026-07-01", "2026-12-23").values; a = a[a.day >= "2026-07-01"]
    r, T = book(a, days=days, detail=True); T.to_pickle(H + "/data/T.pkl"); stat(r, "rebuild")
    r.rename("ret").rename_axis("date").to_csv(H + "/returns_rebuild.csv")
    L = pd.read_csv(H + "/../wildcard/returns_pump_echo_average.csv", index_col=0, parse_dates=True).ret; stat(L, "lab file"); print("corr with lab", r.corr(L))
    for s in S: stat(book(a, days=days, which=[s]), s)
    stat(book(a, days=days, feex=2, slip=.01), "2x fee, 1c worse"); 
    b, _ = predict(lines(m, q), echo_on=False); stat(book(b[b.day >= "2026-07-01"], days=days), "no echo term")
    c = a.dropna(subset=["nask"]).copy(); k = (c.nbid > 0) | (c.nask < 1)
    print("trades", len(T), "win", (T.win > 0).mean(), "avg R", (T.z / T.cost).mean(), "distinct market-hours", T.drop_duplicates(["t", "h"]).shape[0], "markets", T.t.nunique())
    print("pnl by hour", T.groupby("h").z.sum().round(0).to_dict(), "by edge", T.groupby("ed").z.sum().round(0).to_dict(), "side", T.groupby("side").z.sum().round(0).to_dict())
