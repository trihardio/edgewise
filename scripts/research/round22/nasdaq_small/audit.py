"""Are the picks real? Reverse splits just before (market value from an old share count), single-day leaps, stale rows, how many sessions print, what they trade; and the overlap with Filing Drift's picks"""
from final import *
e, r = tables(); v = (3e8, .05, .7, 42, 20, 1e9); u = events(e, r, v); u = u[u.ent >= a6].reset_index(drop=True); print("picks", len(u), "J", (u.kind == "J").sum(), "R", (u.kind == "R").sum(), "at the open", u.io.mean().round(2), "median traded a day $%.0fk" % (u.dv20.median() / 1e3), "median cap $%.0fm" % (u.mc.median() / 1e6), "median half-spread %.2f%%" % (100 * u.hs.median()))
def rsplit(j):
    p = np.array(P[:, j], "f8"); r_ = np.array(R[:, j], "f8"); q = pd.Series(p).ffill(limit=10).values; f = q[1:] / q[:-1] / (1 + r_[1:]); return np.flatnonzero(f > 1.8) + 1, np.flatnonzero(f < .55) + 1
rv, fw, big, flat = [], [], [], []
for j, k, n in zip(u.j, u.ent, u.index):
    a, b = rsplit(j); rv.append(((a <= k) & (a > k - 200)).any()); fw.append(((b <= k) & (b > k - 200)).any()); x = np.array(R[k:k + 42, j]); big.append(np.nanmax(np.abs(x)) if len(x) else 0); d = np.array(DV[k - 60:k, j]); flat.append(np.nanmean(d == 0) if SRC[j] else np.nan)
u["rv"], u["fw"], u["big"] = rv, fw, big; y = pd.Series([np.expm1(np.array(clong(j)[min(k + 42, T)]) - np.array(clong(j)[k + 1])) for j, k in zip(u.j, u.ent)]); u["y"] = y
print("reverse split in the 200 sessions before: %.3f of picks, mean 42-session return %.3f v others %.3f" % (u.rv.mean(), u.y[u.rv].mean(), u.y[~u.rv].mean()), "| forward split", u.fw.mean().round(3)); print("a day beyond 50%% in the hold: %.3f of picks, share of the summed return %.2f" % ((u.big > .5).mean(), u.y[u.big > .5].sum() / u.y.sum())); print("rows without volume in the 60 sessions before", np.nanmean(flat).round(4))
line("base version", *book(u, 42, 20, d0=d1)[:2]); line("  no reverse split in 200 sessions", *book(u[~u.rv], 42, 20, d0=d1)[:2]); line("  no split either way", *book(u[~u.rv & ~u.fw], 42, 20, d0=d1)[:2])
z = np.load(W / "fd.npz"); m = (z["g"] > .97) & (z["mc"] >= 5e7) & (z["mc"] < 3e8) & (z["hs"] < .015) & (z["px"] >= 2); f = pd.DataFrame({"j": z["j"][m], "s": z["a"][m].astype(int) + 1}); f = f[f.s >= a6]; key = {}
for j, s in zip(f.j, f.s): key.setdefault(j, []).append(s)
near = np.array([any(abs(s - k) <= 21 for s in key.get(j, [])) for j, k in zip(u.j, u.ent)]); first = np.array([min([s - k for s in key.get(j, []) if abs(s - k) <= 21], default=np.nan) for j, k in zip(u.j, u.ent)]); print("also a Filing Drift pick within 21 sessions: %.2f of ours; ours is earlier in %.2f of those; Filing Drift picks %d" % (near.mean(), np.nanmean(first > 0), len(f))); print("42 sessions: shared %.3f, ours alone %.3f" % (u.y[near].mean(), u.y[~near].mean()))
line("  without Filing Drift's names", *book(u[~near], 42, 20, d0=d1)[:2])
# overnight step between the reaction day's close and our open
q = u[(u.kind == "J") & u.io]; o_ = np.array([float(O[k, j]) * float(1 + R[k, j]) - 1 for j, k in zip(q.j, q.ent)]); print("close of the reaction day to our open: mean %.2f%% median %.2f%%" % (100 * np.clip(o_, -.5, .5).mean(), 100 * np.median(o_)))
