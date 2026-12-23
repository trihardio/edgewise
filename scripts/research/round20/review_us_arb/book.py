"""Reviewer rebuild of the Shield book, written from the claim text before opening the lab's code.
Inputs: raw Yahoo fund files through round 19's reviewer loader and that reviewer's own walk-forward forecasts (not the lab's)."""
import pathlib, sys, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
W = pathlib.Path(__file__).parent; R = W.parents[1]; sys.path.insert(0, str(R / "round19/review_wildcard"))
from load import load

def inputs():
    p = W / "data/inputs.pkl"
    if p.exists(): return pd.read_pickle(p)
    d = load(); q = pd.read_pickle(R / "round19/review_wildcard/data/pred.pkl"); elig, r, disc = q["elig"], q["r"], q["disc"]
    h, l, c = np.log(d["high"]), np.log(d["low"]), np.log(d["close"]); eta = (h + l) / 2
    s2 = (4 * (c - eta) * (c - eta.shift(-1))).shift(1).rolling(250, min_periods=60).mean()
    spr = np.maximum(np.sqrt(s2.clip(lower=0)), .01 / d["close"]).clip(upper=.02)
    px = lambda f: pd.read_parquet(R / f)
    o = dict(elig=elig, r=r, disc=disc, cost=.0005 + spr / 2, mix=q["P"]["mix"], lin5=q["P"]["lin5"], usd=(d["close"] * d["volume"]).rolling(60, min_periods=30).median(),
             div=(d["div"].fillna(0) / d["close"].shift()).clip(0, .2), ro=(d["open"] / d["close"].shift() - 1),
             spy=px("round19/wildcard/data/us/SPY.parquet").adj.reindex(r.index), hyg=px("round19/wildcard/data/us/HYG.parquet").adj.reindex(r.index),
             bill=(px("round20/idx_regime/data/y/_IRX.parquet")["Close"].reindex(r.index).ffill() / 100 / 252).shift(1))
    pd.to_pickle(o, p); return o

def score(o, tilt=.01, warn="five", fc="mean3", lag=1, zmode="past", unit="models"):
    e, disc = o["elig"], o["disc"]; form = (disc.rolling(60, min_periods=40).mean() - disc - .2 * disc) / 2
    parts = dict(mix=o["mix"], lin5=o["lin5"], form=form); parts = {k: v.where(e).sub(v.where(e).mean(axis=1), axis=0) for k, v in parts.items()}
    sd = {k: v.std(axis=1) for k, v in parts.items()}
    if zmode == "past": sd = {k: (v ** 2).expanding(250).mean().shift(1) ** .5 for k, v in sd.items()}
    if fc == "form": s = parts["form"]
    else:
        u = (sd["mix"] + sd["lin5"]) / 2 if unit == "models" else sum(sd.values()) / 3; s = sum(v.div(sd[k], axis=0) for k, v in parts.items()).div(3).mul(u, axis=0)
    if tilt:
        m = o["r"].where(e.shift(1, fill_value=False)).mean(axis=1).fillna(0); ix = (1 + m).cumprod(); spy, hyg = o["spy"], o["hyg"]; ma = lambda x, n: x.rolling(n, min_periods=n).mean()
        w = pd.DataFrame({"spy200": (spy < ma(spy, 200)), "cef100": ix < ma(ix, 100), "cef50": ix < ma(ix, 50), "hyg50": (hyg < ma(hyg, 50)).where(ma(hyg, 50).notna()),
                          "vol": m.rolling(20).std() > m.rolling(20).std().rolling(500, min_periods=250).quantile(.8)}).astype(float)
        sets = dict(five=list(w), spy200=["spy200"], cef=["cef100", "cef50"]); sh = w[sets[warn]].mean(axis=1).shift(lag).fillna(0)
        ms = o["spy"].pct_change(fill_method=None); beta = o["r"].clip(-.2, .2).rolling(250, min_periods=120).cov(ms).div(ms.rolling(250, min_periods=120).var(), axis=0).clip(-1, 4)
        s = s.sub((beta.fillna(1) - 1).mul(sh, axis=0) * tilt)
    return s.where(e)

