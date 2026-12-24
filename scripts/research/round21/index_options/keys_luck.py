"""Recomputes two report numbers whose code was lost when check.py was overwritten: what the correlation key adds over VIX alone, and the luck check that redoes the
whole choice (twelve refit months, publication dates) on VIX-futures returns slid in time.  python keys_luck.py [runs]"""
import sys; RUNS = int(sys.argv[1]) if len(sys.argv) > 1 else 200; sys.argv = sys.argv[:1] + ["import"]
import pathlib
exec((pathlib.Path(__file__).parent / "check.py").read_text().split("if len(sys.argv) == 1:")[0])
G = sum(roll(m) for m in range(1, 13)) / 12; G10 = (G * 10).round() / 10; r = K.etf(G10, .5); line("book, both keys", r)
v = P.vx.fillna(0).loc[ix[0]:].to_numpy("float32"); HH = np.zeros_like(WW); HH[:, 2:] = WW[:, :-2] * Z          # position that earns on day t
COST = HH * v - XX; COST[:, :2] = 0; del XX, cols   # memory
D = sorted((pd.Timestamp(y, m, 1), m) for y in range(2009, 2027) for m in range(1, 13)); D = [d for d in D if d[0] <= ix[-1]]; cut = np.array([ix.searchsorted(d) for d, _ in D])
OK = np.array([np.isin(META, [k for k, q in PUB.items() if pd.Timestamp(q) <= d]) for d, _ in D])
def seg(X): return np.cumsum(np.add.reduceat(X, np.r_[0, cut], axis=1, dtype="float64")[:, :-1], 1)               # sum of everything before each refit
def book(vx, W=WW, H=HH, C_=COST, ok=OK, share=.02, keep=None):
    a = [], [], []
    for i in range(0, len(W), 800):
        x = H[i:i + 800] * vx - C_[i:i + 800]; a[0].append(seg(x)); a[1].append(seg(x * x)); a[2].append(seg((x != 0).astype("float32")))
    s1, s2, nz = map(np.concatenate, a); m = s1 / cut; sd = np.sqrt(np.maximum(s2 / cut - m * m, 0)); q = np.where(nz > 60, m / np.maximum(sd, 1e-9), -9); q[~ok.T] = -99
    w = np.zeros(len(ix))
    for j, (d, _) in enumerate(D):
        k = keep or int(ok[j].sum() * share); b = min(ix.searchsorted(d + pd.DateOffset(years=1)), len(ix)); w[cut[j]:b] += W[np.argpartition(-q[:, j], k)[:k], cut[j]:b].mean(0) / 12
    return (-pd.Series(w, ix).loc["2010":]).clip(lower=0)
def fut(g, vx): h = g * Z; y = pd.Series(vx, ix); return -(h.shift(2).fillna(0) * y.reindex(h.index)) - (h.shift(1).diff().abs().fillna(0) * .001 + h.shift(1).fillna(0) * .0001)
B = book(v); gap = float((B - G)["2010":].abs().max()); print("fast version against roll(): largest weight gap", round(gap, 6), "days apart by more than .01:", int(((B - G).abs() > .01).sum())); assert (B - G).abs().mean() < .005
# VIX key alone: same windows, sides, limits and directions, no correlation key
Wv, Hv, Cv = [], [], []
for w in WIN:
    a = RV[w].reindex(ix).to_numpy()
    for vs in (-1, 1):
        for t in (.3, .4, .5, .6, .7):
            for d in (-1, 1):
                g = (a * vs > t * vs).astype("float32"); h1 = np.r_[0, g[:-1]] * Z; h = np.r_[0, h1[:-1]]; Wv.append(g * d); Hv.append(d * h); Cv.append(np.abs(np.diff(h1, prepend=0)) * .001 + h1 * .0001)
Wv, Hv, Cv = (np.array(x, "float32") for x in (Wv, Hv, Cv)); e = r - rf
for k in (2, 8, 16):
    o = K.etf((book(v, Wv, Hv, Cv, np.ones((len(D), len(Wv)), bool), keep=k) * 10).round() / 10, .5); x = o - rf; eq = rf + x * r.std() / o.std(); line(f"VIX key alone, best {k} of {len(Wv)}, same volatility", eq); print("   book over it: % a year, t", alpha(e, (eq - rf).to_numpy()))
real = fut(B, v); a0, b0 = sr(real), sr(real["2019":]); print("futures book Sharpe since 2010 and 2019", round(a0, 2), round(b0, 2)); g = np.random.default_rng(21); z = []
for _ in range(RUNS): vv = np.roll(v, g.integers(250, len(v) - 250)); y = fut(book(vv), vv); z.append((sr(y), sr(y["2019":])))
z = np.array(z); print(f"choice redone on slid returns, {RUNS} runs: median", np.nanmedian(z, 0).round(2), "95th", np.nanquantile(z, .95, axis=0).round(2), "as good:", round((z[:, 0] >= a0).mean(), 3), round((z[:, 1] >= b0).mean(), 3))
