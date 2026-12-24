"""Second, fresh rebuild from the wording handed over at 12:40 on 2026-12-24. Uses only raw files in data/; imports nothing from the lab or rebuild.py."""
import itertools
from pathlib import Path
import numpy as np, pandas as pd
D = Path(__file__).parent / "data"
SEC = "XLK XLF XLE XLV XLI XLP XLU XLB XLY".split()

def raw():
    p = pd.read_parquet(D / "px.parquet"); p["Date"] = pd.to_datetime(p["Date"])
    piv = lambda c: p.pivot(index="Date", columns="Ticker", values=c).astype("float64")
    cb = {}
    for s in ("VIX", "COR1M", "COR3M"):
        t = pd.read_csv(D / f"{s}.csv"); cb[s] = pd.Series(t["CLOSE"].values, pd.to_datetime(t["DATE"], format="%m/%d/%Y"))
    return piv("Close"), piv("Adj Close"), cb

def settle_date(y, m):
    """VX contract y-m settles 30 days before the third Friday of the next month."""
    n = pd.Timestamp(y, m, 1) + pd.offsets.MonthBegin(1)
    return n + pd.Timedelta(days=(4 - n.weekday()) % 7 + 14 - 30)

def vx30(cal):
    """Daily return of VIX futures held at a constant 30 calendar days, weights fixed at the previous settlement."""
    px, ex = {}, {}
    for f in sorted((D / "vx").glob("*.csv")):
        rows = [l.split(",") for l in f.read_text().splitlines()[1:] if l.strip()]
        s = pd.Series([float(r[6] or 0) for r in rows], pd.to_datetime([r[0] for r in rows], format="mixed"))
        s = s[s > 0]; s = s[~s.index.duplicated(keep="last")].sort_index()
        s = s.where(s.index >= "2007-03-26", s / 10)
        px[f.stem] = s; ex[f.stem] = settle_date(*map(int, f.stem.split("-")))
    P = pd.DataFrame(px).sort_index(); P = P[P.index.isin(cal)]
    R = P.pct_change(fill_method=None).values; days = np.array([[(ex[c] - d).days for c in P] for d in P.index])
    out = np.full(len(P), np.nan)
    for i in range(1, len(P)):
        ok = np.isfinite(R[i]) & (days[i - 1] > 0); near = np.where(ok & (days[i - 1] <= 30))[0]; far = np.where(ok & (days[i - 1] > 30))[0]
        if not len(far): continue
        b = far[days[i - 1][far].argmin()]
        if len(near):
            a = near[days[i - 1][near].argmax()]; x = (days[i - 1][b] - 30) / (days[i - 1][b] - days[i - 1][a])
            out[i] = x * R[i][a] + (1 - x) * R[i][b]
        else: out[i] = R[i][b]
    return pd.Series(out, P.index), P

def rank(s, w):
    a = s.values; o = np.full(len(a), np.nan)
    for i in range(len(a)):
        z = a[max(0, i - w + 1): i + 1]; z = z[np.isfinite(z)]
        if np.isfinite(a[i]) and len(z) >= w // 2: o[i] = (z <= a[i]).mean()
    return o

def ranks(s):
    r = {w: rank(s, w) for w in (126, 252, 504)}; r["mix"] = (r[126] + r[252]) / 2
    return r

def signals(px, cb, cal):
    r = px[SEC].reindex(cal).pct_change(fill_method=None)
    c = lambda n: sum(r[a].rolling(n).corr(r[b]) for a, b in itertools.combinations(SEC, 2)) / 36
    m = {"s21": c(21), "s63": c(63), "cor3m": cb["COR3M"].reindex(cal), "cor1m": cb["COR1M"].reindex(cal)}
    M = {k: ranks(x) for k, x in m.items()}; M["mean4"] = {w: np.mean([M[k][w] for k in m], 0) for w in (126, 252, 504, "mix")}
    V = ranks(cb["VIX"].reindex(cal))
    since = {"cor3m": "2021-07-01", "cor1m": "2022-07-18", "mean4": "2022-07-18"}
    cols, meta = [], []
    for w, k in itertools.product((126, 252, 504, "mix"), M):
        v, q = V[w], M[k][w]
        for a, va, b, cb_ in itertools.product((.3, .4, .5, .6, .7), (0, 1), (.2, .3, .4, .5, .6, .7), (0, 1)):
            with np.errstate(invalid="ignore"):
                on = ((v > a) if va else (v <= a)) & ((q > b) if cb_ else (q <= b)) & np.isfinite(v) & np.isfinite(q)
            for side in (-1, 1): cols.append((on * side).astype("int8")); meta.append((w, k, a, va, b, cb_, side))
    al = np.array([pd.Timestamp(since.get(x[1], "1990-01-01")).to_datetime64() for x in meta])
    return np.array(cols).T, meta, al

