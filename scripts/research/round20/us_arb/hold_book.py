"""Foreign share classes and holding companies against what they hold (hold_dl.py): long the cheap leg, short the dear one, or long only (always own the cheap leg, against owning both).
Signal close t, trade close t+1. A leg pays 0.05% + half its own estimated spread + its country's tax; shorts pay 1.5% a year."""
from hold_dl import *; from cef import *; import urllib.parse, itertools
Y = D / "yh"; fr = {}
for s in sorted({x for p in PAIRS for x in p[:2]}):
    f = Y / (urllib.parse.quote(s, safe="") + ".parquet")
    if f.exists(): d = pd.read_parquet(f); fr[s] = d[(d.close > 0) & (d.index >= "2003-06-01")]
def leg(s):
    d = fr[s]; h, l, c = np.log(d.high.where(d.high > 0)), np.log(d.low.where(d.low > 0)), np.log(d.close); e = (h + l) / 2; s2 = (4 * (c - e) * (c - e.shift(-1))).clip(-.01, .01).shift(1).rolling(250, min_periods=60).mean()
    dv = d["div"].where(d["div"] < .3 * d.close, 0); return pd.DataFrame(dict(r=(d.close + dv) / d.close.shift() - 1, sp=np.maximum(np.sqrt(s2.clip(lower=0)), .0004).clip(upper=.05), v=(d.close * d.volume).rolling(60, min_periods=30).median(), z=(d.volume > 0).rolling(60, min_periods=30).mean()))
LG = {s: leg(s) for s in fr}; P = []; 
for a, b, tx, *_ in PAIRS:
    if a in LG and b in LG:
        ix_ = LG[a].index.intersection(LG[b].index)
        if len(ix_) > 750: P.append((a, b, tx, ix_))