def slots(sig, r, cost, K=10, lam=2, reset="Q", delay=1, start="2003-01-01", charge=1.0, can=None):
    """Signal at close t-delay, trade at close t. Returns gross-of-size book returns after costs, average cost held, swap log."""
    S, Rr, C = sig.to_numpy(), np.nan_to_num(r.to_numpy()), cost.fillna(.01).to_numpy(); ix = sig.index; n0 = max(ix.searchsorted(pd.Timestamp(start)), delay)
    per = ix.to_period("Q") if reset == "Q" else None
    h = np.full(K, -1); v = np.full(K, 1 / K); out = np.zeros(len(ix)); hc = np.zeros(len(ix)); H = np.full((len(ix), K), -1); V = np.zeros((len(ix), K)); log = []
    for t in range(n0, len(ix)):
        v0 = v.sum(); live = h >= 0; v = v * np.where(live, 1 + Rr[t, h], 1.0); x = S[t - delay]; c = C[t - delay]
        ok = np.isfinite(x) & (can[t] if can is not None else True); order = [j for j in np.argsort(-np.where(ok, x, -9)) if ok[j] and j not in set(h)]
        for k in sorted(range(K), key=lambda k: x[h[k]] if h[k] >= 0 and np.isfinite(x[h[k]]) else -9):
            if not order: break
            j = order[0]; a = h[k]; gain = x[j] - x[a] if a >= 0 and np.isfinite(x[a]) else 9; ca = c[a] if a >= 0 else 0
            if gain > lam * (ca + c[j]): v[k] *= (1 - ca * charge) * (1 - c[j] * charge); h[k] = j; order.pop(0); log.append((t, k, a, j))
        if per is not None and t > n0 and per[t] != per[t - 1]:
            m = v.mean(); v = v - np.abs(v - m) * np.where(h >= 0, C[t - delay, h], 0) * charge; v = np.full(K, v.mean())
        out[t] = v.sum() / v0 - 1; hc[t] = (v * np.where(h >= 0, c[h], 0)).sum() / v.sum(); H[t] = h; V[t] = v / v.sum()
    s = slice(n0, None); return pd.Series(out, ix)[s], pd.Series(hc, ix)[s], H[s], V[s], log

def size(b, target=.20, delay=1, band=.1, cap=1.0):
    v = np.maximum(b.ewm(halflife=40, min_periods=20).std(), b.ewm(halflife=8, min_periods=20).std()) * 252 ** .5; want = (target / v).clip(upper=cap).fillna(cap * .5).to_numpy(); z = np.empty(len(b)); cur = want[0]
    for t in range(len(b)):
        w = want[max(t - delay, 0)]
        if abs(w / cur - 1) > band: cur = w
        z[t] = cur
    return pd.Series(z, b.index)                      # size set at close t, earns from t+1

def window(ix, a=(12, 15), z=(2, 15)): k = ix.month * 100 + ix.day; return (k >= a[0] * 100 + a[1]) | (k <= z[0] * 100 + z[1])

def money(b, hc, bill, z, lev=1.0, win=None, charge=1.0, addcost=.0025, spread=.015):
    """z = size held after close t; doubled inside the window. Trades at the close, cost on every change of exposure."""
    L = z * (np.where(win, lev, 1.0) if win is not None else 1.0); bill = bill.reindex(b.index).fillna(0); P = L.shift(1).fillna(0)
    base = z.diff().abs().fillna(0) * hc * charge; add = (L - z).diff().abs().fillna(0) * addcost * charge
    drift = (P * (1 + b) / (1 + P * b + (1 - P) * bill) - P).abs().where(P > 1, 0) * addcost * charge     # keeping 2x at 2x each night
    return P * b + (1 - P) * bill - (P - 1).clip(lower=0) * spread / 252 - base - add - drift, L

def stats(s, name=""):
    s = s.dropna(); e = (1 + s).cumprod(); y = len(s) / 252
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / y) - 1), 1), sharpe=round(s.mean() / s.std() * 252 ** .5, 2), dd=round(100 * (1 - e / e.cummax()).max(), 1))
years = lambda s: ((1 + s).groupby(s.index.year).prod() - 1).mul(100).round(0).astype(int).to_dict()

if __name__ == "__main__":
    ix = pd.bdate_range("2003-01-01", periods=4); f = lambda v: pd.DataFrame(v, ix, ["a", "b"], dtype=float)
    x = slots(f([[1, 0], [0, 1], [0, 1], [0, 1]]), f([[0, 0], [.5, .5], [.1, .2], [.1, .2]]), f([[.01] * 2] * 4), 1, 1)[0]; assert np.allclose(x, [-.01, 1.1 * .99 ** 2 - 1, .2]), x
    o = inputs()
    for z in ("day", "past"):
        b, hc, H, V, log = slots(score(o, zmode=z), o["r"], o["cost"]); print(z, "book", stats(b["2006":]), "swaps/yr", len(log) / 24, "held cost", hc.mean().round(5)); sz = size(b)
        s, L = money(b, hc, o["bill"], sz); print("  shield fixed", stats(s["2006":]), years(s["2006":])); w, L = money(b, hc, o["bill"], sz, 2, window(b.index)); print("  winter fixed", stats(w["2006":]), years(w["2006":]))
        pd.to_pickle(dict(b=b, hc=hc, s=s, w=w, sz=sz), W / f"data/fixed_{z}.pkl")
    for n, a in (("snapback", "s"), ("winter", "w")):
        lab = pd.read_csv(R / f"round20/us_arb/returns_{n}_shield.csv", index_col=0, parse_dates=True).ret; m = pd.read_pickle(W / "data/fixed_day.pkl")[a]; j = pd.concat([lab, m], axis=1).dropna(); print(n, "lab", stats(lab), "corr with lab", j.corr().iloc[0, 1].round(3))
