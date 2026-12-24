"""IDX Opening Range Break v4, rebuilt from its YAML text. Own signals and own hourly account; no lab code.
Hourly prices are put on the daily table's total-return scale, so splits and dividends cannot create money."""
import sys
import numpy as np, pandas as pd
from yhl import H, DAY, SYM, Z, tick, gates, stats, years
LAB, B50 = gates(); C = pd.DataFrame(Z["C"]).ffill(limit=5); m20 = C.rolling(20).mean(); B20 = ((C > m20).sum(axis=1) / m20.notna().sum(axis=1)).to_numpy()
DI = {d: i for i, d in enumerate(DAY)}; SI = {c: j for j, c in enumerate(SYM)}
skipped = []                                                                                                    # buys refused because the stock was locked at its upper limit
COL = "O H L C V R a14 a70 state orb exit rawk pc last".split()


def build(n):
    d = pd.read_parquet(H / f"data/h_{n}.parquet"); d["h"] = d.time.dt.hour; d["day"] = d.time.dt.normalize()
    d = d[d.h.isin([9, 10, 11, 13, 14, 15, 16]) & (d.close > 0) & (d.high >= d.low) & d.sym.isin(SI) & d.day.isin(DI)]
    if n == "old":                                                                                            # Kaggle pads hours without a trade with a copy of the bar before; a real 09:00 bar has no volume either
        pcl = d.groupby("sym").close.shift(1); dayv = d.groupby(["sym", "day"]).volume.transform("sum"); copy = (d.high == d.low) & (d.close == pcl); d = d[(d.volume > 0) | ((d.h == 9) & (dayv > 0) & ~copy)]
    T = np.sort(d.time.unique()); S = sorted(d.sym.unique()); ti = {t: i for i, t in enumerate(T)}; A = {k: np.full((len(T), len(S)), np.nan, "float32") for k in COL}; bad = 0
    for j, (c, g) in enumerate(d.groupby("sym")):
        if len(g) < 400: continue
        i = np.array([ti[t] for t in g.time.to_numpy()]); di = np.array([DI[x] for x in g.day]); jj = SI[c]; raw = Z["R"][di, jj]; adj = Z["C"][di, jj]
        lastc = g.groupby("day").close.transform("last").to_numpy(); q = pd.Series(lastc / raw); k = q.rolling(35, center=True, min_periods=1).median().ffill().bfill().to_numpy(); k = np.where(np.abs(k - 1) < .03, 1., k); bad += (np.abs(q / k - 1) > .1).sum()
        f = pd.Series(adj / raw).ffill().bfill().to_numpy() / k                                                      # hourly quote to total return
        o, h, l, x, v = (g[z].to_numpy(float) for z in ("open", "high", "low", "close", "volume")); o, h, l, x = (z * f for z in (o, h, l, x)); s = pd.Series(x); p = s.shift(1); V = pd.Series(v)
        tr = pd.Series(np.fmax(h - l, np.fmax((h - p).abs(), (l - p).abs()))); tr[0] = h[0] - l[0]; w = lambda n: tr.ewm(alpha=1 / n, adjust=False, min_periods=n).mean(); e = lambda n: s.ewm(span=n, adjust=False, min_periods=n).mean(); a14, a70, e70 = w(14), w(70), e(70)
        dh = pd.Series(h).groupby(g.day.to_numpy()).cummax(); same = g.day.to_numpy()[1:] == g.day.to_numpy()[:-1]; orh = dh.shift(1); orh[~np.r_[False, same]] = np.nan
        score = (100 * (s / s.shift(35) - 1) > 7.5).astype(int) + (s > 1.06 * e70) + (s > 1.11 * e(350)) + (e70 > 1.02 * e70.shift(35)) + ((s - s.shift(35)).abs() / s.diff().abs().rolling(35).sum() > .25) + ((s / f * V).rolling(140).mean() * 7 > 12e9)
        st = (s > e(35)) & ((a14 / s).rolling(350).rank(pct=True) < .75) & (V.rolling(7).mean() / V.rolling(140).mean() < 2) & (score >= 3)
        for z, y in dict(O=o, H=h, L=l, C=x, V=v, a14=a14, a70=a70, state=st, orb=(s > orh) & (V / V.rolling(20).mean() > 1.2), exit=s < s.rolling(70).max() - 6 * a70, rawk=1 / f).items(): A[z][i, j] = np.asarray(y, "float32")
        pcl = pd.Series(x).groupby(g.day.to_numpy()).last().shift(1); A["pc"][i, j] = pcl.reindex(g.day.to_numpy()).to_numpy()
    T = pd.DatetimeIndex(T); pdx = np.array([DI[x] - 1 for x in T.normalize()]); hr = T.hour
    A = {k: v for k, v in A.items() if k not in ("R", "last")}; A.update(lab=LAB[pdx], b50=B50[pdx], b20=B20[pdx], hour=np.array(hr), T=T.values, sym=np.array(S), dn=np.array([0.]))
    np.savez(H / f"data/orb_{n}.npz", **A); print(n, len(T), len(S), "bars off scale", int(bad), flush=True)


