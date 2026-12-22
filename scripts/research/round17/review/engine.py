"""Blind replication of the taker + funding book, from the task text only. All inputs dated D are used from D+1 (shift 1)."""
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd

C = Path(__file__).resolve().parent / "cache"
MAJ = {"BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"}
IS = ("2020-09-01", "2023-12-31"); OOS = ("2024-01-01", "2026-11-30")


@lru_cache(None)
def P(k):
    return pd.read_parquet(C / f"{k}.parquet")


def features(tk_days=7, fd_days=3):
    qv = P("qv"); close = P("close")
    bars = close.notna()
    f = {}
    f["n"] = bars.cumsum().shift(1)
    f["med"] = qv.rolling(30, min_periods=25).median().shift(1)
    f["tk"] = P("taker").rolling(tk_days, min_periods=min(5, tk_days)).mean().shift(1)
    f["fd"] = P("fsum").reindex(columns=qv.columns).rolling(fd_days, min_periods=min(2, fd_days)).mean().shift(1)
    ret = close.ffill().where(close.bfill().notna()).pct_change(fill_method=None)
    f["vol"] = ret.rolling(30, min_periods=20).std().shift(1).clip(lower=0.01)
    f["live"] = (qv.shift(1) > 0) & P("alive")  # traded yesterday, and still listed at the open
    return f


def target(f, top, frac=0.2, score=None, side="both", mask=None, minq=2e6):
    ok = (f["n"] >= 30) & (f["med"] >= minq) & f["live"]
    if mask is not None: ok &= mask
    inu = f["med"].where(ok).rank(axis=1, ascending=False, method="first") <= top
    both = inu & f["tk"].notna() & f["fd"].notna()
    a = f["tk"].where(both).rank(axis=1, pct=True); b = f["fd"].where(both).rank(axis=1, pct=True)
    s = a - b if score is None else score(a, b)
    n = s.notna().sum(axis=1); k = np.floor(n * frac)
    r = s.rank(axis=1, method="first")
    iv = 1 / f["vol"]
    out = []
    for leg in (r.gt(n - k, axis=0) & s.notna(), r.le(k, axis=0)):
        w = iv.where(leg); w = w.div(w.sum(axis=1), axis=0) * 0.5
        out.append(w.fillna(0.0))
    L, S = out
    w = L - S if side == "both" else (L if side == "long" else -S)
    w[n < 15] = 0.0
    return w


def position(tgt, h):
    w = sum(tgt.shift(i).fillna(0.0) for i in range(h)) / h
    return w.where(P("alive"), 0.0)  # an ended coin is closed at its last close


def pnl(w, delay=0, mult=1.0, slip=None, drift=False, detail=False):
    px = P(f"px{delay}"); r = (px.shift(-1) / px - 1)
    # last panel day: no 1 December open, so use the 30 November close
    if delay == 0: r.loc["2026-11-30"] = P("close").loc["2026-11-30"] / px.loc["2026-11-30"] - 1
    r = r.fillna(0.0); fp = P(f"fp{delay}").reindex(columns=w.columns).fillna(0.0)
    s = pd.Series([2e-4 if c in MAJ else 10e-4 for c in w.columns], w.columns) if slip is None else slip
    prev = w.shift(1).fillna(0.0)
    if drift: prev = prev * (1 + r.shift(1).fillna(0.0))
    dw = (w - prev).abs()
    cost = dw * (5e-4 + s) * mult
    a = pd.DataFrame({"price": (w * r).sum(axis=1), "fund": -(w * fp).sum(axis=1), "cost": -cost.sum(axis=1), "turn": dw.sum(axis=1)})
    a["net"] = a.price + a.fund + a.cost
    return (a, w * r - w * fp - cost) if detail else a


def stats(x, win):
    x = x.loc[win[0]:win[1]]
    eq = (1 + x).cumprod(); m = (1 + x).resample("ME").prod() - 1
    return dict(sharpe=x.mean() / x.std() * 365 ** .5, ret=x.mean() * 365, mdd=(eq / eq.cummax().clip(lower=1) - 1).min(), posm=(m > 0).mean())


def book(f=None, delay=0, mult=1.0, tops=(40, 80), holds=(7, 14), parts=False, **kw):
    f = f or features()
    pk = {k: kw.pop(k) for k in ("slip", "drift", "detail") if k in kw}
    ws = [position(target(f, t, **kw), h) for t in tops for h in holds]
    rs = [pnl(w, delay, mult, **({k: v for k, v in pk.items() if k != "detail"})) for w in ws]
    avg = sum(rs) / len(rs)
    return (avg, sum(ws) / len(ws), rs) if parts else avg


if __name__ == "__main__":
    f = features(); lines = []
    # self-check: gross 1, net 0 whenever the book is on; no weight before a coin has 30 bars
    t = target(f, 80); on = t.abs().sum(axis=1) > 0
    assert np.allclose(t[on].abs().sum(axis=1), 1) and np.allclose(t[on].sum(axis=1), 0)
    assert not (t.ne(0) & ~(f["n"] >= 30)).any().any()
    for mult in (1.0, 2.0):
        a, w, rs = book(f, mult=mult, parts=True)
        for nm, win in (("2020-09..2023", IS), ("2024..2026-11", OOS)):
            q = stats(a.net, win); lines.append(f"cost {mult:.0f}x {nm}: Sharpe {q['sharpe']:.2f} ret/yr {q['ret']:+.1%} maxDD {q['mdd']:.1%} months+ {q['posm']:.0%}")
            z = a.loc[win[0]:win[1]]
            if mult == 1: lines.append(f"   price {z.price.mean()*365:+.1%} funding {z.fund.mean()*365:+.1%} cost {z.cost.mean()*365:+.1%} turnover/day {z.turn.mean():.3f} | four books " + " ".join(f"{stats(r.net, win)['sharpe']:.2f}" for r in rs))
        lines.append("   by year " + " ".join(f"{y}:{v:+.1%}" for y, v in a.net.loc[IS[0]:OOS[1]].groupby(lambda i: i.year).sum().items()))
    print("\n".join(lines))
    a.to_parquet(C / "book2x.parquet"); book(f).to_parquet(C / "book1x.parquet"); w.to_parquet(C / "w.parquet")
    Path(C.parent / "stage1.txt").write_text("\n".join(lines))
