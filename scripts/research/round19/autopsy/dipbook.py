"""Dip book: resting swing limit plans (levels from screener/limits.py), only on the side the alt market moved over the last k days.
Slot portfolio marked daily at 1x. Uses the stored 2020-2026 plans (exact live code path) and the round-17 daily perp panel."""
import glob, sys, numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).parent; R = H.parents[3] / "data/results/research/crypto_round7/limits_hist"; P = H.parents[1] / "round17/data"
D0 = 18262  # 2020-01-01
def book():
    f = H / "data/swing_fills.parquet"
    if f.exists(): return pd.read_parquet(f)
    C = "coin side t_dec level L stop close perp atr L_hold_filled".split() + [f"{a}_{x}" for a in ("L_hold", "L_prot", "M_hold") for x in "r fee_r fund_r fill_ts exit_ts dist fp".split()]
    x = [d[C] for p in glob.glob(str(R / "work1_swing_k1/*.parquet")) if len(d := pd.read_parquet(p)) and set(C) <= set(d)]
    d = pd.concat(x, ignore_index=True); d = d[d.perp].drop(columns="perp"); d.to_parquet(f); return d
def panel():
    c = pd.read_parquet(P / "close.parquet"); c = c[[x for x in c if x.startswith("binance:")]]; c.columns = [x[8:] for x in c]
    q = pd.read_parquet(P / "qv.parquet"); q = q[[x for x in q if x.startswith("binance:")]]; q.columns = [x[8:] for x in q]
    c.index = q.index = [D0 + (t - pd.Timestamp("2020-01-01", tz="UTC")).days for t in c.index]
    r = c.pct_change(fill_method=None).clip(-.9, 3); liq = q.rolling(30, min_periods=10).median().shift(1).rank(axis=1, ascending=False)
    idx = r.where(liq <= 100).mean(axis=1)
    return c, idx, liq
d, (px, idx, liq) = book(), panel()
logi = np.log1p(idx.fillna(0)).cumsum()
A = {k: v for k, v in zip(px.columns, px.to_numpy().T)}; I0 = px.index[0]; ND = len(px)
def sim(sig, col="L_hold", slots=40, side="both", keep=None, cost2=False, rnd=None):
    """Daily returns. sig: Series day -> +1/-1 known at that day's 00:00 UTC. First come first served on `slots` equal slots, 1 position a coin."""
    f = d[d[col + "_r"].notna() & ((col[0] != "L") | d.L_hold_filled)]
    if keep is not None: f = f[keep(f)]
    day = (f.t_dec // 86400).astype(int); s = np.where(f.side == "long", 1, -1)
    m = (day.map(sig) == s) if rnd is None else pd.Series(rnd.random(len(f)) < rnd_share(day.map(sig) == s), f.index)
    if side != "both": m &= f.side == side
    f = f[m].sort_values(col + "_fill_ts")
    pnl = np.zeros(ND); gross = np.zeros(ND); net = np.zeros(ND); free = [0.0] * slots; busy = {}; n = 0
    fr = f[col + "_dist"] / f[col + "_fp"]; tot = f[col + "_r"] * fr - (f[col + "_fee_r"] * fr if cost2 else 0)
    if cost2: tot -= .001
    for coin, sd, fp, a, b, T in zip(f.coin, f.side, f[col + "_fp"], f[col + "_fill_ts"], f[col + "_exit_ts"], tot):
        i = int(np.argmin(free))
        if free[i] > a or busy.get(coin, 0) > a: continue
        free[i] = b; busy[coin] = b; n += 1
        x, y = int(a // 86400) - I0, min(int(b // 86400) - I0, ND - 1)
        if x >= ND: continue
        q = 1 if sd == "long" else -1; path = A.get(coin)
        if y > x and path is not None:
            z = path[x:y] / fp; z0 = z[0]
            if np.isfinite(z0) and z0 > 0:
                z = z / 1000.0 ** round(np.log10(z0) / 3); z = pd.Series(z).ffill().to_numpy(); m2m = q * (z - 1)
            else: m2m = np.linspace(0, T, y - x + 1)[1:]
            v = np.append(m2m, T)
        else: v = np.r_[np.linspace(0, T, y - x + 1)[1:], T] if y > x else np.array([T])
        pnl[x:y + 1] += np.diff(np.r_[0, v]) / slots; gross[x:y + 1] += 1 / slots; net[x:y + 1] += q / slots
    return pd.Series(pnl, pd.to_datetime(px.index * 86400, unit="s")), n, gross, net
def rnd_share(m): return m.mean()
def stats(r):
    e = (1 + r).cumprod(); yr = r.groupby(r.index.year).apply(lambda x: (1 + x).prod() - 1)
    return dict(cagr=round((e.iloc[-1] ** (365 / len(r)) - 1) * 100, 1), sh=round(r.mean() / r.std() * 365 ** .5, 2), dd=round((1 - e / e.cummax()).max() * 100, 1), yrs=(yr * 100).round().astype(int).tolist())
def mom(k): return np.sign(logi - logi.shift(k)).shift(1)
if __name__ == "__main__":
    for k in (1, 3, 7, 14):
        for side in ("both", "long", "short"):
            r, n, g, nt = sim(mom(k), side=side); print(k, side, n, "gross %.2f net %.2f" % (g.mean(), nt.mean()), stats(r), "corr idx %.2f" % np.corrcoef(r.values[30:], idx.fillna(0).values[30:])[0, 1])
    print("prot", stats(sim(mom(3), "L_prot")[0])); print("mkt", stats(sim(mom(3), "M_hold")[0])); 
    one = pd.Series(1, idx.index); print("all long", stats(sim(one)[0]), "all short", stats(sim(-one)[0])); print("idx", stats(pd.Series(idx.fillna(0).values, pd.to_datetime(px.index * 86400, unit="s"))))
