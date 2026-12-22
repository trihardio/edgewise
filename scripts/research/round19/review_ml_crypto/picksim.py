"""48 picker versions, yearly best 10, December, stresses. Run with EXT=1."""
from sim import *
S = np.load("data/scores.npz"); y0 = days.get_loc(pd.Timestamp("2022-01-01", tz="UTC")); i0 = days.get_loc(pd.Timestamp("2021-07-20", tz="UTC")); E = 2526
t = (RANK <= 100).to_numpy(); MK = -(t / np.maximum(t.sum(1, keepdims=True), 1)).astype("float32")
O1 = al(rd("open1")); r1 = (O1.shift(-1) / O1 - 1).where(O1.shift(-1).notna(), C / O1 - 1).to_numpy("float32")
def lag(a): return np.vstack([np.zeros((1, a.shape[1]), "float32"), a[:-1]])
def longs(V, N, H):
    r = pd.DataFrame(V).rank(axis=1, ascending=False, method="first").to_numpy(); a = (r <= N).astype("float32"); a /= np.maximum(a.sum(1, keepdims=True), 1)
    return pd.DataFrame(a).rolling(H, min_periods=1).mean().to_numpy("float32")
def hedge(z): return (z + MK * z.sum(1, keepdims=True)) / 2
ix, nx = days[y0:E], days[E:]
def show(n, w, **k):
    r = run(w, **k); d = r[E:]; s = stat(r[y0:E], ix); full = stat(r[y0:], days[y0:]); print(f"{n:34}", *s.values(), f"| Dec {100*(np.prod(1+d)-1):+.1f} with Dec {full['cagr']}/{full['sh']}", flush=True); return r
W, R = {}, {}
for sl in ("small", "all"):
    for k in ("up30", "up100", "mean", "updn"):
        for N in (10, 30):
            for H in (7, 14, 28): c = (sl, k, N, H); W[c] = lag(hedge(longs(S[f"{sl}_{k}"], N, H))); R[c] = run(W[c])
Q = pd.DataFrame(R, index=days); q = Q.iloc[y0:E]; print("version Sharpe min/med/max", (q.mean() / q.std() * 365 ** .5).quantile([0, .5, 1]).round(2).tolist())
Y = np.zeros_like(W[c])
for y in range(2022, 2027):
    p = Q["2021-07-20":f"{y-1}-12-30"]; pk = list((p.mean() / p.std()).nlargest(10).index); a = days.get_loc(pd.Timestamp(f"{y}-01-01", tz="UTC")); b = days.searchsorted(pd.Timestamp(f"{y+1}-01-01", tz="UTC")); print(y, ["_".join(map(str, k)) for k in pk[:4]])
    Y[a:b] = sum(W[k] for k in pk)[a:b] / 10
A = sum(W.values()) / 48
for n, w in (("CHOOSER", Y), ("AVERAGE", A)):
    np.save(f"data/P_{n}.npy", w); r = show(n, w); pd.Series(r[y0:], days[y0:].strftime("%Y-%m-%d"), name="ret").rename_axis("date").to_csv(f"rebuilt_picker_{n.lower()}_with_december.csv")
    lab = pd.read_csv(f"../ml_crypto/returns_ml_picker_{n.lower()}_gross1.csv").ret.to_numpy(); print("  corr with lab %.2f"%np.corrcoef(lab, r[y0:E])[0, 1], stat(lab, ix))
    show("  2x cost", w, k=2); show("  alts 0.5% a side", w, cost=np.where(COST > .001, .005, COST)); show("  fill 01:00", w, R=r1); show("  one day late", lag(w)); show("  daily gains capped +50%", w, R=np.minimum(RET.to_numpy(), .5))
    px, fu, c = (z[y0:E].mean() * 36500 for z in run(w, parts=True)); print(f"  price {px:.1f} fund {fu:.1f} cost {c:.1f} %/yr; gross {np.abs(w[y0:E]).sum(1).mean():.2f} net {w[y0:E].sum(1).mean():.3f}")
    z = pd.Series(r[y0:E], ix); m = RET.where(RANK.shift(1) <= 100).mean(axis=1).to_numpy()[y0:E]; print("  beta to market %.3f"%(np.cov(z, m)[0, 1] / m.var()))
    for yy in (2025, 2026): e = z[z.index.year != yy]; print("  without", yy, stat(e.to_numpy(), e.index))
    cc = (w * (np.nan_to_num(RET.to_numpy()) - FUND.to_numpy()))[y0:E]; l = np.where(w[y0:E] > 0, cc, 0); by = pd.Series(l.sum(0), coins).sort_values(); print("  long pnl %.2f short pnl %.2f best"%(l.sum(), cc.sum() - l.sum()), by.tail(5).round(3).to_dict())
    for n_ in (5, 20): w2 = np.where(w > 0, w, 0).copy(); w2[:, [coins.get_loc(s) for s in by.index[-n_:]]] = 0; g = np.where(w < 0, w, 0) ; g = g * (w2.sum(1) / np.maximum(np.where(w > 0, w, 0).sum(1), 1e-9))[:, None]; show(f"  without best {n_} longs", w2 + g)
    print("  best 10 days sum %.2f of %.2f; rolling 21d worse than December: %.4f"%(z.nlargest(10).sum(), z.sum(), (z.rolling(21).sum().dropna() < r[E:].sum()).mean()))
V = pd.read_parquet(D + "V30.parquet").to_numpy(); rk = RANK.to_numpy()
for sl, lo in (("small", 100), ("all", 0)):
    for N in (10, 20, 30): show(f"NO TREES: {N} most volatile, {sl}", lag(hedge(longs(np.where((rk > lo) & (rk <= 300), V, np.nan), N, 14))))
g = np.random.default_rng(5); z = []
for i in range(60): v = np.where((rk > 100) & (rk <= 300), g.random(rk.shape), np.nan); x = run(lag(hedge(longs(v, 20, 14))))[y0:E]; z.append(x.mean() / x.std() * 365 ** .5)
print("random 20 small coins: Sharpe mean %.2f best %.2f"%(np.mean(z), max(z)))
