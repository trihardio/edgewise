"""Daily book of the read-across: equal money in every name over the threshold, at most 1/10 each, 1x gross at most, bought at the open, sold at the close. Costs: 5 bps a side on stocks, 5 bps a side on the QQQ hedge of the NET beta.
Fixed grid, then the chain: threshold, size limit and sides picked on earlier years only; and a ridge that predicts the move (no use of the name's own open)."""
from lab import *
from book import stats
r = pd.read_parquet(D / "ra4.parquet"); BE = np.load(D / "beta.npy", mmap_mode="r"); r["be"] = np.nan_to_num(np.array(BE)[r.t.values - 1, r.q.values], nan=1.); r = r[r.sg.abs() > 1]; sgn = np.sign(r.sg.values); r["y0"] = (sgn * r.oc.values)
delay = float(sys.argv[1]) if len(sys.argv) > 1 else 0.          # bps lost by entering later, from the minute test
def run(m, side=None, c=5e-4, hc=5e-4, cap=.1, s=None, det=False):
    v = r[m]; s_ = np.sign(v.sg.values) if s is None else s[np.asarray(m)]; ok = np.ones(len(v), bool) if side is None else s_ == side; v, s_ = v[ok], s_[ok]; t = v.t.values; n = np.bincount(t, minlength=T); w = np.minimum(cap, 1 / np.maximum(n, 1))[t]
    x = np.bincount(t, w * (s_ * np.clip(v.oc.values, -.4, .4) - 2 * c - delay * 1e-4), minlength=T) - 2 * hc * np.abs(np.bincount(t, w * s_ * v.be.values, minlength=T)); return (x, n) if det else x
A_ = r.sg.abs()
print("fixed versions, 2012-26, net")
for lab, m in (("|s|>2", A_ > 2), ("|s|>2.5", A_ > 2.5), ("|s|>3", A_ > 3), ("|s|>4", A_ > 4), ("|s|>2.5 under $20bn", (A_ > 2.5) & (r.mc < 2e10)), ("|s|>2.5 under $100bn", (A_ > 2.5) & (r.mc < 1e11)), ("|s|>2.5 Nasdaq", (A_ > 2.5) & r.nas), ("|s|>2.5 members", (A_ > 2.5) & r.mem)):
    x, n = run(m, det=True); stats(x, None, f"{lab} ({(n[yr >= 2012] > 0).sum()} d, {n[(yr >= 2012) & (n > 0)].mean():.0f} names)")
m = A_ > 2.5; stats(run(m, 1), None, "|s|>2.5 long only"); stats(run(m, -1), None, "|s|>2.5 short only"); stats(run(m, c=1e-3, hc=1e-3), None, "|s|>2.5 2x costs"); stats(run(m, c=0, hc=0), None, "|s|>2.5 no costs")
rng = np.random.default_rng(1); z = [stats(run(m, s=rng.choice([-1., 1.], len(r))), None)[1] for _ in range(50)]; print("random sides, same names and days: Sharpe mean %.2f max %.2f" % (np.mean(z), np.max(z)))
G = {(th, mx, sd): run((A_ > th) & (r.mc < mx), sd) for th in (1.5, 2, 2.5, 3, 4) for mx in (1e10, 2e10, 1e11, 1e15) for sd in (None, 1)}; ks = list(G); X = np.column_stack([G[k_] for k_ in ks]); ch = np.zeros(T); pk = []
for y in range(2014, 2027): p = (yr >= 2011) & (yr < y); j = int((X[p].mean(0) / X[p].std(0)).argmax()); ch[yr == y] = X[yr == y, j]; pk.append(ks[j])
stats(ch, yr >= 2014, "CHAIN rules 2014-26"); print([(a, f"{b:.0e}", c) for a, b, c in pk])
# ridge on sign-adjusted move
F = np.column_stack([np.log(A_), sgn * r.z, np.log(r.s), r.wm, np.log(r.n), r.top, np.log(r.mc), np.log(r.dv), np.log(r.sd), (sgn * r.sB > 0) * np.abs(r.sB) / A_, r.same.astype(float), r.big, r.lg.abs(), sgn == 1, r.nas.astype(float)]).astype("f8"); F = np.nan_to_num((F - np.nanmean(F, 0)) / np.nanstd(F, 0)); F = np.column_stack([np.ones(len(r)), F, F[:, 0:1] * F[:, 1:], F[:, 6:9] ** 2]); y0 = np.clip(r.y0.values, -.08, .08); P = np.full(len(r), np.nan); Y = r.y.values
for y in range(2014, 2027):
    p = Y < y; f = F[p]; w = 1 / np.sqrt(np.bincount(r.t.values, minlength=T)[r.t.values[p]]); f_ = f * w[:, None]; pen = 300 * np.eye(f.shape[1]); pen[0, 0] = 0; b = np.linalg.solve(f_.T @ f_ + pen, f_.T @ (y0[p] * w)); P[Y == y] = F[Y == y] @ b
r["pr"] = P * 1e4; r[["t", "q", "pr"]].to_parquet(D / "ra5_pred.parquet"); q_ = pd.qcut(r.pr[np.isfinite(P)], 10); print("ridge: predicted against real bps by tenth:", [(round(g.pr.mean()), round(1e4 * g.y0.mean())) for _, g in r[np.isfinite(P)].groupby(q_, observed=True)])
for th in (15, 20, 25, 30, 40): x, n = run(r.pr > th, det=True); stats(x, yr >= 2014, f"ridge > {th} bps ({(n[yr >= 2014] > 0).sum()} d, {n[(yr >= 2014) & (n > 0)].mean():.0f} names)")
x = run(r.pr > 25); np.savez(D / "ra5.npz", chain=ch, ridge=x); a = x[(yr >= 2014) & (x != 0)]; print("ridge > 25: days in the market", len(a), "green", (a > 0).mean().round(3), "mean", (1e4 * a.mean()).round(1), "worst", (100 * a.min()).round(2))
