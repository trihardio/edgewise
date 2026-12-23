"""The attention clock in other languages: views of market and crisis articles in a country's own Wikipedia against that country's stock fund in New York.
Rule fixed on English/SPY: season-adjusted (minus last year's value), 3/28 and 7/56 days averaged, in below the middle of the last two years. One pooled answer, no choice per country."""
from lib2 import *
o = pd.read_parquet(ME / "data/etf_o.parquet"); d = o.index[o.index >= "2015-05-04"]; o = o.reindex(d); r = (o.shift(-1) / o - 1); r = r.where(r.abs() < .4).fillna(0); cash = r["BIL"].clip(0, .001)
M = dict(de="EWG", fr="EWQ", ja="EWJ", es="EWP", it="EWI", pt="EWZ", ko="EWY", sv="EWD", nl="EWN", pl="EPOL", tr="TUR", id="EIDO", he="EIS", el="GREK", da="EDEN", no="NORW", fi="EFNL", th="THD", vi="VNM")
a = pd.read_parquet(ME / "data/wiki_lang.parquet"); cal = pd.date_range("2015-05-02", d[-1]); pos = np.searchsorted(cal, d); X, W, B = {}, {}, {}
for l, s in M.items():
    if s not in o: continue
    V = a[a.lang == l].pivot_table(index="d", columns="en", values="h", aggfunc="sum").reindex(cal).fillna(0); V = V[[c for c in V if V[c].median() >= 5]]; y = 0
    for f, n in ((3, 28), (7, 56)):
        z = np.log((V.rolling(f).mean() + 1) / (V.rolling(n).mean() + 1)); z = (z - z.shift(364)).mean(axis=1); y = y + z / z.rolling(364, min_periods=180).std()
    q = pd.Series(y.shift(1).to_numpy()[pos], d).rolling(504, min_periods=252).rank(pct=True); x = (r[s] - cash).where(q.notna()); X[l], W[l], B[l] = x, (q < .5).astype(float).where(q.notna()), q
    e = x.dropna(); w = W[l][e.index]; b = " ".join(f"{252e2 * e[(q[e.index] >= lo) & (q[e.index] < hi)].mean():+5.0f}" for lo, hi in ((0, .2), (.2, .5), (.5, .8), (.8, 1.01))); v = w * e - 5e-4 * w.diff().abs().fillna(0); log("lang_clock", f"{s} {l}", v, 252)
    print(f"{l} {s:5} {V.shape[1]:2} articles buckets low..high {b} | in below median sr{st(v, 252)['sr']:5.2f} hold {st(e, 252)['sr']:5.2f}", flush=True)
X, Q = pd.DataFrame(X), pd.DataFrame(B); print("pooled buckets %/yr:", " ".join(f"{252e2 * X.where((Q >= lo) & (Q < hi)).mean(axis=1).mean():+5.1f}" for lo, hi in ((0, .2), (.2, .5), (.5, .8), (.8, 1.01))))
R = X.where(Q < .5).sub(X.mean(axis=1), axis=0).mean(axis=1).dropna(); show("low-attention countries minus all", R, 252, "lang_clock"); T = Q.rank(axis=1, pct=True); L = (X.where(T < .3).mean(axis=1) - X.where(T > .7).mean(axis=1)).dropna(); show("least minus most (gross)", L, 252, "lang_clock")
