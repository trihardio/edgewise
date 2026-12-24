"""Shared panel and fast book tester for the crypto_new lab.

Row t trades at 00:00 UTC of day t (its open) on facts known by then. ret[t] is open t to open t+1, fp[t] the funding a long pays in day t.
`base.py build` makes data/panel.npz from round 21's calm_coins loader (Binance USDT perps, dead coins in, to 22 December 2026)."""
import csv, sys
from pathlib import Path
sys.dont_write_bytecode = True
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; RS = HERE.parents[1]; ROOT = HERE.parents[3]; D = HERE / "data"; D.mkdir(exist_ok=True)

def build():
    sys.path.insert(0, str(RS / "round21/calm_coins"))
    import lib as L
    P = L.perps()
    np.savez(D / "panel.npz", idx=P.idx.values.astype("datetime64[D]").astype(str), cols=np.array(P.cols), o=P.o, h=P.h, c=P.c, qv=P.qv, fp=P.fp, ret=P.ret, med=P.med, age=P.age, side=P.side, meme=P.meme, major=P.major)
    print(P.o.shape, P.idx[0], P.idx[-1])

class Pan:
    def __init__(s, start="2020-01-01"):
        z = np.load(D / "panel.npz"); s.idx = pd.DatetimeIndex(z["idx"]); a = s.idx.searchsorted(pd.Timestamp(start)); s.idx = s.idx[a:]
        s.cols = list(z["cols"]); s.coin = [strip(c) for c in s.cols]
        for k in ("o", "h", "c", "qv", "fp", "ret", "med", "age"): setattr(s, k, z[k][a:])
        s.side, s.meme, s.major = z["side"], z["meme"], z["major"]
        s.med1 = np.vstack([np.full((1, len(s.cols)), np.nan), s.med[:-1]]); s.age1 = np.vstack([np.zeros((1, len(s.cols))), s.age[:-1]])
        s.net = np.nan_to_num(s.ret) - s.fp; s.net[np.isnan(s.ret)] = 0
    def uni(s, top=100, min_qv=2e6, age=60, memes=True):
        m = np.where((s.med1 >= min_qv) & (s.age1 >= age) & ~np.isnan(s.o), s.med1, np.nan)
        if not memes: m[:, s.meme] = np.nan
        return pd.DataFrame(m).rank(axis=1, ascending=False).to_numpy() <= top
    def frame(s, x): return pd.DataFrame(x, s.idx, s.cols)
    def fact(s, df):
        """df: rows = the day a value describes (start label), columns = coin names. Returns rows usable at the next day's open."""
        x = df.reindex(columns=s.coin); x.columns = s.cols; x.index = pd.DatetimeIndex(x.index) + pd.Timedelta(days=1)
        return x[~x.index.duplicated(keep="last")].reindex(s.idx).to_numpy(np.float64)

def strip(c):
    b = c.removesuffix("USDT")
    for p in ("1000000", "1000"):
        if b.startswith(p): return b[len(p):]
    return b[2:] if b.startswith("1M") and len(b) > 5 else b

def sleeves(F, U, H=7, how="fifth", minn=10):
    """Neutral weights from F (high = long): each day a new book, the mean of the last H daily books (all start days averaged)."""
    X = pd.DataFrame(np.where(U, F, np.nan)); n = X.notna().sum(axis=1).to_numpy()[:, None]
    r = (X.rank(axis=1).to_numpy() - .5) / np.maximum(n, 1)
    if how == "rank": w = r - .5
    else:
        q = {"fifth": .2, "tenth": .1, "third": 1 / 3}[how]; w = np.where(r > 1 - q, 1., np.where(r < q, -1., 0.)); w[np.isnan(r)] = np.nan
    w = np.nan_to_num(w); w[(n < minn).ravel()] = 0
    for sg in (1, -1):
        m = np.where(w * sg > 0, w, 0); t = np.abs(m).sum(1, keepdims=True); w = np.where(m != 0, m / np.where(t == 0, 1, t) * .5, w)
    return pd.DataFrame(w).rolling(H, min_periods=1).mean().to_numpy()

def book(P, W, k=1.0):
    """Net daily return of weights W (gross 1), turnover charged against yesterday's drifted weights."""
    g = (W * P.net).sum(1); prev = np.vstack([np.zeros((1, W.shape[1])), (W * (1 + np.nan_to_num(P.ret)))[:-1]]); tn = np.abs(W - prev)
    return g - (tn * P.side * k).sum(1), g, tn.sum(1)

def st(r):
    r = np.asarray(r, float); s = r.std()
    if s == 0 or len(r) < 30: return dict(cagr=0, sh=0, dd=0)
    e = np.cumprod(1 + r); return dict(cagr=(e[-1] ** (365 / len(r)) - 1) * 100, sh=r.mean() / s * 365 ** .5, dd=(1 - e / np.maximum.accumulate(e)).max() * 100)

def line(P, W, name, a=None, k=1.0):
    n, g, tn = book(P, W, k); live = np.abs(W).sum(1) > 0
    s0 = np.argmax(live); m = np.arange(len(n)) >= s0
    if a: m &= P.idx >= a
    y = pd.Series(n[m], P.idx[m]); S, G = st(n[m]), st(g[m])
    yr = " ".join(f"{str(q)[2:]}:{st(v)['sh']:.1f}" for q, v in y.groupby(y.index.year))
    print(f"{name:38s} net {S['cagr']:6.1f}% Sh {S['sh']:5.2f} dd {S['dd']:4.0f} | gross Sh {G['sh']:5.2f} to/d {tn[m].mean():.2f} | {yr}")
    return y

def log(rows):
    f = HERE / "trials.csv"; new = not f.exists()
    with open(f, "a", newline="") as h:
        w = csv.writer(h)
        if new: w.writerow(["idea", "version", "cagr_pct", "sharpe", "max_dd_pct", "gross_sharpe", "note"])
        w.writerows(rows)

def sweep(P, idea, facts, unis, Hs=(1, 3, 7, 14, 28), hows=("fifth", "rank"), a=None, show=True):
    """Every fact x universe x hold x weighting; logs all; returns dict name -> net returns."""
    out, rows = {}, []
    for fn, F in facts.items():
        for un, U in unis.items():
            for how in hows:
                for H in Hs:
                    W = sleeves(F, U, H, how); n, g, _ = book(P, W); live = np.abs(W).sum(1) > 0; m = np.arange(len(n)) >= np.argmax(live)
                    if a: m &= P.idx >= a
                    S, G = st(n[m]), st(g[m]); key = f"{fn}|{un}|{how}|{H}"; out[key] = pd.Series(n[m], P.idx[m]); rows.append([idea, key, round(S["cagr"], 1), round(S["sh"], 2), round(S["dd"], 1), round(G["sh"], 2), ""])
    log(rows)
    if show:
        t = pd.DataFrame(rows, columns="idea v cagr sh dd gsh n".split())
        t[["fact", "uni", "how", "H"]] = t.v.str.split("|", expand=True)
        print(t.assign(H=t.H.astype(int)).pivot_table(index="fact", columns="H", values=["gsh", "sh"], aggfunc="mean").round(2).to_string())
    return out

if __name__ == "__main__" and sys.argv[1:] == ["build"]:
    build()
