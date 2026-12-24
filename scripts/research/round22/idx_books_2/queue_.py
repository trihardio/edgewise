"""Closing order queue (best bid volume against best offer volume in the exchange's daily summary, 2020 on) as a clock for orders the sooner Vote Book places anyway: does it tell the next sessions of a wanted stock, and does
waiting for a bid-heavy close (purchases) or an offer-heavy one (sales) help more than random waits? queue_.py <table>"""
import glob
from eng import *
w = sys.argv[1]; s = D(w); T, N = s.T, s.N; pos = {n[:4]: j for j, n in enumerate(s.names)}; c = ["date", "code", "bid_vol", "offer_vol"]
A = pd.concat([pd.read_parquet(f, columns=c) for f in sorted(glob.glob(str(RR / "round18/idx_new/cache/ss_2*.parquet")))] + [pd.read_parquet(RR.parents[1] / "data/cache/brief/idx_official.parquet", columns=c)]); A["date"] = pd.to_datetime(A.date); A = A.drop_duplicates(["date", "code"]); A["code"] = A.code.str.strip()
i = s.days.get_indexer(A.date); j = A.code.map(pos).fillna(-1).astype(int).to_numpy(); k = (i >= 0) & (j >= 0); b, o = A.bid_vol.to_numpy(float), A.offer_vol.to_numpy(float); Q = np.full((T, N), np.nan, "float32"); q = np.where(b + o > 0, (b - o) / np.maximum(b + o, 1), np.nan); Q[i[k], j[k]] = q[k]; pool = np.array(s.g("pool")); y0 = s.at("2020-01-02"); print("share of liquid stocks with a queue by year", {Y: round(float(np.isfinite(Q[s.yr == Y][pool[s.yr == Y]]).mean()), 2) for Y in range(2020, 2027)}, "mean", {Y: round(float(np.nanmean(Q[s.yr == Y][pool[s.yr == Y]])), 2) for Y in range(2020, 2027)})
O = np.asarray(s.a["O"], "float64"); O = pd.DataFrame(np.where(s.a["tr"] & (O > 0), O, np.nan)).ffill().to_numpy(); F = np.asarray(s.a["F"], "float64"); W = np.load(s.path / "W5i.npy").astype("float64"); rise = np.zeros_like(W, bool); rise[1:] = W[1:] > W[:-1] + .01; fall = np.zeros_like(rise); fall[1:] = W[1:] < W[:-1] - .01
def fact(U, h):
    r = np.full((T, N), np.nan); r[:T - 1 - h] = np.clip(O[1 + h:] / O[1:T - h] - 1, -.5, .8) if h else np.nan; x = []
    if h == 0: r[:-1] = np.clip(O[1:] / F[:-1] - 1, -.3, .3)
    for t in range(y0, T - 1 - h):
        u = np.flatnonzero(U[t] & np.isfinite(Q[t]) & np.isfinite(r[t]))
        if len(u) >= 6: z = u[np.argsort(Q[t, u], kind="stable")]; n = len(u) // 3; x.append((t, r[t, z[-n:]].mean() - r[t, z[:n]].mean()))
    x = pd.Series(dict(x)); bl = x.groupby(np.array(x.index) // max(h, 1)).mean(); y = x.groupby(s.yr[x.index]).mean(); return f"{100 * x.mean():+.2f}% t {bl.mean() / bl.std() * len(bl) ** .5:+.1f} " + str((100 * y).round(1).to_dict())
for nm, U in (("liquid", pool), ("wanted", W > 0)):
    for h in (0, 1, 2, 5): print(f"bid-heavy less offer-heavy third, {nm}, " + ("close to next open: " if h == 0 else f"next open to the open {h} later: ") + fact(U, h), flush=True)
def wait(go_buy, go_sell, n):
    H = W.copy(); cb, cs = np.zeros(N, int), np.zeros(N, int); h = W[y0].copy()
    for t in range(y0 + 1, T):
        x = W[t]; up, dn = x > h + .01, x < h - .01; okb = ~up | go_buy[t] | (cb >= n); oks = ~dn | go_sell[t] | (cs >= n); cb = np.where(okb, 0, cb + 1); cs = np.where(oks, 0, cs + 1); h = np.where(up & ~okb, h, np.where(dn & ~oks, h, x)); H[t] = h
    return H / np.maximum(H.sum(1), 1)[:, None]
acc = lambda X: s.account(X, band=.03)["ret"]; base = acc(W); line("sooner Vote Book, band 3%", base, None, "2020"); al = np.ones((T, N), bool); rng = np.random.default_rng(3); m = 0
with np.errstate(invalid="ignore"): V = {f"buy when queue over {a}": (~(Q <= a), al) for a in (-.5, 0, .5)} | {f"sell when queue under {a}": (al, ~(Q >= a)) for a in (-.5, 0, .5)}
for nm, (gb, gs) in V.items():
    for n in (1, 3): d_ = st(acc(wait(gb, gs, n)), base, "2020")["dsh"]; pb, ps = float(gb[y0:][W[y0:] > 0].mean()), float(gs[y0:][W[y0:] > 0].mean()); z = [st(acc(wait(rng.random((T, N)) < pb, rng.random((T, N)) < ps, n)), base, "2020")["dsh"] for _ in range(5)]; m += 1; print(f"  {nm}, at most {n}: Sharpe {d_:+.2f}; random waits of the same odds {np.mean(z):+.2f}, best {max(z):+.2f}", flush=True)
trials(f"queue {w}", m + 8, "closing order queue as a clock for the book's own orders")