def choose(S, al, fut, cal, top=.02, day=1, first="2009-02-01", start="2006-09-01", hold=12, sw=.001, daily=.0001):
    f = np.nan_to_num(fut.reindex(cal).values)[:, None].astype("float32"); H = np.zeros_like(S); H[2:] = S[:-2]
    N = .3 * H * f - .3 * daily * np.abs(H); N[1:] -= .3 * sw * np.abs(np.diff(H, axis=0)); N = N.astype("float32")
    i0 = cal.searchsorted(pd.Timestamp(start)); dates = [d + pd.Timedelta(days=day - 1) for d in pd.date_range(first, cal[-1], freq="MS")]
    a = b = n = 0.; at = i0; C = []
    for d in dates:
        j = cal.searchsorted(d); z = N[at:j].astype("float64"); a = a + z.sum(0); b = b + (z * z).sum(0); n = n + (H[at:j] != 0).sum(0); at = j; T = j - i0
        mu = a / T; sd = np.sqrt(np.maximum(b / T - mu * mu, 1e-18)); ok = (al <= d.to_datetime64()) & (n > 60)
        sh = np.where(ok, mu / sd, -99); k = max(1, round(top * (al <= d.to_datetime64()).sum()))
        C.append((j, np.argsort(-sh, kind="stable")[:k]))
    W = np.zeros(len(cal))
    for q, (j, _) in enumerate(C):
        e = C[q + 1][0] if q + 1 < len(C) else len(cal)
        W[j:e] = np.mean([np.maximum(-S[j:e][:, k].mean(1), 0) for _, k in C[max(0, q - hold + 1): q + 1]], 0)
    return pd.Series(W, cal), C

def account(W, fut, close, cal, size=.5, lag=2, cost=.0005, start="2010-01-01", rnd=True, drift=True):
    """SVXY from its second session (4 Oct 2011 launch), -1x 30-day futures before; T-bills on the rest, financing at the same rate."""
    w = (W.round(1) if rnd else W).shift(lag).fillna(0).values * size
    sv = close["SVXY"].reindex(cal).pct_change(fill_method=None); has = sv.notna().values
    lev = np.where(cal > pd.Timestamp("2018-02-27"), .5, 1.); r = np.where(has, sv, -fut.reindex(cal)); r = np.nan_to_num(r)
    bill = np.nan_to_num((close["^IRX"].reindex(cal).ffill().shift(1) / 100 / 365).values) * np.r_[1, np.diff(cal.values).astype("timedelta64[D]").astype(int)]
    out = np.zeros(len(cal)); h = 0.; pos = 0.
    for i in range(len(cal)):
        tgt = w[i] / lev[i]
        new = tgt if (drift or i == 0 or abs(tgt - w[i - 1] / lev[i - 1]) > 1e-9) else h
        c = cost * abs(new - h); cash = (1 - new) if has[i] else 1.  # futures stand-in: all cash stays in bills
        out[i] = new * r[i] + cash * bill[i] - c; h = new * (1 + r[i]) / (1 + out[i])
    return pd.Series(out, cal)[start:], pd.Series(bill, cal)[start:]

def st(x, b=None):
    e = (1 + x).cumprod(); y = (x.index[-1] - x.index[0]).days / 365.25; z = x - (b.reindex(x.index) if b is not None else 0)
    return f"cagr {100*(e.iloc[-1]**(1/y)-1):.2f} sharpe {z.mean()/z.std()*252**.5:.2f} dd {-100*(e/e.cummax().clip(lower=1)-1).min():.1f}"
def yr(x): return ", ".join(f"{y} {100*((1+g).prod()-1):.1f}" for y, g in x.groupby(x.index.year))

if __name__ == "__main__":
    close, adj, cb = raw(); cal = close["SPY"].dropna().index; cal = cal[cal >= "2003-06-01"]
    fut, P = vx30(cal); S, meta, al = signals(adj, cb, cal); print(S.shape, "last", cal[-1].date())
    W, C = choose(S, al, fut, cal); x, b = account(W, fut, close, cal)
    pd.to_pickle(dict(W=W, C=C, x=x, b=b, fut=fut, cal=cal, meta=meta, al=al, close=close), D / "v2.pkl"); np.save(D / "S_v2.npy", S)
    print("MAIN", st(x, b)); print(yr(x)); print("since 2019", st(x["2019":], b), "| no 2023", st(x[x.index.year != 2023].reset_index(drop=True).set_axis(x.index[:(x.index.year != 2023).sum()]), None))
    for n, k in dict(cost2x=dict(cost=.001), late1=dict(lag=3), size025=dict(size=.25), nodrift=dict(drift=False), noround=dict(rnd=False)).items(): print(n, st(account(W, fut, close, cal, **k)[0], b))
    lab = pd.read_csv(D.parent.parent / "index_options/returns_calm_not_asleep.csv", index_col=0, parse_dates=True)
    print("lab cols", list(lab), len(lab), lab.index[0].date(), lab.index[-1].date()); l = lab["ret"]; print("LAB", st(l, b)); print(yr(l))
    j = pd.concat([x, l], axis=1).dropna(); print("corr", round(j.corr().iloc[0, 1], 4), "n", len(j))
    print("bills", st(b), "maxW", W["2010":].max(), "fut nan", int(fut["2006-09":].isna().sum()))