def load(n): return dict(np.load(H / f"data/orb_{n}.npz"))


def signals(A, gate=True, orb=True):
    g = (A["b50"] > .5) & (A["b20"] < .65) & np.isin(A["hour"], [10, 11]) & ((A["lab"] > 0) if gate else True)
    return (A["state"] == 1) & ((A["orb"] == 1) if orb else True) & g[:, None]


def run(A, sig, seed=0, cost=1., late=0, start=None, end=None, stopk=5., risk=.01, cap=.2, vol=.05, eq0=1e8, log=None, barlock=False, const=False):
    from yhl import DN, DAY as D
    O, Hi, L, C, V, K, a14, X, PC = (A[k] for k in ("O", "H", "L", "C", "V", "rawk", "a14", "exit", "pc")); T = pd.DatetimeIndex(A["T"]); rng = np.random.default_rng(seed); dn0 = DN[[DI[x] for x in T.normalize()]]; day = T.normalize()
    a = 0 if start is None else T.searchsorted(pd.Timestamp(start)); b = len(T) if end is None else T.searchsorted(pd.Timestamp(end) + pd.Timedelta(days=1)); cash = eq0; pos = {}; last = {}; E = np.zeros(b - a); prev = eq0; order = {}; nopen = []
    dv = pd.DataFrame(np.nan_to_num(V)).rolling(140, min_periods=20).mean().to_numpy() * 7
    PB = pd.DataFrame(C).ffill().shift(1).to_numpy() if barlock else None                                  # barlock: the lab's test, one flat bar 6.5% or more from the bar before
    for n, t in enumerate(range(a, b)):
        live = np.isfinite(C[t])
        for j in list(pos):
            p = pos[j]
            if not live[j]: continue
            k = K[t, j]; ro = O[t, j] * k; ref = PC[t, j] * k; up = .35 if ref < 200 else .25 if ref <= 5000 else .2; d = dn0[t] or up; lock = Hi[t, j] == L[t, j] and (O[t, j] / PB[t, j] - 1 <= -.065 if barlock else C[t, j] / PC[t, j] - 1 < -(d - .02)); dead = V[t, j] == 0 and Hi[t, j] == L[t, j] and A["hour"][t] != 9
            if p["sell"] and not lock and not dead: x = (ro - cost * tick(ro)) / k; cash += p["u"] * x * (1 - .0025 * cost); out(log, p, j, t, x, cost, T, A); del pos[j]
        for j, (s, wait) in list(order.items()):
            if not live[j]: continue
            if wait > 0: order[j] = (s, wait - 1); continue
            del order[j]
            if j in pos or V[t, j] == 0 or day[t] != day[s] and late == 0 and (day[t] - day[s]).days > 4: continue
            k = K[t, j]; ro = O[t, j] * k; ref = PC[t, j] * k; up = .35 if ref < 200 else .25 if ref <= 5000 else .2
            if (Hi[t, j] == L[t, j] and O[t, j] / PB[t, j] - 1 >= .065) if barlock else (ro / ref - 1 > up - .015): skipped.append((t, j)); continue
            rx = ro + cost * tick(ro); r = stopk * a14[s, j] * k; want = min(risk * prev / r, cap * prev / rx, cash / rx / (1 + .0015 * cost)); z = prev / eq0 if const else 1.; lots = z * np.floor(min(want / z, vol * dv[s, j]) / 100)
            if lots < z: continue
            u = lots * 100 * k; x = rx / k; cash -= u * x * (1 + .0015 * cost); pos[j] = dict(u=u, e=x, t=t, stop=x - r / k, risk=r / k, sell=False)
        for j in list(pos):
            p = pos[j]
            if live[j] and L[t, j] <= p["stop"] and not p["sell"]:
                k = K[t, j]; d = dn0[t] or .25
                if Hi[t, j] == L[t, j] and (O[t, j] / PB[t, j] - 1 <= -.065 if barlock else C[t, j] / PC[t, j] - 1 < -(d - .02)): p["sell"] = True; continue
                ro = min(p["stop"], O[t, j] if p["t"] < t else p["stop"]) * k; x = (ro - cost * tick(ro)) / k; cash += p["u"] * x * (1 - .0025 * cost); out(log, p, j, t, x, cost, T, A); del pos[j]
        e = cash
        for j, p in pos.items():
            if live[j]:
                last[j] = C[t, j]
                if X[t, j] == 1: p["sell"] = True
            e += p["u"] * last.get(j, p["e"])
        w = rng.permutation(np.flatnonzero(sig[t]))
        for j in w:
            if j not in pos and j not in order: order[j] = (t, late)
        E[n] = e; prev = e; nopen.append(len(pos))
    q = pd.Series(E, day[a:b]).groupby(level=0).last(); r = q.pct_change().fillna(q.iloc[0] / eq0 - 1); r.attrs["open"] = float(np.mean(nopen)); return r


