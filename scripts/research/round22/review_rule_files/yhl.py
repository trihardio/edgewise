"""IDX Year-High Leaders, rebuilt from the rule text. Own signals and own account; no lab code.
Holdings are counted in adjusted units, so splits and the 2020 change of price scale cannot create money."""
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent
Z = dict(np.load(H / "data/p.npz"))
DAY = pd.DatetimeIndex(Z["day"]); SYM = Z["sym"]; T0 = DAY.searchsorted(pd.Timestamp("2009-06-01"))


def tick(p): return np.where(p < 200, 1., np.where(p < 500, 2., np.where(p < 2000, 5., np.where(p < 5000, 10., 25.))))


def ema_w(x, n):  # Wilder average on a 1-d array, first value on the first bar, NaN until n bars
    return pd.Series(x).ewm(alpha=1 / n, adjust=False, min_periods=n).mean().to_numpy()


def features():
    f = H / "data/feat.npz"
    if f.exists(): return dict(np.load(f))
    O, Hi, L, C, R, V = (Z[k].astype("float64") for k in "OHLCRV"); s = C.shape
    out = {k: np.full(s, np.nan, "float32") for k in "strength near m50 m100 m200 roc5 a14 hh22 a22 hh50 val20 vol20".split()}
    for j in range(s[1]):
        i = np.flatnonzero(np.isfinite(C[:, j]) & (C[:, j] > 0))
        if len(i) < 60: continue
        c, h, l, r, v = C[i, j], Hi[i, j], L[i, j], R[i, j], V[i, j]; q = pd.Series(c); p = q.shift(1)
        tr = np.fmax(h - l, np.fmax((h - p).abs(), (l - p).abs())); tr[0] = h[0] - l[0]
        hv = 100 * np.log(q).diff().rolling(250).std() * np.sqrt(242)
        g = dict(strength=100 * (q / q.shift(252) - 1) / hv, near=q / q.rolling(250).max(), m50=q.rolling(50).mean(), m100=q.rolling(100).mean(), m200=q.rolling(200).mean(),
                 roc5=100 * (q / q.shift(5) - 1), a14=ema_w(tr, 14), a22=ema_w(tr, 22), hh22=q.rolling(22).max(), hh50=q.rolling(50).max(),
                 val20=pd.Series(r * v).rolling(20).median(), vol20=pd.Series(v).rolling(20).mean())
        for k, x in g.items(): out[k][i, j] = np.asarray(x, "float32")
    np.savez(f, **out); return out


def gates():
    x = pd.Series(Z["X"], DAY); a, b = x.rolling(50).mean(), x.rolling(200).mean()
    lab = np.where((x > b) & (a > b), 1, np.where((x < b) & (a < b), -1, 0)).astype(float); lab[b.isna()] = np.nan
    C = pd.DataFrame(Z["C"]).ffill(limit=5); m = C.rolling(50).mean(); br = ((C > m).sum(axis=1) / m.notna().sum(axis=1)).to_numpy()
    return lab, br


DN = np.zeros(len(DAY))  # lower daily limit by date; 0 = the same as the upper one
for a_, b_, v_ in (("2020-03-10", "2020-03-13", .10), ("2020-03-13", "2023-06-05", .07), ("2023-06-05", "2023-09-04", .15), ("2025-04-08", "2030-01-01", .15)):
    DN[(DAY >= a_) & (DAY < b_)] = v_


def lims(t, prev):  # upper and lower daily limit, as fractions
    up = .35 if prev < 200 else .25 if prev <= 5000 else .20
    return up, DN[t] or up


FEAT = {}


def feat():
    if not FEAT: FEAT.update(features())
    return FEAT


