"""Independent rebuild, step 4: signals, daily marked book, rolling choice. Imported by stress.py."""
import pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.dont_write_bytecode = True
H = Path(__file__).resolve().parent; R19 = H.parents[1] / "round19"; D = R19 / "options/data"; sys.path.insert(0, str(R19 / "review_options"))
from extract import black
U = "UTC"; Y = 365.0; DAYS = pd.date_range("2019-07-01", "2026-12-22", tz=U); NIX = pd.Series(range(len(DAYS)), DAYS)
SIG = {c: v for c, v in pickle.load(open(R19 / "review_options/data/mine.pkl", "rb"))[1].items()}  # raw DVOL 08:00 (near-money IV of raw prints before 24 Mar 2021) and its rank
def dvol_rank(c, start=None):
    s = SIG[c][0] if start is None else SIG[c][0][start:]
    rk = lambda n: s.rolling(f"{n}D", min_periods=90).apply(lambda v: ((v < v[-1]).sum() + ((v == v[-1]).sum() + 1) / 2) / len(v), raw=True)
    return (rk(365) + rk(180)) / 2
def load_state(cut="2021-01-01"):  # perps from the cut, spot before it
    p = pd.read_parquet(H / "data/state_perp.parquet").state; s = pd.read_parquet(H / "data/state_spot.parquet").state
    return pd.concat([s[s.index < cut], p[p.index >= cut]]).sort_index()

def load():
    T = pd.concat([pd.read_parquet(H / f"data/trades_{c}.parquet") for c in ("BTC", "ETH")], ignore_index=True); T = T[T.day >= DAYS[0]].reset_index(drop=True); return T

def paths(T, price="cr_pre", cm=1.0, extra=0.0):
    """net P&L of each trade per $1 of notional, day by day, marked at 08:00 (vol moves with DVOL). Returns list of (first day index, array)."""
    PX = {c: pd.read_parquet(D / f"perp_{c}.parquet").perp for c in ("BTC", "ETH")}; S8 = {c: x[x.index.hour == 8] for c, x in PX.items()}
    for c in S8: S8[c].index = S8[c].index.normalize(); S8[c] = S8[c].reindex(DAYS).ffill()
    V = {c: SIG[c][0].reindex(DAYS).ffill() for c in S8}; out = []
    for r in T.itertuples():
        i0 = NIX[r.day]; i1 = min(NIX.get(r.exp, len(DAYS) - 1), len(DAYS) - 1); ix = np.arange(i0 + 1, i1 + 1)
        if not len(ix): out.append((i0, np.zeros(0))); continue
        S = S8[r.c].values[ix]; q = np.clip(V[r.c].values[ix] / V[r.c].values[i0], .4, 2.5); q = np.where(np.isfinite(q), q, 1); d = DAYS[ix]
        tau = np.maximum((r.exp - d).days.values.astype(float), 0) / Y; tot = (r.exp + pd.Timedelta(hours=8) - r.day - pd.Timedelta(hours=12)).total_seconds() / 86400 / Y
        val = np.zeros(len(ix))
        for cp, K, sd, s, p, pp, hs, pay, ad in r.legs:
            F = S * np.exp(r.b * tau / tot); val += sd * np.where(tau > 0, black(F, K, np.maximum(tau, 1e-6), s * q, cp), 0) * S / r.S0
        cost = cm * (r.sp + r.fee) + extra * r.sp; cr = getattr(r, price)
        cum = val + cr - cost
        if not r.live: cum[-1] = (r.hit - cm * (r.fee + r.dv) - extra * r.sp) if price == "hit" else cr + r.pay - cost - cm * r.dv
        out.append((i0 + 1, np.diff(cum, prepend=0.)))
    return out

def daily(T, P, w):
    """w = notional / equity at entry per trade (0 = no trade). Compounded daily returns."""
    dp = np.zeros(len(DAYS) + 1); eq = np.ones(len(DAYS)); by = {}
    for j in np.flatnonzero(w): by.setdefault(NIX[T.day.values[j] if False else T.day.iloc[j]], []).append(j)
    for i in range(len(DAYS)):
        if i: eq[i] = eq[i - 1] + dp[i]
        for j in by.get(i, []):
            a, x = P[j]; dp[a:a + len(x)] += x * w[j] * eq[i]
    e = pd.Series(eq, DAYS); return e.pct_change().fillna(0)

def stat(r, y0="2021"):
    r = r[y0:]; e = (1 + r).cumprod(); n = len(r) / 365
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / n) - 1), 2), sh=round(r.mean() / r.std() * 365 ** .5, 2) if r.std() else 0, dd=round(100 * (1 - e / e.cummax().clip(lower=1)).max(), 1),
                yr={int(y): round(100 * ((1 + g).prod() - 1), 1) for y, g in r.groupby(r.index.year)})
SETS = {"all": ("IB", "IC", "PS"), "PS": ("PS",), "IC": ("IC",), "IB": ("IB",)}
def weights(T, st, dv, thr=.6, thr2=None, ks="all", fri=False, coins=("BTC", "ETH"), key=(1, 1), lag=1):
    s = st.shift(lag).reindex(T.day).values; v = np.where(T.c == "BTC", dv["BTC"].reindex(T.day).values, dv["ETH"].reindex(T.day).values)
    on = np.ones(len(T), bool)
    if key[0]: on &= np.nan_to_num(v, nan=-1) >= thr
    if key[1]: on &= np.nan_to_num(s, nan=-1) >= (thr if thr2 is None else thr2)
    on &= T.k.isin(SETS[ks]).values & T.c.isin(coins).values
    if fri: on &= (T.n == 7).values
    return on * (1.0 if fri else 1 / 7) / len(coins) / len(SETS[ks])

def picked(T, st, dv, **k):  # the lab's stated picks: 2021 put spread, then all three, both daily at 0.6
    y = T.day.dt.year.values; return np.where(y <= 2021, weights(T, st, dv, ks="PS", **k), weights(T, st, dv, ks="all", **k))
if __name__ == "__main__":
    T = load(); st = load_state(); dv = {c: dvol_rank(c) for c in ("BTC", "ETH")}
    for nm, a in {"pre-order smile, 1x cost": {}, "post-order smile": dict(price="cr_post"), "2x costs": dict(cm=2)}.items():
        X = T[T[a.get("price", "cr_pre")].notna()].reset_index(drop=True); P = paths(X, **a); w = picked(X, st, dv); r = daily(X, P, w); print(nm, stat(r), "trades 2021+", int((w[(X.day >= "2021-01-01")] > 0).sum()))
        if not a: r["2021":].rename("ret").rename_axis("date").to_csv(H / "data/mine.csv"); pickle.dump((X, P, w), open(H / "data/base.pkl", "wb"))
    L = pd.read_csv(H.parent / "crypto_regime/returns_as_one_seller.csv", index_col=0, parse_dates=True).ret; L.index = L.index.tz_localize(U) if L.index.tz is None else L.index; print("lab file", stat(L))
    m = pd.read_csv(H / "data/mine.csv", index_col=0, parse_dates=True).ret; j = pd.concat([m, L], axis=1).dropna(); print("daily corr", round(j.corr().iloc[0, 1], 3), "weekly", round(((1 + j).resample("W-FRI").prod() - 1).corr().iloc[0, 1], 3))
