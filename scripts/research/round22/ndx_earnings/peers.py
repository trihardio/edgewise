"""Who moves with whom: each month the 25 names with the highest correlation of returns over the past 252 sessions after QQQ, SPY and the average stock are regressed out (copies of the same company, over 0.97, left out), names of $700m+ on that date.
-> data/peer_i.npy, peer_w.npy (months, N, 25), used in the month after. QQQ, SPY open/close ratio -> data/qo.npz"""
from lab import *
u = np.load(D.parents[2] / "round19/rescue_stocks/data/us.npz"); ud = pd.to_datetime(u["day"]).values.astype("datetime64[D]"); i = pd.Index(ud).get_indexer(days); s = list(u["sym"].astype(str)); o = {}
raw = u["raw"] if "raw" in u.files else u["C"]
for x in ("QQQ", "SPY"): v = (u["O"][:, s.index(x)] / u["C"][:, s.index(x)])[np.maximum(i, 0)].astype("f8"); v[i < 0] = np.nan; o[x] = v; print(x, "open/close missing", int(np.isnan(v).sum()), "median", np.nanmedian(v), "sd", np.nanstd(v), "min max", np.nanmin(v), np.nanmax(v), "last days ok", str(days[np.isfinite(v)][-1]))
np.savez(D / "qo.npz", **o)
A = np.array(abn()); mc = np.array(MC); live = np.isfinite(np.array(P)); K = 25; ms = np.unique(mon); PI = np.full((len(ms), N, K), -1, "i2"); PW = np.zeros((len(ms), N, K), "f4")
for a, m in enumerate(ms):
    t = np.searchsorted(mon, m); t0 = max(0, t - 252)          # last session before the month is t-1
    if t < 126: continue
    ok = np.flatnonzero((np.nan_to_num(mc[t - 5:t]).max(0) >= 7e8) & (live[t0:t].mean(0) > .8)); x = np.clip(A[t0:t][:, ok], -.2, .2); F = np.column_stack([np.ones(t - t0), qqq[t0:t], spy[t0:t], x.mean(1)]).astype("f4"); x = x - F @ np.linalg.lstsq(F, x, rcond=None)[0]; sd_ = x.std(0); g = sd_ > 1e-4; ok, x = ok[g], np.clip(x[:, g] / sd_[g], -3, 3); x = x - x.mean(0); x /= x.std(0)
    c = (x.T @ x) / len(x); c[c > .97] = -1; p = np.argpartition(-c, K, 1)[:, :K]; w = np.take_along_axis(c, p, 1); PI[a, ok] = ok[p]; PW[a, ok] = w
    if a % 40 == 0:
        print(days[t], "names", len(ok), "mean weight %.2f" % w.mean(), "same 2-digit industry %.0f%%" % (100 * np.mean(sic[ok[p]] // 100 == sic[ok][:, None] // 100)), flush=True)
        for nm in ("NVDA", "AMZN"):
            h = np.flatnonzero(ys[ok] == nm)
            if len(h): r = h[0]; b = np.argsort(-w[r])[:8]; print("  ", nm, [(ys[ok[p[r][q]]], round(float(w[r][q]), 2)) for q in b])
np.save(D / "peer_i.npy", PI); np.save(D / "peer_w.npy", PW)