def run(sig, exitf, stopk=5.0, seed=0, start="2010-01-04", end="2026-12-21", cost=1.0, slots=10, eq0=1e8, late=0, cap=.05, fill="open", order=None, log=None, atr=None, const=False, risk=None, wmax=.1):
    """Signals on close t, buy at open t+1+late. Returns the daily return series."""
    O, Hi, L, C, R, V = (Z[k] for k in "OHLCRV"); F = feat(); atr = F["a14"] if atr is None else atr; rng = np.random.default_rng(seed)
    a, b = DAY.searchsorted(pd.Timestamp(start)), DAY.searchsorted(pd.Timestamp(end), "right"); cash = eq0; pos = {}; eq = np.zeros(b - a); prev = eq0; last = {}
    for n, t in enumerate(range(a, b)):
        s = t - 1 - late; px = O if fill == "open" else C
        # sells ordered on an earlier close
        for j in list(pos):
            p = pos[j]
            if not np.isfinite(C[t, j]): continue
            k = R[t, j] / C[t, j]; ro = px[t, j] * k; pc = last[j] * k; _, dn = lims(t, pc); locked = Hi[t, j] == L[t, j] and C[t, j] / last[j] - 1 < -(dn - .02)
            if p["sell"] and not locked:
                x = (ro - cost * tick(ro)) / k; cash += p["u"] * x * (1 - .0025 * cost); close(log, p, j, t, x, cost); del pos[j]
        # buys
        if s >= 0:
            w = np.flatnonzero(sig[s]); w = np.array([j for j in w if j not in pos], int)
            if len(w):
                w = rng.permutation(w) if order is None else w[np.argsort(-order[s, w], kind="stable")]
                for j in w:
                    if len(pos) >= slots: break
                    if not np.isfinite(C[t, j]) or not np.isfinite(C[t - 1:t, j]).all() and late == 0: continue
                    k = R[t, j] / C[t, j]; ro = px[t, j] * k; c0 = C[s, j]; pc = C[t - 1, j] * k if np.isfinite(C[t - 1, j]) else c0 * k; up, _ = lims(t, pc)
                    if ro / pc - 1 > up - .015 or (Hi[t, j] == L[t, j] and ro > pc * 1.065): continue          # opens at, or is locked at, the upper limit
                    rx = ro + cost * tick(ro); want = min(prev / slots if risk is None else min(risk * prev * rx / (stopk * atr[s, j] * k), wmax * prev), cash / (1 + .0015 * cost)); z = prev / eq0 if const else 1.; lots = np.floor(want / z / rx / 100)      # const: lots and volume limit as if the account stayed at eq0
                    lots = z * min(lots, np.floor(cap * V[t, j] / 100), np.floor(cap * F["vol20"][s, j] / 100))
                    if lots < z or risk is None and lots * 100 * rx < .1 * prev / slots: continue
                    u = lots * 100 * k; x = rx / k; cash -= u * x * (1 + .0015 * cost)
                    pos[j] = dict(u=u, e=x, t=t, stop=x - stopk * atr[s, j], risk=stopk * atr[s, j], sell=False)
        # stops inside the day
        for j in list(pos):
            p = pos[j]
            if not np.isfinite(C[t, j]): continue
            k = R[t, j] / C[t, j]
            if L[t, j] <= p["stop"] and not p["sell"] and not (p["t"] == t and fill != "open"):
                pc = last.get(j, O[t, j]); _, dn = lims(t, pc * k)
                if Hi[t, j] == L[t, j] and C[t, j] / pc - 1 < -(dn - .02): p["sell"] = True; continue          # locked limit down: sell when it trades again
                ro = min(p["stop"], O[t, j] if p["t"] < t else p["stop"]) * k; x = (ro - cost * tick(ro)) / k; cash += p["u"] * x * (1 - .0025 * cost); close(log, p, j, t, x, cost); del pos[j]
        # mark, and exits decided on this close
        e = cash
        for j, p in pos.items():
            if np.isfinite(C[t, j]):
                last[j] = C[t, j]; p["seen"] = t
                if exitf[t, j]: p["sell"] = True
            elif t - p.get("seen", t) == 60: last[j] = last[j] * .5                                            # no trade for 60 sessions: half is written off
            e += p["u"] * last[j]
        for j in pos: last[j] = last[j]
        eq[n] = e; prev = e
    r = pd.Series(eq, DAY[a:b]); return r.pct_change().fillna(r.iloc[0] / eq0 - 1)


def close(log, p, j, t, x, cost):
    if log is not None: log.append((SYM[j], DAY[p["t"]], DAY[t], p["e"], x, (x * (1 - .0025 * cost) - p["e"] * (1 + .0015 * cost)) / p["risk"], x / p["e"] - 1, t - p["t"], p["u"] * p["e"]))


def stats(r):
    e = (1 + r).cumprod(); y = (r.index[-1] - r.index[0]).days / 365.25
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / y) - 1), 1), sharpe=round(r.mean() / r.std() * np.sqrt(242), 2), dd=round(100 * (1 - e / np.maximum(e.cummax(), 1)).max(), 1))


def years(r): return {int(y): round(100 * ((1 + g).prod() - 1), 1) for y, g in r.groupby(r.index.year)}


def signals(floor=3, near=.95, gate="notbear"):
    F = feat(); lab, br = gates(); C = Z["C"]
    with np.errstate(invalid="ignore"):
        s = (F["strength"] > floor) & (F["near"] >= near) & (F["m50"] > F["m200"]) & (C > F["m50"]) & (F["roc5"] < 20) & (F["val20"] >= 1e9)
        g = {"none": np.ones(len(lab), bool), "notbear": lab >= 0, "bull": lab > 0, "breadth": br > .5}[gate]
        ex = (C < F["hh22"] - 2.5 * F["a22"]) | (C < F["m100"])
    s = s & g[:, None]; s[:, [len(x) != 4 for x in SYM]] = False
    return s, ex


if __name__ == "__main__":
    s, ex = signals(); m = DAY.year >= 2013
    print("signals a day", round(s[m].sum() / m.sum(), 2), "names", int(s[m].any(0).sum()), "days with a signal", int(s[m].any(1).sum()), "last signal day", DAY[np.flatnonzero(s.any(1))[-1]].date())
    rs = []; log = []
    for q in range(10): rs.append(run(s, ex, seed=q, start="2013-01-02", log=log if q == 0 else None)); print(q, stats(rs[-1]), flush=True)
    M = pd.concat(rs, axis=1); av = M.mean(axis=1); print("mean of ten accounts", stats(av), years(av))
    t = pd.DataFrame(log, columns="sym buy sell e x R ret hold size".split()); t.to_csv(H / "data/yhl_trades.csv", index=False)
    print("trades", len(t), "win", round(100 * (t.R > 0).mean(), 1), "avg R", round(t.R.mean(), 2), "hold", t.hold.median(), "buy days", t.buy.nunique(), "names", t.sym.nunique())
    M.to_parquet(H / "data/yhl_fixed.parquet"); av.rename("ret").rename_axis("date").to_csv(H / "returns_yhl_rebuilt_fixed.csv")