ix = pd.DatetimeIndex(sorted(set().union(*[p[3] for p in P]))); T = len(ix); nm = [f"{a}/{b}" for a, b, *_ in P]; SEK = {"KS": 1300, "SA": 5, "HK": 7.8, "ST": 10, "CO": 7, "OL": 10, "JO": 18, "L": 80}
def col(f): return np.stack([pd.Series(f(*p), p[3]).reindex(ix).to_numpy() for p in P], 1)
g = lambda s, k, x: LG[s][k].reindex(x).to_numpy()
ra, rb = col(lambda a, b, t, x: g(a, "r", x)), col(lambda a, b, t, x: g(b, "r", x)); bad = np.abs(ra - rb) > .25; ra[bad] = rb[bad] = 0; ra, rb = np.nan_to_num(ra), np.nan_to_num(rb)
ca = col(lambda a, b, t, x: .0005 + g(a, "sp", x) / 2 + sum(t) / 2e4); cb = col(lambda a, b, t, x: .0005 + g(b, "sp", x) / 2 + (0 if b.endswith(".AS") else sum(t) / 2e4)); fx = lambda s: SEK.get(s.split(".")[-1], 1)
lq = col(lambda a, b, t, x: np.minimum(g(a, "v", x) / fx(a), g(b, "v", x) / fx(b)) * (np.minimum(g(a, "z", x), g(b, "z", x)) > .95))
rel = ra - rb; q = pd.DataFrame(np.cumsum(np.log1p(ra) - np.log1p(rb), 0), ix, nm).where(np.isfinite(lq)); DEV = {n: (q - q.rolling(n, min_periods=n // 2).mean()).to_numpy() for n in (20, 60, 120)}
def slope(n, h=10):
    """expected 10-day comeback per unit of gap, all pairs together, refitted each January from earlier years"""
    d, f = DEV[n], (q.shift(-h - 1) - q.shift(-1)).to_numpy(); out = np.zeros(T); yr = ix.year.to_numpy()
    for y in np.unique(yr):
        a = np.flatnonzero(yr == y)[0] - h - 2
        if a < 400: continue
        x, z = d[:a:3].ravel(), f[:a:3].ravel(); m = np.isfinite(x) & np.isfinite(z); x, z = np.clip(x[m], -.15, .15), np.clip(z[m], -.15, .15); out[yr == y] = max(0, -(x * z).sum() / (x * x).sum())
    return out
SL = {n: slope(n) for n in DEV}
def ls(n, K, lam, mv, out_=.25, mult=1., delay=1, sub=None, tr=None):
    d_, c = np.where(lq > mv, DEV[n], np.nan), ca + cb; b = SL[n]; hold = {}; out = np.zeros(T)
    if sub is not None: d_ = np.where(sub, d_, np.nan)
    for t in range(500, T):
        x = sum(s * rel[t, j] / K for j, (s, _, _) in hold.items()) - len(hold) / K * .015 / 252; d = d_[t - delay]; cc = c[t - delay]
        for j in list(hold):
            s, d0, e = hold[j]
            if (np.isfinite(d[j]) and -s * d[j] < out_ * d0) or t - e > 60: x -= (cc[j] if np.isfinite(cc[j]) else .01) / K * mult; del hold[j]; tr is not None and tr.append((j, e, t))
        w = [(b[t] * abs(d[j]) - lam * 2 * cc[j] * mult, j) for j in np.flatnonzero(np.isfinite(d) & np.isfinite(cc)) if j not in hold]
        for v, j in sorted(w, reverse=True):
            if len(hold) >= K or v <= 0: break
            hold[j] = (-np.sign(d[j]), abs(d[j]), t); x -= cc[j] / K * mult
        out[t] = x
    return pd.Series(out, ix)["2006":]
def lo(n, lam, mv, mult=1., delay=1):
    """equal weight over the liquid pairs, always the cheap leg; switch when the gap pays lam x the switch. Returns book, both legs held half and half"""
    d_, b, c = np.where(lq > mv, DEV[n], np.nan), SL[n], ca + cb; side = np.zeros(len(P)); a_, h_ = np.zeros(T), np.zeros(T)
    for t in range(500, T):
        m = np.isfinite(d_[t - 1]); k = max(m.sum(), 1); r = np.where(side > 0, ra[t], np.where(side < 0, rb[t], (ra[t] + rb[t]) / 2)); a_[t] = r[m].sum() / k; h_[t] = ((ra[t] + rb[t]) / 2)[m].sum() / k
        d = d_[t - delay]; want = np.where(np.isfinite(d) & (b[t] * np.abs(d) > lam * c[t - delay] * mult), -np.sign(d), side); ch = (want != side) & m; a_[t] -= np.nansum(c[t - delay][ch] * np.where(side[ch] == 0, .5, 1)) / k * mult; side = want
    return pd.Series(a_, ix)["2006":], pd.Series(h_, ix)["2006":]
if __name__ == "__main__":
    print("pairs", len(P), "liquid by year", dict(zip(*[a.tolist() for a in (np.unique(ix.year), pd.DataFrame(lq > 5e5).groupby(ix.year).mean().sum(axis=1).round().astype(int).to_numpy())]))); print("slopes 60d", {int(y): round(float(SL[60][ix.year == y][0]), 2) for y in (2006, 2012, 2018, 2026)}); f = (q.shift(-11) - q.shift(-1)).to_numpy()
    print(" ".join(f"{nm[j]}:c{pd.Series(DEV[60][:, j]).corr(pd.Series(f[:, j])):+.2f},dev{100*np.nanstd(DEV[60][:, j]):.1f},rt{200*np.nanmedian(ca[:, j]+cb[:, j]):.1f},bad{int(bad[:, j].sum())}" for j in range(len(P)))[:3000]); A = {}
    for n, K, lam, mv in itertools.product((20, 60, 120), (5, 10), (.5, 1, 1.5), (5e5, 5e6)): A[(n, K, lam, mv)] = ls(n, K, lam, mv)
    A = pd.DataFrame(A); s = pd.DataFrame({k: st(A[k]) for k in A}).T; print(len(s), "long-short versions; average", s.mean().round(2).to_dict()); print(s.sort_values("sr").iloc[[0, -3, -2, -1]].to_string())
    c = pd.concat([A[(A[A.index.year < y].mean() / A[A.index.year < y].std()).idxmax()][A.index.year == y] for y in range(2009, 2027)]); show("YEARLY CHOICE", c, "2009"); print(yrs(c)); c.rename("ret").rename_axis("date").to_csv(D / "hold_chain.csv")
    k = s.sr.idxmax(); show("2x costs, best", ls(*k, mult=2)); show("a day late, best", ls(*k, delay=2)); B = {}
    for n, lam, mv in itertools.product((20, 60), (.5, 1, 2), (5e5, 5e6)):
        a, h = lo(n, lam, mv); B[(n, lam, mv)] = a - h; print(f"long only n{n} lam{lam} {mv/1e6}m: {st(a)} | half and half {st(h)} | difference {st(a-h)}")
    B = pd.DataFrame(B); c = pd.concat([B[(B[B.index.year < y].mean() / B[B.index.year < y].std()).idxmax()][B.index.year == y] for y in range(2009, 2027)]); show("long-only gain, YEARLY CHOICE", c, "2009"); print(yrs(c))