def out(log, p, j, t, x, cost, T, A):
    if log is not None: log.append((A["sym"][j], T[p["t"]], T[t], p["e"], x, (x * (1 - .0025 * cost) - p["e"] * (1 + .0015 * cost)) / p["risk"], x / p["e"] - 1, p["u"] * p["e"]))


if __name__ == "__main__":
    for n in ("old", "new"):
        if "build" in sys.argv or not (H / f"data/orb_{n}.npz").exists(): build(n)
        A = load(n); s = signals(A); T = pd.DatetimeIndex(A["T"]); w = s.any(1); print(n, "signals", int(s.sum()), "days", T[w].normalize().nunique(), "first", T[w][0] if w.any() else "", "last", T[w][-1] if w.any() else "", "without the bull gate", int(signals(A, gate=False).sum()))
        log = []; R = [run(A, s, seed=q, log=log if q == 0 else None, start="2020-05-29" if n == "old" else "2025-04-24") for q in range(5)]; a = pd.concat(R, axis=1).mean(axis=1)
        print("each", [float(stats(r)["cagr"]) for r in R], "mean", stats(a), {k: float(v) for k, v in years(a).items()}); t = pd.DataFrame(log, columns="sym buy sell e x R ret size".split()); t.to_csv(H / f"data/orb_trades_{n}.csv", index=False)
        print("trades", len(t), "win", round(100 * (t.R > 0).mean(), 1), "avg R", round(t.R.mean(), 2), "entry days", t.buy.dt.normalize().nunique(), "names", t.sym.nunique(), "last sell", t.sell.max(), "average open", R[0].attrs["open"], flush=True); a.to_csv(H / f"data/orb_{n}.csv")
