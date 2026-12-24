"""The account as the lab ran it (the day's three best, a held name skipped, 5% each, 8 forms x 4 smoothings x hold 20/40 x gate), in my simulator. Usage: d1.py scores [cx] [lag] [fill] ; scores: lab, blind, 1, 2, 3 (my refits on the 24 facts)"""
import sys, itertools; from sim import *; import b3; F = pd.DataFrame; nz = np.nan_to_num
pr = lambda x: F(x).rank(axis=1, pct=True).to_numpy("float32")
FORMS = {"six 5%": (range(6), .95), "six 2.5%": (range(6), .975), "six 10%": (range(6), .9), "six mean": (range(6), None), "n+v 2.5%": ((0, 1), .975), "learned 5%": ((2, 3, 4, 5), .95), "n+v+ret 5%": ((0, 1, 2), .95), "calm strength": (None, None)}
def scores(tag):
    z = np.load(D / "labscores.npz"); S, liq = z["S"], z["liq"]
    if tag != "lab":
        S = np.array(S)
        if tag == "blind": b = np.load(D / "scores.npz")["S"]; S[2:] = np.stack([pr(np.where(liq, b[k], np.nan)) for k in (3, 4, 2, 5)])
        else:
            d = pd.read_parquet(D / "rows24.parquet", columns=["i", "j"]); L = sum(pr_dense(d, np.load(D / f"p24_{t}.npy"), liq) for t in tag); S[2:] = np.stack([pr(x) for x in L])
    return S, liq
def pr_dense(d, P, liq):
    o = np.full((4, *liq.shape), np.nan, "float32")
    for k in range(4): o[k][d.i, d.j] = P[:, k]; o[k] = pr(np.where(liq, o[k], np.nan))
    return o
def form(S, liq, ks, cut, calm=None):
    ok = liq & np.isfinite(S[2])
    if ks is None: return np.where(liq, calm, np.nan)
    s = [nz(S[k]) for k in ks]; return np.where(ok, (sum((x >= cut).astype("float32") for x in s) if cut else 0) + sum(s) / len(s), np.nan)
def smooth(s, w, liq): return s if w == 1 else np.where(np.isfinite(s) & liq, F(nz(s)).rolling(w, min_periods=1).mean().to_numpy("float32"), np.nan)
def calm(liq):
    C = np.load(D / "base.npz")["C"]; cf = F(C).ffill(limit=20); return pr(np.where(liq, ((cf / cf.shift(252) - 1) / (cf / cf.shift(1) - 1).rolling(250, min_periods=200).std()).to_numpy(), np.nan))
def grid(A, S, liq, forms=FORMS, sm=(1, 5, 10, 20), hold=(20, 40), gates=(0., .4), **k):
    c = calm(liq); R = {}; A.pool = liq & A.tr
    for f, (ks, cut) in forms.items():
        s = form(S, liq, ks, cut, c)
        for w in sm:
            od = A.order(smooth(s, w, liq), 3)
            for h, g in itertools.product(hold, gates): R[f"{f}|{w}|{h}|{g}"] = fast(A, od, h, g, a=A.days.searchsorted(pd.Timestamp("2013-01-01")), **k)[0]
    return F(R, index=A.days).astype("float32")
def chain(R, choose=None, top=15, cost=.016, daily=False, how="sharpe"):
    x = R.to_numpy("float64"); c = x if choose is None else choose.to_numpy("float64"); yr = np.asarray(R.index.year); out = np.zeros(len(R)); old = None; picks = {}
    for Y in range(2016, 2027):
        q = (yr >= 2013) & (yr < Y); k = np.argsort(-(c[q].mean(0) / (c[q].std(0) + 1e-9)), kind="stable")[:top]; m = np.flatnonzero(yr == Y)
        if daily: r = x[m][:, k].mean(1)
        else: w = np.cumprod(1 + x[m][:, k], 0).mean(1); r = w / np.r_[1, w[:-1]] - 1
        r[0] -= cost * (.5 if old is None else len(set(k) - set(old)) / top); old = k; out[m] = r; picks[Y] = [R.columns[i] for i in k]
    return out, picks
def show(n, r, days): s = stat(r, days); e = s["yr"]; q = np.asarray(days >= pd.Timestamp("2016-01-01")) & (np.asarray(days.year) != max(e, key=e.get)); x = r[q]; print(f"{n:30} cagr {s['cagr']} sharpe {s['sh']} dd {s['dd']} exbest {100 * (np.prod(1 + x) ** (243 / len(x)) - 1):.1f} years", *e.values(), flush=True)
if __name__ == "__main__":
    A = Acc(); O0 = A.O; S, liq = scores("lab"); od = A.order(form(S, liq & A.tr, range(6), .95), 3); A.pool = liq & A.tr
    x, y = A.run(od, 20, .4)[0], fast(A, od, 20, .4)[0]; c_ = np.corrcoef(x, y)[0, 1]; print("C against Python: correlation", c_.round(6), "largest daily gap", np.abs(x - y).max().round(5), "end value", np.prod(1 + x).round(3), np.prod(1 + y).round(3), flush=True); assert c_ > .999  # one lot of rounding (float32 against float64) can be 1% of a Rp 100m account
    for tag in sys.argv[1:]:
        S, liq = scores(tag); base = grid(A, S, liq); base.to_parquet(D / f"d1_{tag}.parquet"); out, p = chain(base); show(f"{tag}", out, A.days); F(dict(date=A.days, ret=out))[A.yr >= 2016].to_csv(D / f"chain_{tag}.csv", index=False)
        show("  daily mean, as the lab", chain(base, daily=True)[0], A.days)
        q = F({c: stat(base[c].to_numpy("float64"), A.days, "2016-01-01") for c in base}).T; print("   median of 128: cagr", q.cagr.median(), "sharpe", q.sh.median(), "dd", q.dd.median(), "| gated", q[q.index.str.endswith("0.4")].sh.median(), "ungated", q[q.index.str.endswith("|0.0")].sh.median(), "| hold 20 ungated cagr", q[q.index.str.endswith("|20|0.0")].cagr.median())
        for n, k in (("2x costs", dict(cx=2.)), ("a day late", dict(lag=1)), ("Rp 1 bn", dict(cap=1e9))): R = grid(A, S, liq, **k); show("  " + n, chain(R, base, cost=.016 * k.get("cx", 1))[0], A.days)
        A.O = np.load(b3.V / "panel.npz")["vw"].astype("float32"); del A._c; show("  filled at the day's average", chain(grid(A, S, liq), base)[0], A.days); A.O = O0; del A._c
