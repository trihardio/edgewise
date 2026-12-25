"""Both live lean accounts in one, with Bybit's small accounts in place of Binance's in the Binance half. Rolling choice of crowd and of band, control on the coin list, shuffled Bybit values, delays, costs, best coins, by quarter."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from y1 import *
f = {"G": facts("G", [Gl])}; gz = np.load(D / "y1.npz"); w = {k: gz[k].astype(float) for k in gz.files}; OLD, NEW, BOTH = w["live: B+G and G on OKX"], w["same, Bybit crowd for B"], w["same, both crowds for B"]
def roll(W, c=1., **k): return V.roll_band(V.ban(W, bad), cost=c, **k)
def cmp(nm, x, b, x2=None, b2=None):
    x, b = x["2024-07":], b["2024-07":]; e = x * b.std() / x.std() - b; s = st(x); t = "" if x2 is None else f" | 2x {st(x2)['cagr']:.1f}/{st(x2)['sh']:.2f} gain {((x2 * b2.std() / x2.std() - b2).mean()*36500):+.1f}"; print(f"{nm:40s} {s['cagr']:.1f}% {s['sh']:.2f} dd {s['dd']:.1f} | gain {e.mean()*36500:+.1f} t {tst(e):.1f} | " + " ".join(f"{a%100}H{h}:{100*v.sum():+.1f}" for (a, h), v in e.groupby([e.index.year, (e.index.month > 6) + 1])) + t, flush=True); return e
o, p0, _ = roll(OLD); o2 = roll(OLD, 2.)[0]; print("old: band", p0, {k: round(v, 2) for k, v in st(o).items()}, "2x", {k: round(v, 2) for k, v in st(o2).items()}, "days", len(o), o.index[0].date(), o.index[-1].date(), yrs(o))
n, p1, _ = roll(NEW); n2 = roll(NEW, 2.)[0]; e = cmp("Bybit crowd, rolling band", n, o, n2, o2); print("     band", p1, yrs(n)); h, _, _ = roll(BOTH); h2 = roll(BOTH, 2.)[0]; cmp("both crowds, rolling band", h, o, h2, o2)
# control: Binance's own lean on the coins Bybit has
m0 = V.M.copy(); hasY = np.isfinite(pd.DataFrame(np.where(Y > 0, 1., np.nan)).shift(1).to_numpy()); V.M[:] = m0 & hasY; fb = facts("B", [Bl]); V.M[:] = m0; ctl = (b81(s(fb, f["G"])) + gx) / 2; cmp("control: Binance crowd, Bybit's coins", roll(ctl)[0], o)
# rolling choice of the crowd for the Binance half, from the whole past of that leg since 2022
L = {"B": w["lean Binance"], "Y": w["lean Binance tops, Bybit crowd"], "BY": w["lean Binance tops, both crowds"]}; X = pd.DataFrame({k: V.account(V.ban(v, bad), .001) for k, v in L.items()}); full = {"B": OLD, "Y": NEW, "BY": BOTH}; W_ = np.zeros(OLD.shape); pk = []
for a, z in zip(pd.date_range("2024-01-01", "2026-07-01", freq="6MS"), pd.date_range("2024-07-01", "2027-01-01", freq="6MS")): q = X["2022-01-15":a - pd.Timedelta(days=2)]; k = (q.mean() / q.std()).idxmax(); pk.append(k); t = (V.days >= a) & (V.days < z); W_[t] = full[k][t]
r_, _, _ = roll(W_); r2 = roll(W_, 2.)[0]; cmp("crowd chosen each half year", r_, o, r2, o2); print("     picks", pk); r_.rename("ret").rename_axis("date").to_csv(ME / "returns_lean_two_bybit_crowd.csv"); r2.to_frame("ret").to_parquet(D / "leanY_roll_2x.parquet"); o.to_frame("ret").to_parquet(D / "leanY_old.parquet"); o2.to_frame("ret").to_parquet(D / "leanY_old_2x.parquet")
fl = facts("B", [Y], late=1); cmp("Bybit crowd, Binance half a day late", roll((b81(s(fl, f["G"])) + gx) / 2)[0], o)
b1, c1 = V.account(V.ban(OLD, bad), .001, detail=True), V.account(V.ban(NEW, bad), .001, detail=True); t0 = V.days >= "2024-07-01"; d_ = (c1[3] - b1[3])[t0].sum(0); u = np.argsort(-np.abs(d_)); print("difference by coin, points:", " ".join(f"{V.C[i][:-4]}:{100*d_[i]:+.1f}" for i in u[:12]), "| all", round(100 * d_.sum(), 1), "| without the five best", round(100 * (d_.sum() - np.sort(d_)[-5:].sum()), 1), "| turnover old, new", round(b1[1][t0[:len(b1[1])]].mean() if len(b1[1]) == len(t0) else b1[1].mean(), 3), round(c1[1].mean(), 3))
rng = np.random.default_rng(1); nl = []
for _ in range(12):
    perm = rng.permutation(Y.shape[1]); Yp = Y[:, perm]; Yp = np.where(Y > 0, np.where(Yp > 0, Yp, np.nanmedian(Y, 1, keepdims=True)), np.nan); x = roll((b81(s(facts("B", [Yp]), f["G"])) + gx) / 2)[0]; q = x["2024-07":] * o.std() / x.std() - o; nl.append(q.mean() * 36500)
print("shuffled Bybit crowd, gain: median", round(np.median(nl), 1), "best of 12", round(max(nl), 1)); log([["lean two", k, *(round(st(v)[i], 2) for i in ("cagr", "sh", "dd")), ""] for k, v in (("old", o), ("bybit", n), ("both", h), ("chosen", r_))])
