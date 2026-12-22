"""Part B of PREREG.md: volatility-managed exposure, design data only. Writes sizing.csv."""
import sys

import numpy as np
import pandas as pd
from ranges import HERE, ROOT, SEAL, bars, dvol, ihsg_x  # noqa: F401

sys.path.insert(0, str(ROOT / "scripts/research/round17"))
rng = np.random.default_rng(18)


def exposure(f, cap, year):
    raw = (f.rolling(year, min_periods=60).median() / f).clip(upper=cap)
    w, held = [], np.nan
    for v in raw.to_numpy():
        if np.isfinite(v) and not abs(v - held) <= .1 * held:
            held = v
        w.append(held)
    return pd.Series(w, f.index)


def run(w, r, buy, sell):
    """r: return earned while holding the weight in the same row (already lagged); cost on each change."""
    d = w.diff().fillna(w.iloc[0])
    return w * r - d.clip(lower=0) * buy + d.clip(upper=0) * sell


def st(x, ann):
    eq = (1 + x).cumprod()
    return x.mean() / x.std() * ann**.5, (eq.iloc[-1] ** (ann / len(x)) - 1) * 100, -(eq / eq.cummax() - 1).min() * 100


def judge(asset, name, w, r, buy, sell, ann, ctrl=None, cost_of=None):
    k = w.notna() & r.notna()
    w, r = w[k], r[k]
    pay = cost_of or (lambda v, m: run(v, r, buy * m, sell * m))
    flat = pd.Series(w.mean(), w.index)
    x, x2, b, b2 = pay(w, 1), pay(w, 2), pay(flat, 1), pay(flat, 2)
    (s, y, dd), (sb, yb, ddb) = st(x, ann), st(b, ann)
    odd = np.asarray(w.index.quarter % 2 == 1)
    dif = lambda m: st(x[m], ann)[0] - st(b[m], ann)[0]  # noqa: E731
    pl = [st(pay(pd.Series(np.roll(w.to_numpy(), int(j)), w.index), 1), ann)[0] for j in rng.integers(30, len(w) - 30, 500)]
    n, bl = len(w), 20
    xa, ba, bs = x.to_numpy(), b.to_numpy(), []
    for _ in range(2000):
        i = (rng.integers(0, n, n // bl)[:, None] + np.arange(bl)).ravel() % n
        bs.append((xa[i].mean() / xa[i].std() - ba[i].mean() / ba[i].std()) * ann**.5)
    lo, hi = np.quantile(bs, [.025, .975])
    row = dict(asset=asset, f=name, start=str(w.index[0].date()), end=str(w.index[-1].date()), mean_w=w.mean(), turn_yr=w.diff().abs().sum() / len(w) * ann, sr=s, sr_base=sb, d_sr=s - sb,
               ci_lo=lo, ci_hi=hi, d_odd=dif(odd), d_even=dif(~odd), sr_2x=st(x2, ann)[0], d_sr_2x=st(x2, ann)[0] - st(b2, ann)[0], yr=y, yr_base=yb, dd=dd, dd_base=ddb, placebo95=np.quantile(pl, .95),
               by_year=" ".join(f"{q}:{x[x.index.year == q].sum() * 100:+.0f}/{b[b.index.year == q].sum() * 100:+.0f}" for q in sorted(set(x.index.year))))
    gain = lambda s0, y0, d0: s - s0 >= .15 or (dd <= .8 * d0 and y >= .95 * y0 and y > 0)  # noqa: E731
    es = lambda v: v[v <= v.quantile(.01)].mean() * 100  # noqa: E731
    uneven = lambda v: (lambda q: q.std() / q.mean())(v.resample("ME").std())  # noqa: E731
    row |= dict(es1=es(x), es1_base=es(b), uneven=uneven(x), uneven_base=uneven(b), sr_T30=st(pay(ctrl.reindex(w.index).ffill(), 1), ann)[0] if ctrl is not None else np.nan)
    row["pass"] = gain(sb, yb, ddb) and row["d_odd"] > 0 and row["d_even"] > 0 and row["sr_2x"] > 0 and s > row["placebo95"]
    if ctrl is not None and row["pass"]:
        c = pay(ctrl.reindex(w.index).ffill(), 1)
        sc = st(c * w.mean() / ctrl.reindex(w.index).mean(), ann)
        row["pass"] = gain(*sc)
    return row


def perp(sym):
    b = bars(sym).resample("D").agg({"open": "first", "close": "last"})
    f = pd.read_parquet(ROOT / f"data/cache/binance_vision/funding/{sym}.parquet", filters=[("t", "<", SEAL["crypto"])])["rate"]
    f = f.groupby((f.index.round("min") - pd.Timedelta(minutes=1)).floor("D")).sum()  # a 00:00 stamp belongs to the day before
    return np.log(b["close"]).diff(), (b["open"].shift(-1) / b["open"] - 1).fillna(b["close"] / b["open"] - 1) - f.reindex(b.index).fillna(0)


def crypto_forecasts(sym, lc):
    s = pd.read_parquet(HERE / f"cache/scale_{sym[:3]}.parquet")
    return {"T30": lc.rolling(30).std(), "T7": lc.rolling(7).std(), "M": s["C6"], "DV": dvol().resample("D").last()}


def main():
    rows = []
    B = book_weights()
    for sym in ("BTCUSDT", "ETHUSDT"):
        lc, r = perp(sym)
        W = {k: exposure(f, 1.5, 365).shift(1) for k, f in crypto_forecasts(sym, lc).items()}  # known at the close, held the next day
        for k, w in W.items():
            rows.append(judge(sym[:3], k, w["2021-06-01" if k == "DV" else "2021-03-01":], r, 7e-4, 7e-4, 365, W["T30"] if k in ("M", "DV") else None))
    # the Flow Book: scale all weights, costs on the scaled book
    K, Wb = B
    ret = K.pnl(Wb)
    lc, _ = perp("BTCUSDT")
    F = crypto_forecasts("BTCUSDT", lc)
    F["T30"], F["T7"] = ret.rolling(30).std(), ret.rolling(7).std()
    F["btcT30"] = lc.rolling(30).std()
    F["M"], F["DV"] = F["M"], F["DV"]
    W = {k: exposure(f[f > 0], 1.5, 365).reindex(ret.index).shift(1) for k, f in F.items()}
    for k, w in W.items():
        w = w["2021-06-01" if k == "DV" else "2021-03-01":]
        pay = lambda v, m: K.pnl(Wb.reindex(v.index).mul(v, axis=0).reindex(ret.index).fillna(0), m).reindex(v.index)  # noqa: E731
        rows.append(judge("BOOK", k, w, ret, 0, 0, 365, W["T30"] if k in ("M", "DV") else None, pay))
    # IHSG
    px = pd.read_parquet(ROOT / "data/cache/brief/predict_daily.parquet", columns=["^JKSE"], filters=[("Date", "<", SEAL["ihsg"]), ("Date", ">=", pd.Timestamp("1996-01-01"))])["^JKSE"].dropna()
    lc = np.log(px).diff()
    s = pd.read_parquet(HERE / "cache/scale_IHSG.parquet")["C6"]
    W = {k: exposure(f, 1.0, 250).shift(2) for k, f in {"T30": lc.rolling(22).std(), "T7": lc.rolling(5).std(), "M": s}.items()}
    for k, w in W.items():
        rows.append(judge("IHSG", k, w["2010":], px.pct_change(), .0025, .0035, 245, W["T30"] if k == "M" else None))
    t = pd.DataFrame(rows)
    t.to_csv(HERE / "sizing.csv", index=False)
    print(t[["asset", "f", "sr", "sr_base", "d_sr", "sr_T30", "sr_2x", "d_sr_2x", "es1", "es1_base", "uneven", "uneven_base", "pass"]].round(2).to_string(index=False))


def book_weights():
    import audit_book as A
    import book as K
    b = K.Book()  # sealed at 2024-01-01 inside
    return b, A.ens(b)


if __name__ == "__main__":
    main()
